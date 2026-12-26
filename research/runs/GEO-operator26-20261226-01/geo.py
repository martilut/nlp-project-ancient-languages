"""Private offline ReF pilot. Emit aggregates only. See PLAN.md for the decision rule."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import csv
import json
import re
import sys
import unicodedata as ud

import numpy as np

PINS = {
    'screen': 'f5d13da643ce94a574a521757e4ad886e0787f0d85acde238413d9d2a92050b9',
    'meta': 'a0975d21cb940b262e885e909cf17bb7a73027f6e3813bd321f229d8b4aea432',
    'layers': '075eef7a284d40d281f999ddf94d09c0f499de98657ef3efc83e8fd1beecc8fe',
}
TERMS = ('ort','sterck','winden','ochs','schiessen')
POOLS = [[4,329], [36,91,164,275,280,322], [46,131], [48,54,78,89,138,170,175,210,228],
         [73,81,120,292], [126,301,317], [203,241,245,256], [248,251,252], [262,272],
         [253,274,295]]


@dataclass(frozen=True)
class Meta:
    medium: str
    layer: str
    region: str
    period: int | None
    precise: bool


def period(label):
    """ATLAS calendar bin, refusing approximate dates and cross-bin spans."""
    m = re.fullmatch(r'(\d{4})(?:\s*[-/]\s*(\d{2}|\d{4}))?', label)
    if not m:
        return None
    lo, hi = m.groups()
    if not hi:
        hi = lo
    if len(hi) == 2:
        hi = lo[:2] + hi
    a, b = (int(lo)-1)//50, (int(hi)-1)//50
    return a*50+1 if lo <= hi and a == b else None


def normalize(s):
    return ud.normalize('NFC', s).lower().replace('ſ','s').replace('\u200d','')


def tokenize(text):
    # Same character classes as ATLAS. Build from the current document only.
    chars = set(text)
    first = ''.join(sorted(c for c in chars if c.isalnum()))
    more = ''.join(sorted(c for c in chars if ud.category(c).startswith('M')))+'\u200d'
    return [normalize(s) for s in re.findall(f'[{first}][{first}{more}]*', text)] if first else []


def fold(word):
    return ''.join(c for c in ud.normalize('NFD',word) if not ud.combining(c)).translate(
        str.maketrans('vj','ui'))


def windows(tokens):
    for i in range(3,len(tokens)-3):
        if tokens[i] in TERMS:
            guard = tuple(map(fold,tokens[i-2:i+3]))
            yield tokens[i], guard, tokens[i-3:i]+tokens[i+1:i+4]


def groups(ids, pools):
    parent = {i:i for i in ids}
    def find(i):
        while parent[i] != i:
            i = parent[i]
        return i
    for pool in pools:
        pool = sorted(pool)
        for i in pool[1:]:
            a,b = sorted((find(pool[0]),find(i)))
            parent[b] = a
    return {i:find(i) for i in ids}


def read_inputs(core, catalog, cache):
    for k,path in [('screen',core),('meta',catalog)]:
        if sha256(path.read_bytes()).hexdigest() != PINS[k]:
            raise ValueError(f'Unexpected {k} digest')
    docs = {r['id']:r for r in map(json.loads,core.read_bytes().splitlines())}
    meta = {}
    with catalog.open(encoding='utf-8',newline='') as stream:
        for r in csv.DictReader(stream):
            i = r['id']
            if i not in docs or r['group'] != docs[i]['layer']:
                continue
            assert i not in meta and r['group'] in ('ref-mlu','ref-rub')
            meta[i] = Meta(r['medium'],r['group'],r['region'],period(r['date']),
                           bool(re.fullmatch(r'\d{4}',r['date'])))
    assert 'F310' not in docs and len(docs)==189 and set(meta)==set(docs)
    info = {}
    guard = defaultdict(set)
    stores = {name:defaultdict(Counter) for name in ('dipl','ling')}
    counts = {name:Counter() for name in stores}
    totals = Counter()
    placed = {name:Counter() for name in stores}
    h = sha256()
    for i in sorted(docs):
        raw = (cache/(i+'.json')).read_bytes()
        h.update(sha256(raw).digest())
        u = json.loads(raw)
        assert ' '.join(u['dipl']) == docs[i]['de']
        for name,store in stores.items():
            tokens = tokenize(' '.join(u[name]))
            totals[name] += len(tokens)
            if sum(totals.values()) > 6_800_000:
                raise ValueError('Indexing budget exceeded')
            hits = Counter(t for t in tokens if t in TERMS)
            counts[name].update(hits)
            if meta[i].period and meta[i].region:
                placed[name].update(hits)
            for term,seq,context in windows(tokens):
                guard[seq].add(i)
                if meta[i].period and meta[i].region:
                    store[i,term].update(context)
    if h.hexdigest() != PINS['layers']:
        raise ValueError('Unexpected H5 cache digest')
    assert [counts['dipl'][k] for k in TERMS] == [542,74,53,7,62]
    assert totals['dipl'] == 3_210_967
    title_groups = [[f'F{i:03}' for i in pool] for pool in POOLS]
    repeated = [s for s in guard.values() if len(s)>1]
    related = groups(sorted(docs),title_groups+repeated)
    sizes = Counter(related.values())
    info.update(documents=len(docs), dated=sum(m.period is not None for m in meta.values()),
                year=sum(m.precise for m in meta.values()), total_indexed=totals, all_hits=counts,
                placed_hits=placed, shared_centered_fives=len(repeated), groups=len(sizes),
                grouped_documents=sum(c for c in sizes.values() if c>1),
                largest_group=max(sizes.values()))
    for store in stores.values():
        if sum(sum(c.values()) for c in store.values()) > 20000:
            raise ValueError('Response budget exceeded')
    return meta,related,stores,info


def design(keys, meta, cluster, collection):
    """Construct fixed donor weights without accessing response counts."""
    n = len(keys)
    base = np.zeros((n,n))
    for j,(doc,t) in enumerate(keys):
        candidates = defaultdict(list)
        for k,(other,u) in enumerate(keys):
            if (t==u and cluster[doc]!=cluster[other] and meta[doc].medium==meta[other].medium
                    and (not collection or meta[doc].layer==meta[other].layer)):
                candidates[cluster[other]].append(k)
        if len(candidates)>=2:
            for indices in candidates.values():
                base[j,indices] = 1/(len(candidates)*len(indices))
    return base


def kernel(keys, obs):
    # Each row of the Gram matrix is a dot product of fixed token distributions.
    # No held response enters another fold's predictor except as that fold's donor.
    vocab = {v:k for k,v in enumerate(sorted(set().union(*(set(obs[u]) for u in keys))))}
    probs = np.zeros((len(keys),len(vocab)))
    for i,key in enumerate(keys):
        c = obs[key]
        for w,count in c.items():
            probs[i,vocab[w]] = count/sum(c.values())
    return probs @ probs.T


def brier(weights, gram):
    # Expected multiclass Brier loss for one neighbor drawn from each held row.
    pred_norm = ((weights @ gram)*weights).sum(1)
    return 1 + pred_norm - 2*(weights*gram).sum(1)


def metadata_weights(base, labels, region=True, date=True):
    w = base.copy()
    for k,enabled in enumerate((region,date)):
        if enabled:
            x = labels[:,k]
            w += .5*base*(x[:,None] == x[None,:])
    return w/np.maximum(w.sum(1,keepdims=True),1e-14)


def permutation_labels(docs, meta, cluster, rng, draws):
    strata = defaultdict(list)
    size = Counter(cluster.values())
    for i in sorted(set(docs)):
        if size[cluster[i]] == 1:
            strata[meta[i].medium,meta[i].layer].append(i)
    for _ in range(draws):
        mapping = {i:i for i in docs}
        for pool in strata.values():
            mapping.update(zip(pool,rng.permutation(pool)))
        yield mapping


def evaluate(obs, meta, cluster, *, term=None, year=False, collection=False,
             drop_ort=False, region=True, date=True, placebo=False):
    keys = sorted((i,t) for i,t in obs if (not term or t==term)
                  and (not year or meta[i].precise) and (not drop_ort or t!='ort'))
    docs = [i for i,t in keys]
    count = np.array([sum(obs[k].values())//6 for k in keys])
    base = design(keys,meta,cluster,collection)
    use = base.sum(1)>0
    folds = Counter(cluster[doc] for doc,ok in zip(docs,use) if ok)
    result = dict(source_docs=len(set(docs)),windows=int(count.sum()),document_terms=len(keys),
                  scored_windows=int(count[use].sum()),scored_document_terms=int(use.sum()),
                  scored_docs=len({doc for doc,ok in zip(docs,use) if ok}),scored_groups=len(folds))
    if not folds:
        return result
    gram = kernel(keys,obs)
    avg = np.array([1/(len(folds)*folds[cluster[i]]) if ok else 0 for i,ok in zip(docs,use)])
    assert abs(avg.sum()-1)<1e-12
    areas = {s:j for j,s in enumerate(sorted(set(m.region for m in meta.values())))}
    pairs = {i:(areas[meta[i].region],meta[i].period) for i in set(docs)}
    labels = np.array([pairs[i] for i in docs])
    aug = metadata_weights(base,labels,region,date)
    initial = brier(base,gram)
    diff = initial - brier(aug,gram)
    delta = float(avg@diff)
    changes = np.max(abs(aug-base),1)>1e-12
    exact = (labels[:,None,:]==labels[None,:,:]).all(-1) & (base>0)
    joint = np.array([len({cluster[docs[j]] for j in np.flatnonzero(row)}) for row in exact])
    bygroup = Counter()
    for doc,ok,d in zip(docs,use,diff):
        if ok: bygroup[cluster[doc]] += d/folds[cluster[doc]]
    result.update(active_groups=len({cluster[i] for i,on in zip(docs,changes) if on}),
                  active_document_terms=int(changes.sum()), joint_support_one=int((joint>=1).sum()),
                  joint_support_two=int((joint>=2).sum()),joint_two_windows=int(count[joint>=2].sum()),
                  baseline=float(avg@initial),augmented=float(avg@brier(aug,gram)),gain=delta,
                  group_wtl=[int(sum(f(x) for x in bygroup.values())) for f in
                             (lambda x:x>1e-12,lambda x:abs(x)<=1e-12,lambda x:x< -1e-12)])
    if placebo:
        perm = []
        moved = set()
        for mapping in permutation_labels(docs,meta,cluster,np.random.default_rng(42),999):
            other = np.array([pairs[mapping[i]] for i in docs])
            moved.update(i for i in mapping if pairs[i]!=pairs[mapping[i]])
            score = brier(metadata_weights(base,other),gram)
            perm.append(float(avg@(initial-score)))
        result['placebo'] = dict(draws=len(perm),changed_label_docs=len(moved),
                                mean=float(np.mean(perm)),q025_q975=np.percentile(perm,[2.5,97.5]).tolist(),
                                upper_tail=(1+sum(x>=delta-1e-12 for x in perm))/(len(perm)+1))
    return result


def audit(core,catalog,cache):
    meta,cluster,stores,info = read_inputs(core,catalog,cache)
    def run(**kwargs):
        return evaluate(stores['dipl'],meta,cluster,**kwargs)
    primary=run(placebo=True)
    results = dict(inputs=info,primary=primary,region_only=run(date=False),
                   period_only=run(region=False),years_only=run(year=True),
                   collection_matched=run(collection=True),without_ort=run(drop_ort=True),
                   linguistic=evaluate(stores['ling'],meta,cluster),
                   by_term={t:run(term=t) for t in TERMS})
    results['advance'] = bool(primary['scored_groups']>=20 and primary['active_groups']>=10
        and primary['gain']>0 and primary['placebo']['upper_tail']<=.05 and
        results['without_ort'].get('gain',0)>0 and results['collection_matched'].get('gain',0)>0)
    return results


if __name__=='__main__':
    print(json.dumps(audit(*map(Path,sys.argv[1:])),indent=2,sort_keys=True,allow_nan=False))

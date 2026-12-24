"""H2 and B4. Run from repository root with saved prediction CSVs."""
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import json
from pathlib import Path
import sys
import numpy as np
from scipy.stats import rankdata
from scipy.sparse import csr_matrix
from sacrebleu.metrics import CHRF
from .fragmentation import words
from .translation_metrics import read, DEV, DIGEST
from .terminology import TERMS
from .overlap_analysis import matches

OUT = DEV.parent / 'CPU-01'
TRAIN = '9dba1e0e085f51e9d2cd086a930dffa276508e58b11a7b27a1f7b6f2901d9d4d'


def data(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Meyer split mismatch')
    return list(map(json.loads, path.read_text().splitlines()))


def tokens(s):
    return [w.casefold() for w in words(s)]


def chapter_draws(groups):
    unique = np.unique(groups)
    chunks = [np.flatnonzero(groups == g) for g in unique]
    rng = np.random.default_rng(42)
    for draw in rng.integers(len(unique), size=(10000, len(unique))):
        yield np.concatenate([chunks[j] for j in draw])


def h2(path, train, dev, groups):
    records = read(path, {r['id']: r for r in dev})
    vocab = {w for r in train for w in tokens(r['de'])}
    metric = CHRF()
    values = []
    for r in dev:
        row = records[r['id']]
        split = float(row['split_pct'])
        if not 0 <= split <= 100:
            raise ValueError('Invalid split rate')
        text = tokens(r['de'])
        error = 100 - metric.sentence_score(row['prediction'], [r['en']]).score
        values.append([split, error, len(text), sum(t not in vocab for t in text)/len(text)])
    values = np.array(values)
    weapons = np.array([g.split('_')[0] for g in groups])
    indicators = (weapons[:, None] == np.unique(weapons)).astype(float)

    def estimate(idx):
        ranks = rankdata(values[idx], axis=0)
        xy = ranks[:, :2]
        controls = np.column_stack([ranks[:, 2:], indicators[idx]])
        resid = xy - controls @ np.linalg.lstsq(controls, xy, rcond=None)[0]
        def corr(a):
            if np.min(np.std(a, axis=0)) < 1e-8:
                return np.nan
            return np.corrcoef(a.T)[0, 1]
        return corr(xy), corr(resid)

    draws = np.array([estimate(i) for i in chapter_draws(groups)])
    return dict(n=len(dev), rho=estimate(np.arange(len(dev))),
                valid=np.isfinite(draws).sum(axis=0).tolist(),
                ci=np.nanpercentile(draws, [2.5, 97.5], axis=0).tolist(),
                omit={g:estimate(groups != g) for g in np.unique(groups)})


def features(seq, mode):
    if mode == 'word':
        return Counter(seq)
    if mode == 'term':
        return Counter((w, j-i, seq[j]) for i,w in enumerate(seq) if w in TERMS
                       for j in range(max(0,i-3),min(len(seq),i+4)) if i != j)
    s = ' '.join(seq)
    return Counter(s[i:i+k] for k in (3,4,5) for i in range(len(s)-k+1))


def similarity(train, queries, mode):
    docs = [features(s, mode) for s in train]
    df = Counter(k for doc in docs for k in doc)
    vocab = {k:j for j,k in enumerate(df)}
    n = len(train)
    avg = np.mean(list(map(len,train)))
    def vectorize(rows, query):
        val, col, start = [], [], [0]
        for doc in rows:
            length = sum(doc.values())
            weights = []
            for key,tf in doc.items():
                if key not in vocab:
                    continue
                col.append(vocab[key])
                if mode == 'word':
                    weights.append(1 if query else np.log((n+1)/(df[key]+.5)) *
                                   tf*2.5/(tf+1.5*(.25+.75*length/avg)))
                else:
                    weights.append(tf*(1+np.log((1+n)/(1+df[key]))))
            scale = 1 if mode == 'word' else (np.linalg.norm(weights) or 1)
            val.extend(w/scale for w in weights)
            start.append(len(col))
        return csr_matrix((val,col,start),shape=(len(rows),len(vocab)))
    return (vectorize([features(s,mode) for s in queries], True) @ vectorize(docs, False).T).toarray()


def b4(train, dev, groups):
    src, queries = [[tokens(r['de']) for r in rows] for rows in (train,dev)]
    scores = {m:similarity(src,queries,m) for m in ['word','char']}
    scores['fusion'] = sum(1/(60+rankdata(-a,axis=1,method='average')) for a in scores.values())
    scores['context'] = scores['fusion'] + .01*similarity(src,queries,'term')
    ranks = {k:np.argsort(-a,axis=1,kind='stable')[:,:3] for k,a in scores.items()}
    (OUT/'retrieval.json').write_text(json.dumps({
        r['id']:{k:[train[j]['id'] for j in a[i]] for k,a in ranks.items()}
        for i,r in enumerate(dev)}))
    metric = CHRF()
    @lru_cache(None)
    def proxy(i,j):
        return metric.sentence_score(train[j]['en'], [dev[i]['en']]).score
    overlap = matches(8)
    clean = [i for i,r in enumerate(dev) if r['id'] not in overlap]
    result = {'clean_n':len(clean)}
    vals = {k:np.array([[proxy(i,j) for j in row] for i,row in enumerate(a)])
            for k,a in ranks.items()}
    draws = list(chapter_draws(groups))
    for k,a in vals.items():
        delta = a[:,0]-vals['word'][:,0]
        result[k] = dict(top1=a[:,0].mean(), mean3=a.mean(), clean=a[clean,0].mean(),
                         vs_word=delta.mean(), ci=np.percentile(
                             [delta[i].mean() for i in draws], [2.5,97.5]).tolist())
    result['term_changed_top1'] = int(sum(ranks['fusion'][:,0]!=ranks['context'][:,0]))
    return result


if __name__ == '__main__':
    train = data(DEV.with_name('meyer-train.jsonl'),TRAIN)
    dev = data(DEV,DIGEST)
    groups = np.array([r['chapter'] for r in dev])
    OUT.mkdir(exist_ok=True)
    for csv in sys.argv[1:]:
        print(Path(csv).stem, json.dumps(h2(Path(csv),train,dev,groups)),flush=True)
    print('retrieval',json.dumps(b4(train,dev,groups)))

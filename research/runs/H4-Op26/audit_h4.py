"""Private H4 preflight. Run with the pinned work tree. Only aggregate stdout."""
import os
os.environ.update(CUDA_VISIBLE_DEVICES='', HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1',
                  OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', TOKENIZERS_PARALLELISM='false')
import hashlib, json, re, unicodedata
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
from scipy.spatial.distance import cdist
from scipy.sparse import csr_matrix
from transformers import AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
PINS = {
 'data/bullinger-synthetic-train.jsonl':'96615ba5acc0251bb08b43a92edf45700173e39f08e7338534a7755101ca2716',
 'data/meyer-train.jsonl':'9dba1e0e085f51e9d2cd086a930dffa276508e58b11a7b27a1f7b6f2901d9d4d',
 'data/meyer-dev.jsonl':'f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72',
 'gpu/matched.json':'9478135dbed203ecc726436d0575ec849b45c85e4e6cb682f506a412f030df64',
 'gpu/code/inputs.py':'529bbc877f31aee4476de7bac7bde10623cd8af2f7456ae729311e63938869ed',
 'models/opus/config.json':'89368ef76ea89581025cdf605caac75b8a22af2c1a90ec57c8a5001f10537eeb',
 'models/opus/tokenizer_config.json':'51c3c3260d27cb7c4d11d0c53752b8fe87f2367129d7636fa917ce588b97306c',
 'models/opus/vocab.json':'0d70d89fee4a8b4ef99a56d712163baadcabd5600a597f71515547ee70306329',
 'models/opus/source.spm':'bbd1f495eea99c8e21ae086d9146e0fa7b096c3dfdd9ba07ab8b631889df5c9b',
 'models/opus/target.spm':'678f2a1177d8389f67b66299762dcc4fc567e89b07e212ba91b0c56daecf47ce'}
if not __debug__:
    raise RuntimeError('Checks require assertions')
for path,digest in PINS.items():
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest, path

def rows(name):
    with (ROOT/'data'/(name+'.jsonl')).open(encoding='utf8') as f:
        data=list(map(json.loads,f))
    assert len({r['id'] for r in data})==len(data)
    assert all(r[k].strip() for r in data for k in ('de','en'))
    return data

tr,dev,bu=map(rows,('meyer-train','meyer-dev','bullinger-synthetic-train'))
assert (len(tr),len(dev),len(bu))==(484,98,559)
for k in ('id','chapter'):
    assert {r[k] for r in tr}.isdisjoint(r[k] for r in dev)
assert all(r['status']=='synthetic_GPT4o_unreviewed' for r in bu)
assert len({r['de'] for r in bu})==len(bu)
def words(data):
    return np.array([[len(r[k].split()) for k in ('de','en')] for r in data])
w=words(bu)
assert w.min()>=20 and np.all(w.max(1)<=2*w.min(1))
assert tuple(w.sum(0))==(230373,244760)
frozen=json.loads((ROOT/'gpu/matched.json').read_text())
tok=AutoTokenizer.from_pretrained(ROOT/'models/opus',local_files_only=True,trust_remote_code=False)
def lengths(data):
    out=[]
    for r in data:
        e=tok(r['de'],text_target=r['en'],verbose=False)
        out.append([len(e.input_ids),len(e.labels)])
    return np.array(out)
x,y=lengths(tr),lengths(bu)
cost=cdist(x,y,metric='cityblock')
def solve(cost):
    m,n=cost.shape
    i,j=linear_sum_assignment(np.column_stack((cost,np.zeros((m,m-121)))))
    return i[j<n],j[j<n]
i,j=solve(cost)
b,a=solve(cost.T)
assert len(i)==len(j)==len(b)==121
assert cost[i,j].sum()==cost[a,b].sum()
assert max(x[i].max(),y[j].max())<=2048
def block(rows,z,index):
    ids=[rows[t]['id'] for t in index]
    assert len(set(ids))==121
    return dict(ids=ids,sha256=hashlib.sha256(json.dumps(ids).encode()).hexdigest(),tokens=z[index].sum(0).tolist())
assert frozen==dict(replay=block(tr,x,i),letters=block(bu,y,j))
gaps=abs(x[i]-y[j])
out=dict(pins=PINS,abs_gaps=dict(total=gaps.sum(0).tolist(),median=np.median(gaps,0).tolist(),
        max=gaps.max(0).tolist(),exact_pairs=int((gaps.sum(1)==0).sum())),
        alternative_common_pairs=len(set(zip(i,j)) & set(zip(a,b))),
        profiles={},overlap={})
data=tr+dev+bu
T=np.arange(484)
D=np.arange(484,582)
B=np.arange(582,1141)
groups=dict(train=T,dev=D,pool=B,replay=T[i],letters=B[j])
lengths_all=np.vstack((x,lengths(dev),y))
def tokens(s):
    return tuple(re.findall(r'[^\W_]+',unicodedata.normalize('NFC',s).casefold()))
english=[tokens(r['en']) for r in data]
for group,idx in groups.items():
    sub=[data[t] for t in idx]
    z=lengths_all[idx]
    w=words(sub)
    stats=dict(n=len(sub),words=w.sum(0).tolist(),median_words=np.median(w,0).tolist(),
               total=z.sum(0).tolist(),median_tokens=np.median(z,0).tolist(),max_tokens=z.max(0).tolist(),
               over_2048=int((z.max(1)>2048).sum()),chapters=len({r['chapter'] for r in sub if 'chapter' in r}),
               sections=dict(Counter(r['chapter'].split('_')[0] for r in sub if 'chapter' in r)))
    for cues in ('god lord brother grace letter','sword strike cut guard thrust blade'):
        stats[cues]=sum(bool(set(english[t]).intersection(cues.split())) for t in idx)
    out['profiles'][group]=stats

def grams(seq,k):
    return zip(*(seq[i:] for i in range(k)))
def jaccard(text):
    vocab={}
    ids=[]
    ptr=[0]
    for seq in text:
        ids.extend(vocab.setdefault(g,len(vocab)) for g in set(grams(seq,3)))
        ptr.append(len(ids))
    mat=csr_matrix((np.ones(len(ids),dtype=np.int32),ids,ptr),shape=(len(text),len(vocab)))
    share=(mat@mat.T).toarray()
    n=np.diff(ptr)
    return share/np.maximum(1,n[:,None]+n[None,:]-share)

def compare(text,src,tgt,sim):
    # Index contiguous 4-grams. An aligned 8-token window with <=1
    # substitution must have a matching left or right 4-token half.
    idx=defaultdict(list)
    for r,n in enumerate(tgt):
        for p,g in enumerate(grams(text[n],4)):
            idx[g].append((r,p))
    shape=(len(src),len(tgt))
    longest=np.zeros(shape,dtype=np.int32)
    near=np.zeros(shape,dtype=bool)
    whole=0
    for l,m in enumerate(src):
        u=text[m]
        for q,g in enumerate(grams(u,4)):
            for r,p in idx.get(g,()):
                v=text[tgt[r]]
                if q==0 and p==0 and u==v:
                    whole+=1
                if not near[l,r]:
                    for off in (0,-4):
                        s,t=q+off,p+off
                        if min(s,t)>=0 and s+8<=len(u) and t+8<=len(v):
                            if sum(h!=k for h,k in zip(u[s:s+8],v[t:t+8]))<=1:
                                near[l,r]=True
                                break
                if min(p,q)>0 and u[q-1]==v[p-1]:
                    continue
                count=4
                while q+count<len(u) and p+count<len(v) and u[q+count]==v[p+count]:
                    count+=1
                longest[l,r]=max(longest[l,r],count)
    assert all(len(text[t])>=4 for t in [*src,*tgt]) or whole==sum(text[m]==text[n] for m in src for n in tgt)
    assert np.all(near[longest>=8])
    def hits(m):
        return [int(m.sum()),int(m.any(1).sum()),int(m.any(0).sum())]
    scores=sim[np.ix_(src,tgt)]
    return dict(pairs=longest.size,whole=whole,longest_ge4=int(longest.max()),
                exact={k:hits(longest>=k) for k in (4,6,8,12)},near8=hits(near),
                jaccard_max=float(scores.max()),jaccard_ge10=hits(scores>=.1))

for lang in ('de','en'):
    text=english if lang=='en' else [tokens(r[lang]) for r in data]
    sim=jaccard(text)
    out['overlap'][lang]={}
    for group,idx in groups.items():
        out['profiles'][group]['repeated_'+lang]=len(idx)-len({text[t] for t in idx})
    for src,tgt in [('pool','train'),('pool','dev'),('letters','train'),('letters','dev'),
                    ('train','dev'),('replay','dev')]:
        out['overlap'][lang][src+'_'+tgt]=compare(text,groups[src],groups[tgt],sim)
print(json.dumps(out,indent=2,sort_keys=True))

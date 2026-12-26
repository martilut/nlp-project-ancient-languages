"""Full B4 replay plus independent scoring and matched German length controls."""
from inputs import *
from evaluation import cpu_study as c
from functools import lru_cache
import math

# Avoid the multi-split overlap table entirely.
c.matches=lambda k:{8:o8,10:o10}[k]
c.OUT=private
original=c.b4(train,dev,groups)
retrieval=check(private/'retrieval.json','d1c0841147a188b3765a1ab084b79ebdb07338c485f6a4da760e8dbe8ac1295b')
target=json.loads((runs/'CPU-01/metrics.json').read_text())['retrieval']
for k,value in target.items():
    if isinstance(value,dict):
        for f,v in value.items():
            np.testing.assert_allclose(original[k][f],v,rtol=0,atol=1e-10)
    else:
        assert original[k]==value
ranks=json.loads(retrieval.read_text())

def words(s):
    out=[]
    for part in re.findall(r'[^\W\d_]+',s):
        out.append(part.casefold())
    return out
docs=[Counter(words(r['de'])) for r in train]
assert all(words(r['de'])==c.tokens(r['de']) for r in train+dev)
df=Counter(w for d in docs for w in d)
sizes=[sum(d.values()) for d in docs]
avg=sum(sizes)/len(sizes)
idf={k:math.log((len(train)+1)/(v+.5)) for k,v in df.items()}
def rank(q,b):
    weights=[sum(idf[w]*d[w]*2.5/(d[w]+1.5*(1-b+b*sizes[j]/avg)) for w in q if w in d)
             for j,d in enumerate(docs)]
    return sorted(range(len(docs)),key=lambda j:-weights[j])[:3]
def weapon(r):
    return r['chapter'].split('_')[0]
chosen={}
for i,row in enumerate(dev):
    q=list(dict.fromkeys(words(row['de'])))
    bm=rank(q,.75)
    assert [train[j]['id'] for j in bm]==ranks[str(row['id'])]['word']
    n=bm[0]
    pool=[j for j,r in enumerate(train) if j!=n and weapon(r)==weapon(train[n])]
    controls=sorted(pool,key=lambda j:abs(sizes[j]-sizes[n]))[:20]
    assert len(controls)==20
    chosen[i]=dict(bm25=[n],no_penalty=rank(q,0)[:1],full_penalty=rank(q,1)[:1],
                   length_only=sorted(range(len(train)),key=lambda j:abs(sizes[j]-len(words(row['de']))))[:1],
                   matched20=controls)
save('choices.json',{dev[i]['id']:{m:[train[j]['id'] for j in ranks] for m,ranks in opts.items()} for i,opts in chosen.items()})
@lru_cache(None)
def proxy(i,j):
    return metric.sentence_score(train[j]['en'],[dev[i]['en']]).score
samples=list(c.chapter_draws(groups))
scores={k:np.array([np.mean([proxy(i,j) for j in a[k]]) for i,a in chosen.items()]) for k in chosen[0]}
clean=[i for i,n in enumerate(ids) if n not in o8]
def contrast(k,baseline='bm25'):
    x=scores[k]
    diff=x-scores[baseline]
    return dict(mean=float(x.mean()),mean_without8=float(x[clean].mean()),versus=baseline,
                delta=float(diff.mean()),interval95=np.percentile([diff[d].mean() for d in samples],[2.5,97.5]).tolist(),
                omit={str(g):float(diff[groups!=g].mean()) for g in np.unique(groups)},
                wins=int(sum(diff>0)),ties=int(sum(diff==0)))
result={k:contrast(k) for k in scores}
for k in ('no_penalty','full_penalty','length_only'):
    result[k]['changed_first']=sum(a[k]!=a['bm25'] for a in chosen.values())
assert abs(result['bm25']['mean']-target['word']['top1'])<1e-9
finish(original=original,extension=result,
       median_matched_word_gap=float(np.median([abs(sizes[j]-sizes[a['bm25'][0]]) for a in chosen.values() for j in a['matched20']])),
       same_weapon=sum(weapon(dev[i])==weapon(train[a['bm25'][0]]) for i,a in chosen.items()))

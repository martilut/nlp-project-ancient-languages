"""Recheck DEV-02 exclusions and compare paired gains by strict source phrase exposure."""
from inputs import *
from scipy.optimize import linear_sum_assignment
a=legacy()
ordered=sorted(train,key=lambda r:sha(f"42:{r['id']}".encode()))
manifest=json.loads((runs/'S4-AngrySigma-20261225-01/subsets.json').read_text())
banks={}
for pct,m in manifest.items():
    sub=ordered[:m['n']]
    assert sha(json.dumps([r['id'] for r in sub]).encode())==m['sha256']
    banks[pct]=overlaps(sub,8)
assert banks['100']==o8
def indices(pool):
    return np.array([j for j,i in enumerate(ids) if i in pool],dtype=int)
all_ix=indices(ids)
high=indices(o8)
clean=indices(set(ids)-o8)
strict10=indices(set(ids)-o10)
# Assign one distinct clean control per exposed passage without outcomes.
cost=abs(length[high,None]-length[clean])
cost[groups[high,None]!=groups[clean]]=10**6
rows,cols=linear_sum_assignment(cost)
assert len(rows)==len(high)==9 and np.array_equal(rows,np.arange(9))
control=clean[cols]
assert np.all(groups[high]==groups[control])
save('private_matches.json',dict(pairs=[[ids[i],ids[j]] for i,j in zip(high,control)],banks={k:sorted(v) for k,v in banks.items()}))
shared=set(groups[high])
shared_clean=np.array([i for i in clean if groups[i] in shared])
def profile(index):
    return dict(n=len(index),median=float(np.median(length[index])),chapters=Counter(map(str,groups[index])))
# Enumerate all one-to-one assignments at the same minimum absolute
# distance.
from itertools import permutations, product
possible=[]
for g in sorted(shared):
    h=high[groups[high]==g]
    c=clean[groups[clean]==g]
    best=abs(length[h]-length[control[groups[high]==g]]).sum()
    allowed=[]
    for cc in permutations(c,len(h)):
        gap=abs(length[h]-length[list(cc)])
        if gap.sum()==best:
            allowed.append(tuple(sorted(cc)))
    possible.append(sorted(set(allowed)))
pools=[np.array(sum(x,())) for x in product(*possible)]
assert pools and len(pools)<=10000
out={}
sysdata=systems()
stats={}
for name,records in sysdata.items():
    stats[name]=np.asarray(metric._extract_corpus_statistics([records[i]['prediction'] for i in ids],[[refs[i]['en'] for i in ids]]))
def corpus(name,ix):
    return metric._compute_score_from_stats(stats[name][ix].sum(axis=0).tolist()).score
for name in sysdata:
    if name.endswith('-base'):continue
    own=banks[name.split('-')[2] if name.startswith('S4') else '100']
    def delta(ix):
        return corpus(name,ix)-corpus(name+'-base',ix)
    assert abs(delta(all_ix)-(metric.corpus_score([sysdata[name][i]['prediction'] for i in ids],[[refs[i]['en'] for i in ids]]).score-
                               metric.corpus_score([sysdata[name+'-base'][i]['prediction'] for i in ids],[[refs[i]['en'] for i in ids]]).score))<1e-8
    gs=sorted(shared)
    loo={str(g):delta(high[groups[high]!=g])-delta(control[groups[control]!=g]) for g in gs}
    alternatives=[delta(high)-delta(ix) for ix in pools]
    out[name]=dict(min_contrast=min(alternatives),max_contrast=max(alternatives),all=delta(all_ix),exclude8=delta(clean),exclude10=delta(strict10),
                   own_overlap_n=len(own),exclude_own8=delta(indices(set(ids)-own)),
                   matched_exposed=delta(high),matched_clean=delta(control),clean_same_chapters=delta(shared_clean),
                   matched_contrast=delta(high)-delta(control),matched_omit_chapter=loo)
finish(optimal_control_sets=len(pools),original_profiles={k:{x:y[x] for x in ('kept','removed')} for k,y in a['subsets'].items()},
       controls=profile(control),shared_clean=profile(shared_clean),gaps=sorted(map(int,abs(length[high]-length[control]))),
       distinct_own8={k:len(v) for k,v in banks.items()},paired_gain=out)

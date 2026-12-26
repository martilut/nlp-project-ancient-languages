"""Cross-check primary score by sparse per-fold prediction. Additional diagnostics only."""
from pathlib import Path
from collections import Counter, defaultdict
import json
import sys
import numpy as np
from geo import read_inputs, evaluate


def sparse(obs,meta,groups):
    by_fold = defaultdict(list)
    skipped = 0
    for (held,term),gold in sorted(obs.items()):
        pools = defaultdict(list)
        for donor,key in sorted(obs):
            if (groups[donor]!=groups[held] and key==term
                    and meta[donor].medium==meta[held].medium):
                pools[groups[donor]].append(donor)
        if len(pools)<2:
            skipped+=1
            continue
        scores=[]
        for use in (False,True):
            pred = Counter()
            for docs in pools.values():
                for i in docs:
                    c = obs[i,term]
                    boost = 1.
                    if use:
                        boost += .5*(meta[i].region==meta[held].region)
                        boost += .5*(meta[i].period==meta[held].period)
                    for w,n in c.items():
                        pred[w] += boost*n/(len(docs)*c.total())
            total = pred.total()
            q = {w:value/total for w,value in pred.items()}
            # Evaluate full categorical squared error for each observed token.
            loss = 0.
            for label,n in gold.items():
                loss += n*(sum((pr-(w==label))**2 for w,pr in q.items())
                           + float(label not in q))
            scores.append(loss/gold.total())
            scores.append(sum(pr*pr for pr in q.values()))
            scores.append(sum(n*q.get(w,0.) for w,n in gold.items())/gold.total())
            scores.append(sum(n for w,n in gold.items() if w in q)/gold.total())
        by_fold[groups[held]].append(scores)
    means = np.mean([np.mean(rows,axis=0) for rows in by_fold.values()],axis=0)
    return means, skipped


def check(core,catalog,cache,results):
    meta,cluster,stores,_ = read_inputs(core,catalog,cache)
    obs = stores['dipl']
    means,skipped = sparse(obs,meta,cluster)
    published=json.loads(results.read_bytes())['primary']
    assert skipped==0 and np.allclose(means[[0,4]],[published['baseline'],published['augmented']],
                                      rtol=0,atol=1e-12)
    assert abs(means[3]-means[7])<1e-12
    penalty = means[5]-means[1]
    benefit = 2*(means[6]-means[2])
    assert abs(benefit-penalty-published['gain'])<1e-12
    # Delete one group at a time from BOTH donor pools and query rows.
    deletion = []
    sizes = []
    for omit in sorted({cluster[i] for i,t in obs}):
        reduced = {k:v for k,v in obs.items() if cluster[k[0]] != omit}
        r = evaluate(reduced,meta,cluster)
        deletion.append(r['gain'])
        sizes.append(r['scored_groups'])
    return dict(sparse_primary_matches=True,
                baseline=float(means[0]),augmented=float(means[4]),
                weighted_neighbor_coverage=float(means[3]),
                twice_increase_observed_mass=float(benefit),
                increase_sum_squared_probability=float(penalty),
                both_sides_deletion=dict(n=len(deletion),positive=sum(x>0 for x in deletion),
                    range=[min(deletion),max(deletion)],scored_groups=[min(sizes),max(sizes)]))


if __name__=='__main__':
    print(json.dumps(check(*map(Path,sys.argv[1:])),indent=2,sort_keys=True,allow_nan=False))

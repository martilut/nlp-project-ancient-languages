"""Paired dictionary fallback comparisons on the unmodified RIDGES dev task."""
import json
from collections import Counter, defaultdict
import numpy as np
from ridges_dev import words, distance, OUT  # run with PYTHONPATH=data


def main():
    lookup = defaultdict(Counter)
    for x, y in words('train'):
        lookup[x][y] += 1
    gold = list(map(tuple, words('dev')))
    seen = np.array([x in lookup for x,y in gold])
    systems = {'dictionary':[lookup[x].most_common(1)[0][0] if x in lookup else x for x,y in gold]}
    for name in ('N1-local-01', 'N3-local-01'):
        rows = json.loads((OUT/name/'dev.json').read_text())
        assert [(x,y) for x,y,_,_ in rows] == gold
        systems[name] = [row[3] for row in rows]
    print('tokens, unseen tokens, unseen forms', len(gold), sum(~seen),
          len({x for x,y in gold if x not in lookup}))
    correct = {}
    for name, preds in systems.items():
        scores = np.array([p==y for p,(x,y) in zip(preds,gold)])
        correct[name] = scores.astype(int)
        cer = np.mean([distance(p,y)/len(y) for p,(x,y) in zip(preds,gold)])
        print(name, scores.mean(), cer, scores[~seen].mean())
    # Cluster repeated forms together to reflect lexical dependence.
    _, cluster = np.unique([x for x,y in gold], return_inverse=True)
    sizes = np.bincount(cluster)
    for control in ('dictionary','N1-local-01'):
        diffs = correct['N3-local-01'] - correct[control]
        totals = np.bincount(cluster, weights=diffs)
        rng = np.random.default_rng(42)
        draws = []
        for _ in range(100):
            idx = rng.integers(len(sizes),size=(100,len(sizes)))
            draws.extend(totals[idx].sum(1)/sizes[idx].sum(1))
        print(control, 'wins/losses', sum(diffs>0), sum(diffs<0),
              '95% interval pp', np.percentile(draws,[2.5,97.5])*100)


if __name__ == '__main__':
    main()

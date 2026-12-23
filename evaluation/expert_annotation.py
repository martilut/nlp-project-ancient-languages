"""Create blinded review packets from development predictions only."""
import csv
import random
from .terminology import candidates


def packet(folder,rows,systems,seed):
    rng=random.Random(seed)
    with (folder/'blind.csv').open('x') as out,(folder/'key.csv').open('x') as key:
        w,k=csv.writer(out),csv.writer(key)
        w.writerow('item id de prediction term_candidates actor action direction timing sense evidence editorial uncertainty reviewer'.split())
        k.writerow(['item','model'])
        item=0
        for r in rows:
            models=list(systems)
            rng.shuffle(models)
            for m in models:
                item+=1
                w.writerow([item,r['id'],r['de'],systems[m][r['id']]['prediction'],
                            ' '.join(candidates(r['de']))]+['']*9)
                k.writerow([item,m])

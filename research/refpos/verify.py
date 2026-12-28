"""Local only. Verify every development score and checkpoint before loading gold."""
import json
from pathlib import Path
import statistics
import sys
from itertools import product

import numpy as np

from .adapt import digest
from .proxy import read_part
from .reconstruct import ROOT, SEEDS
from .score import GOLD, norm
from .train import DATA, read, vocab

ARMS = ('de0','de1','eight1','big1')


def validate(folder, train, dev, blind, seed, name, joint):
    meta = json.loads((folder/'freeze.json').read_text())
    assert meta['name']==name and meta['seed']==seed and meta['joint']==joint
    tags = vocab(train)[2]
    assert tags==meta['tags']
    assert digest(folder/'best.pt')==meta['checkpoint']
    assert len(meta['correct'])=={'proxy':10,'de':5,'eight':3,'big':3}[name]
    best = max(meta['correct'])
    assert meta['epoch']==meta['correct'].index(best)+1
    for split,rows in [('dev',dev),('blind',blind)]:
        path = folder/(split+'.json')
        pred = json.loads(path.read_text())
        assert len(rows)==len(pred)
        assert all(len(seq)==len(w) and all(type(p) is int and 0<=p<len(tags) for p in seq)
                   for seq,(_,w,_) in zip(pred,rows))
        if split=='dev':
            assert sum(tags[p]==t for seq,row in zip(pred,dev)
                       for p,t in zip(seq,row[2]))==best
    del meta['tags']
    meta.update(dev_correct=best,dev_tokens=sum(len(w) for _,w,_ in dev),
                freeze=digest(folder/'freeze.json'),prediction=digest(path))
    return meta, np.array([tags[i] for seq in pred for i in seq])


def load_gold(path, checksum, blind):
    assert digest(path)==checksum
    rows = list(map(json.loads,path.read_text().splitlines()))
    assert len(rows)==len(blind)
    assert all(k==key and len(tags)==len(w) and missing is None
               for (k,tags),(key,w,missing) in zip(rows,blind))
    return np.array([t for _,tags in rows for t in tags])


def document(folder):
    tr, dv, bl = map(read,('train','dev','blind'))
    checked = {arm:validate(folder/arm,tr,dv,bl,42,arm[:-1],int(arm[-1])) for arm in ARMS}
    selected = max(ARMS,key=lambda k:checked[k][0]['dev_correct'])
    gold = load_gold(DATA/'gold.jsonl',GOLD,bl)
    seen = {norm(w) for _,ws,_ in tr for w in ws}
    unseen = np.array([norm(w) not in seen for _,ws,_ in bl for w in ws])
    docs = sorted({key[0] for key,_,_ in bl})
    counts = np.array([sum(len(w) for k,w,_ in bl if k[0]==d) for d in docs])
    assert [k[0] for k,_,_ in bl]==sorted(k[0] for k,_,_ in bl)
    original = json.loads(Path('research/runs/REF-POS-senmour-01/aggregate.json').read_text())
    assert original['tokens']==counts.tolist() and original['docs']==docs
    for meta, pred in checked.values():
        hits = pred==gold
        meta.update(correct_tokens=int(hits.sum()),accuracy=100*hits.mean(),
                    unseen=100*hits[unseen].mean(),
                    by_doc=[int(x.sum()) for x in np.split(hits,counts.cumsum()[:-1])])
    diff = np.array(checked[selected][0]['by_doc'])-original['results']['qwen-42']['by_doc']
    samples = [100*diff[list(idx)].sum()/counts[list(idx)].sum() for idx in product(range(3),repeat=3)]
    return dict(models={k:v[0] for k,v in checked.items()},selected=selected,tokens=counts.tolist(),
                unseen=int(unseen.sum()),delta42=100*diff.sum()/counts.sum(),
                interval=np.percentile(samples,[2.5,97.5]).tolist())


def proxy(folder):
    checked = {}
    manifest = json.loads((ROOT/'manifest.json').read_text())
    for seed in SEEDS:
        tr,dv,bl = [read_part(k,seed) for k in ('train','dev','blind')]
        for aux in (0,1):
            key = f'{seed}-{aux}'
            checked[key] = validate(folder/key,tr,dv,bl,seed,'proxy',aux)
    scores = [[],[]]
    for seed in SEEDS:
        gold = load_gold(ROOT/f'{seed}-gold.jsonl', manifest[str(seed)]['gold']['sha256'],
                         read_part('blind',seed))
        for aux in (0,1):
            meta,pred = checked[f'{seed}-{aux}']
            hits = pred==gold
            meta.update(tokens=len(gold),correct_tokens=int(hits.sum()),accuracy=100*hits.mean())
            scores[aux].append(meta['accuracy'])
    deltas = [y-x for x,y in zip(*scores)]
    return dict(models={k:v[0] for k,v in checked.items()},mean=list(map(statistics.mean,scores)),
                sd=list(map(statistics.stdev,scores)),deltas=deltas,delta=statistics.mean(deltas))


if __name__ == '__main__':
    assert __debug__
    method = {'proxy':proxy, 'document':document}[sys.argv[1]]
    print(json.dumps(method(Path(sys.argv[2])),indent=2,allow_nan=False))

"""Cross-check published S4 artifacts using standard Python only."""
import csv
import hashlib
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def require(condition, label):
    if not condition:
        raise ValueError(f'Inconsistent evidence: {label}')


def close(x, y):
    return math.isclose(x, y, rel_tol=0, abs_tol=1e-8)


def main():
    report = json.loads((HERE/'curve.json').read_text())
    points = {int(k):v for k,v in report['points'].items()}
    sizes = [10,25,50,75,100]
    require(sorted(points)==sizes and not report['missing'], 'coverage')
    rows = json.loads((ROOT/'docs/experiments.json').read_text())
    registry = {r['id']:r for r in rows}
    require(len(registry)==len(rows), 'duplicate registry ID')
    with (ROOT/'data/meyer-splits.csv').open() as f:
        ids = [int(r['id']) for r in csv.DictReader(f) if r['split']=='train']
    require(len(set(ids))==len(ids)==484, 'training IDs')
    ids.sort(key=lambda i: hashlib.sha256(f'42:{i}'.encode()).hexdigest())
    plan = json.loads((HERE/'subsets.json').read_text())
    costs = json.loads((HERE/'gpu_seconds.json').read_text())
    require(set(costs)=={f'S4-Q42-{p}' for p in sizes[:-1]}, 'job list')
    require(all(0<s<=5400 for s in costs.values()) and sum(costs.values())<=21600, 'GPU cap')
    hashes = {}
    for folder in (HERE,HERE.parent/'QDUEL-01'):
        for line in (folder/'artifacts.sha256').read_text().splitlines():
            digest,name = line.split()
            require(name not in hashes,name)
            hashes[name] = digest
    for i,pct in enumerate(sizes):
        point = points[pct]
        run = 'QDUEL-01' if pct==100 else f'S4-Q42-{pct}'
        count = (len(ids)*pct+50)//100
        expected = hashlib.sha256(json.dumps(ids[:count]).encode()).hexdigest()
        require(point['subset']==plan[str(pct)]==dict(n=count,sha256=expected),run)
        require(point['adapter_sha256']==hashes[run+'/fit/adapter_model.safetensors'],run)
        require(hashes[run+'/base.csv']==hashes['QDUEL-01/base.csv'],run)
        for stage, suffix in [('base','-base'),('tuned','')]:
            row = registry[run+suffix]
            metrics = point['metrics'][stage]
            require(metrics['n']==row['n']==98 and point[stage]==metrics['chrF'],run)
            require(all(metrics[k]==row[k] for k in ('chrF','chrFpp','BLEU','flagged')),run)
        require(close(point['tuned']-point['base'],point['gain']),run)
        require(close(point['paired']['delta_chrF'],point['gain']),run)
        if i:
            change = point['tuned']-points[sizes[i-1]]['tuned']
            require(close(point['vs_previous']['delta_chrF'],change),run)
    for metric in ('gain','tuned'):
        value = sum((b-a)*(points[a][metric]+points[b][metric])/180
                    for a,b in zip(sizes,sizes[1:]))
        require(close(value,report['normalized_auc_'+metric]),metric)
    print('Five nested subsets, shared control CSV, registry, adapter digests, gains, areas and budget agree.')


if __name__=='__main__':
    main()

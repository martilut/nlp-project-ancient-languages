"""Summarize one matched S4 series. Different families get separate curves."""
import json
import sys
from pathlib import Path

from .fit import FRACTIONS, TRAIN_HASH, DIGEST, load, manifest


def summarize(paths):
    train, _ = load()
    points = {}
    common = None
    for folder in paths:
        config = json.loads((folder/'config.json').read_text())
        metrics = json.loads((folder/'metrics.json').read_text())
        args = config['args']
        pct = args.pop('pct')
        args.pop('run')
        if pct in points or config.pop('subset') != manifest(train,args['seed'])[str(pct)]:
            raise ValueError('Duplicate or mismatched subset')
        if config['train'] != TRAIN_HASH or config['dev'] != DIGEST:
            raise ValueError('Data mismatch')
        if common is not None and config != common:
            raise ValueError('Incompatible settings')
        common = config
        if any(metrics[k]['n'] != 98 for k in ('base','tuned')):
            raise ValueError('Incomplete evaluation')
        base, tuned = (metrics[k]['chrF'] for k in ('base','tuned'))
        points[pct] = dict(base=base,tuned=tuned,gain=tuned-base,seconds=metrics['seconds'])
    result = dict(points=points,missing=sorted(set(FRACTIONS)-points.keys()))
    if not result['missing']:
        for metric in ('gain','tuned'):
            result['normalized_auc_'+metric] = sum(
                (points[a][metric]+points[b][metric])*(b-a)/180
                for a,b in zip(FRACTIONS,FRACTIONS[1:]))
    return result


if __name__ == '__main__':
    print(json.dumps(summarize(map(Path,sys.argv[1:])),indent=2))

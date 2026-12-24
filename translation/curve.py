"""Summarize one matched S4 series. Different families get separate curves."""
import json
import math
import sys
from pathlib import Path

from sacrebleu.metrics import CHRF

from evaluation.translation_metrics import read
from .fit import FRACTIONS, TRAIN_HASH, DIGEST, load, manifest, sha


def checked_score(folder, stage, index, recorded):
    """Match the logged score to the complete, ID-aligned prediction file."""
    system = read(folder / f'{stage}.csv', index)
    pairs = [(i, system[i]['prediction']) for i in sorted(index)]
    predictions = [text for _, text in pairs]
    reference = [index[i]['en'] for i, _ in pairs]
    value = CHRF().corpus_score(predictions, [reference]).score
    if not math.isclose(value, recorded['chrF'], abs_tol=1e-8, rel_tol=0):
        raise ValueError(f'{stage} chrF disagrees with saved predictions')
    return value, sha(json.dumps(pairs, separators=(',', ':')).encode())


def summarize(paths):
    train, dev = load()
    index = {r['id']: r for r in dev}
    control = None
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
        base, digest = checked_score(folder, 'base', index, metrics['base'])
        if control is not None and digest != control:
            raise ValueError(f'Unmatched base predictions at {pct}%')
        control = digest
        tuned, _ = checked_score(folder, 'tuned', index, metrics['tuned'])
        points[pct] = dict(base=base,tuned=tuned,gain=tuned-base,seconds=metrics['seconds'])
    result = dict(points=points,base_sha256=control,missing=sorted(set(FRACTIONS)-points.keys()))
    if not result['missing']:
        for metric in ('gain','tuned'):
            result['normalized_auc_'+metric] = sum(
                (points[a][metric]+points[b][metric])*(b-a)/180
                for a,b in zip(FRACTIONS,FRACTIONS[1:]))
    return result


if __name__ == '__main__':
    print(json.dumps(summarize(map(Path,sys.argv[1:])),indent=2))

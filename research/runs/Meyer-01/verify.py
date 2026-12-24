"""Recompute all four conditions and paired contrasts from private artifacts."""
from evidence import validate
import hashlib
import json
import argparse
from pathlib import Path

from evaluation.translation_metrics import DEV, DIGEST, read, evaluate, compare, matches

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('root', type=Path)
parser.add_argument('--published', action='store_true',
                    help='Require the exact artifact inventory and hashes from results.json')
args = parser.parse_args()
root = args.root
rows = list(map(json.loads, DEV.read_text().splitlines()))
if hashlib.sha256(DEV.read_bytes()).hexdigest() != DIGEST:
    raise ValueError('Development hash mismatch')
systems = {}
result = {'dev': DIGEST, 'models': {}, 'contrasts': {}}
for trial in ['F1', 'F3']:
    directory = root / trial
    cfg, files = validate(directory, trial, published=args.published)
    log = json.loads((directory/'metrics.json').read_text())
    model = result['models'][trial] = dict(config=cfg, files=files, seconds=log['seconds'],
                                            peak_cuda_bytes=log['peak_cuda_bytes'])
    for stage in ['base','tuned']:
        system = read(directory/(stage+'.csv'), {r['id']:r for r in rows})
        systems[trial, stage] = system
        metrics, flags, _ = evaluate(rows, system)
        if log[stage]['n'] != metrics['n']:
            raise ValueError(f'{trial}: {stage} coverage mismatch')
        for key in ['chrF','chrFpp','BLEU']:
            if not abs(metrics[key]-log[stage][key]) < 1e-8:
                raise ValueError('Score mismatch')
        model[stage] = dict(chrf=metrics['chrF'], chrfpp=metrics['chrFpp'], bleu=metrics['BLEU'],
                            n=metrics['n'], flags=metrics['flags'], flagged=sum(map(bool,flags.values())))
for name, left, right in [('F1', ('F1','base'), ('F1','tuned')),
                          ('F3', ('F3','base'), ('F3','tuned')),
                          ('tuned_Qwen_minus_OPUS', ('F3','tuned'), ('F1','tuned'))]:
    contrasts = result['contrasts'][name] = {}
    for k in (0,8,10):
        drop = matches(k) if k else set()
        keep = [r for r in rows if r['id'] not in drop]
        def predictions(key):
            return [systems[key][r['id']]['prediction'] for r in keep]
        paired = compare(predictions(left), predictions(right), [r['en'] for r in keep],
                         [r['chapter'] for r in keep])
        contrasts[str(k)] = dict(n=len(keep), **paired)
print(json.dumps(result, indent=2))

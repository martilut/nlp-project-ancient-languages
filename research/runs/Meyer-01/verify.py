"""Recompute all four conditions and paired contrasts from private artifacts."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path

from evaluation.translation_metrics import DEV, DIGEST, read, evaluate, compare, matches


PUBLISHED = Path(__file__).with_name('results.json')
COMMON = {'config.json', 'metrics.json', 'loss.csv', 'base.csv', 'tuned.csv'}
WEIGHTS = {
    'F1': {'fit/adapter_config.json', 'fit/adapter_model.safetensors'},
    'F3': {'fit/config.json', 'fit/model.safetensors'},
}


def inventory(directory, trial, expected):
    """Check declared files locally without loading model weights."""
    files = {}
    root = directory.resolve()
    for entry in (root/'SHA256SUMS').read_text().splitlines():
        digest, name = entry.split(maxsplit=1)
        path = root/name
        if name in files or Path(name).is_absolute() or path.resolve() != path:
            raise ValueError(f'{trial}: duplicate or unsafe inventory path')
        if not path.is_file() or path.stat().st_size == 0:
            raise ValueError(f'{trial}: missing or empty file {name}')
        with path.open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError(f'{trial}: checksum mismatch for {name}')
        files[name] = digest
    missing = (COMMON | WEIGHTS[trial]) - files.keys()
    if missing:
        raise ValueError(f'{trial}: incomplete inventory, missing {sorted(missing)}')
    if expected is not None and files != expected:
        raise ValueError(f'{trial}: inventory differs from the published run')
    return files


def check_trial(directory, trial, published, *, replay=False):
    """Require the published recipe even when rerunning with fresh artifacts."""
    files = inventory(directory, trial, None if replay else published['files'])
    cfg = json.loads((directory/'config.json').read_text())
    # Includes the model revision, trial name, seed, one epoch, training hash
    # and the ordered seed-42 manifest for all 484 IDs. Library versions may vary.
    for field in ('args', 'train', 'dev', 'subset'):
        if cfg[field] != published['config'][field]:
            raise ValueError(f'{trial}: {field} differs from the frozen configuration')
    if cfg['dev'] != DIGEST or cfg['args']['run'] != trial:
        raise ValueError(f'{trial}: unexpected split or trial')
    with (directory/'loss.csv').open(newline='') as f:
        reader = csv.DictReader(f, strict=True)
        if reader.fieldnames != ['epoch', 'step', 'loss']:
            raise ValueError(f'{trial}: invalid loss header')
        steps = list(reader)
    if len(steps) != 484:
        raise ValueError(f'{trial}: expected 484 updates')
    for i, row in enumerate(steps):
        if (None in row or None in row.values() or row['epoch'] != '0'
                or row['step'] != str(i) or not math.isfinite(float(row['loss']))):
            raise ValueError(f'{trial}: invalid loss record at step {i}')
    return cfg, files


def verify(root, *, replay=False):
    raw = DEV.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Development digest mismatch')
    rows = list(map(json.loads, raw.splitlines()))
    refs = {r['id']: r for r in rows}
    published = json.loads(PUBLISHED.read_text())['models']
    trials = {t: check_trial(root/t, t, published[t], replay=replay) for t in WEIGHTS}
    systems = {}
    result = {'dev': DIGEST, 'models': {}, 'contrasts': {}}
    for trial, (cfg, files) in trials.items():
        directory = root/trial
        log = json.loads((directory/'metrics.json').read_text())
        model = result['models'][trial] = dict(config=cfg, files=files, seconds=log['seconds'],
                                                peak_cuda_bytes=log['peak_cuda_bytes'])
        for stage in ['base', 'tuned']:
            system = read(directory/(stage+'.csv'), refs)
            systems[trial, stage] = system
            metrics, flags, _ = evaluate(rows, system)
            if log[stage]['n'] != len(rows):
                raise ValueError(f'{trial}: {stage} coverage mismatch')
            for key in ['chrF', 'chrFpp', 'BLEU']:
                if not math.isclose(metrics[key], log[stage][key], abs_tol=1e-8, rel_tol=0):
                    raise ValueError(f'{trial}: {stage} {key} mismatch')
            model[stage] = dict(chrf=metrics['chrF'], chrfpp=metrics['chrFpp'], bleu=metrics['BLEU'],
                                n=metrics['n'], flags=metrics['flags'], flagged=sum(map(bool, flags.values())))
    for name, left, right in [('F1', ('F1','base'), ('F1','tuned')),
                              ('F3', ('F3','base'), ('F3','tuned')),
                              ('tuned_Qwen_minus_OPUS', ('F3','tuned'), ('F1','tuned'))]:
        contrasts = result['contrasts'][name] = {}
        for k in (0, 8, 10):
            drop = matches(k) if k else set()
            keep = [r for r in rows if r['id'] not in drop]
            def predictions(key):
                return [systems[key][r['id']]['prediction'] for r in keep]
            paired = compare(predictions(left), predictions(right), [r['en'] for r in keep],
                             [r['chapter'] for r in keep])
            contrasts[str(k)] = dict(n=len(keep), **paired)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--replay', action='store_true',
                        help='Check a fresh reproduction without requiring original file hashes')
    args = parser.parse_args()
    print(json.dumps(verify(args.root, replay=args.replay), indent=2, allow_nan=False))

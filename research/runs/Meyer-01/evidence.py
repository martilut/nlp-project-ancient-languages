"""Validation independent of Python's assertion settings."""
import csv
import hashlib
import json
import math
from pathlib import Path

from evaluation.translation_metrics import DIGEST
from fit import TRAIN_HASH

RESULTS = Path(__file__).with_name('results.json')
FULL = {'n': 484, 'sha256': '98bd83866514c57877fd937b4c9db629d20b83267181cae411c9df893b9b2706'}
WEIGHTS = {'F1': 'fit/adapter_model.safetensors', 'F3': 'fit/model.safetensors'}


def validate(directory, trial, *, published=False):
    required = {'config.json','metrics.json','base.csv','tuned.csv','loss.csv',WEIGHTS[trial],
                'fit/adapter_config.json' if trial == 'F1' else 'fit/config.json'}
    files = {}
    for entry in (directory/'SHA256SUMS').read_text().splitlines():
        digest, name = entry.split(maxsplit=1)
        path = (directory/name).resolve()
        if name in files or not path.is_relative_to(directory.resolve()) or not path.stat().st_size:
            raise ValueError('Invalid inventory entry')
        with path.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest() != digest:
                raise ValueError('Artifact checksum mismatch')
        files[name] = digest
    if not required.issubset(files):
        raise ValueError('Incomplete inventory')
    cfg = json.loads((directory/'config.json').read_text())
    record = json.loads(RESULTS.read_text())['models'][trial]
    if published and files != record['files']:
        raise ValueError(f'{trial}: inventory differs from published artifacts')
    expected = record['config']
    if (cfg['train'] != TRAIN_HASH or cfg['dev'] != DIGEST or cfg['subset'] != FULL
            or cfg['args'] != expected['args'] or cfg['args']['run'] != trial or cfg['args']['epochs'] != 1):
        raise ValueError('Unexpected trial configuration')
    with (directory/'loss.csv').open() as f:
        steps = list(csv.DictReader(f))
    if len(steps) != 484 or any(row['epoch'] != '0' or row['step'] != str(i)
                               or not math.isfinite(float(row['loss'])) for i,row in enumerate(steps)):
        raise ValueError('Expected finite steps 0 through 483 in epoch zero')
    return cfg, files

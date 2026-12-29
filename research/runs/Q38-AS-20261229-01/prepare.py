"""Reconstruct the successful worker inputs without any dev English."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PRIOR = HERE.parent / 'SIZE14-AS-20261229-01'
SPEC = json.loads((HERE / 'inventory.json').read_text())


def prepare(dev, train, dest):
    raw = dev.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SPEC['dev']:
        raise ValueError('Wrong development file')
    queries = [dict(id=r['id'], de=r['de']) for r in map(json.loads, raw.splitlines())]
    files = {'queries.json': json.dumps(queries, ensure_ascii=False).encode(),
             'meyer-train.jsonl': train.read_bytes(), 'condition': b'fit'}
    key = 'research/runs/Meyer-01/results.json'
    f1 = json.loads((ROOT / key).read_text())['models']['F1']
    if key in SPEC['inputs']:
        files[key] = json.dumps({'models': {'F1': {k: f1[k] for k in ('config','base','tuned')}}}).encode()
        files['orders.json'] = (PRIOR / 'orders.json').read_bytes()
    else:
        subset = f1['config']['subset']
        files['membership-config.json'] = json.dumps({'config': {'subset': subset}}).encode()
    for key in SPEC['inputs']:
        if key not in files:
            path = HERE / 'worker' / key
            files[key] = (path if path.exists() else PRIOR / 'worker' / key).read_bytes()
    if {k: hashlib.sha256(v).hexdigest() for k,v in files.items()} != SPEC['inputs']:
        raise ValueError('Worker input mismatch')
    dest.mkdir(mode=0o700, parents=True, exist_ok=False)
    for key, raw in files.items():
        path = dest / key
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(raw)
    (dest / 'model.sha256').write_text(''.join(f'{v}  {k}\n' for k,v in SPEC['stock'].items()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    for name in ('dev', 'train', 'dest'):
        parser.add_argument(name, type=Path)
    prepare(**vars(parser.parse_args()))

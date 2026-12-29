"""Build an isolated worker directory. Only the scoring host needs dev references."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPEC = json.loads((HERE / 'inventory.json').read_text())


def check(data, sha):
    if hashlib.sha256(data).hexdigest() != sha:
        raise ValueError('Input digest mismatch')
    return data


def prepare(dev, dest, train=None, adapters=None):
    rows = list(map(json.loads, check(dev.read_bytes(), SPEC['dev']).splitlines()))
    queries = json.dumps([dict(id=r['id'], de=r['de']) for r in rows], ensure_ascii=False)
    files = {'queries.json': queries.encode()}
    if SIZE:
        if not train:
            raise ValueError('Supply --train')
        files['meyer-train.jsonl'] = train.read_bytes()
        key = 'research/runs/Meyer-01/results.json'
        f1 = json.loads((ROOT / key).read_text())['models']['F1']
        files[key] = json.dumps({'models': {'F1': {k: f1[k] for k in ('config','base','tuned')}}}).encode()
        files['orders.json'] = (HERE / 'orders.json').read_bytes()
    else:
        if not adapters:
            raise ValueError('Supply --adapters with 42, 7 and 123 subdirectories')
        for key in SPEC['inputs']:
            if key.startswith('adapters/'):
                files[key] = (adapters / key.removeprefix('adapters/')).read_bytes()
    for path in (HERE / 'worker').rglob('*.py'):
        files[str(path.relative_to(HERE / 'worker'))] = path.read_bytes()
    if set(files) != set(SPEC['inputs']):
        raise ValueError('Incomplete worker input set')
    for key, raw in files.items():
        check(raw, SPEC['inputs'][key])
    dest.mkdir(mode=0o700, parents=True, exist_ok=False)
    for key, raw in files.items():
        (dest / key).parent.mkdir(parents=True, exist_ok=True)
        (dest / key).write_bytes(raw)
    (dest / 'condition').write_text('size' if SIZE else 'token')


SIZE = SPEC['task'] == 'SIZE14'
if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('dev', type=Path)
    parser.add_argument('dest', type=Path)
    parser.add_argument('--train' if SIZE else '--adapters', type=Path, required=True)
    prepare(**vars(parser.parse_args()))

"""B3: deterministic demonstrations and a balanced two-arm runner."""
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import product, combinations
import json
from pathlib import Path
import sys
import time
import os
from concurrent.futures import ThreadPoolExecutor

import client

ROOT, HERE = client.ROOT, client.HERE
TRAIN = '9dba1e0e085f51e9d2cd086a930dffa276508e58b11a7b27a1f7b6f2901d9d4d'


def examples():
    raw = (ROOT / 'data/local/meyer-train.jsonl').read_bytes()
    if sha256(raw).hexdigest() != TRAIN:
        raise ValueError('Wrong train split')
    train = {r['id']: r for r in map(json.loads, raw.splitlines())}
    with (ROOT / 'research/runs/A1-yaiiov-20261223-01/results/overlap.csv').open() as f:
        exclude = {int(r['a']) for r in csv.DictReader(f) if r['group_a'] == 'train'
                   and r['group_b'] == 'dev' and int(r['strict_words']) >= 8}
    pool = defaultdict(list)
    for i, r in train.items():
        size = len((r['de'] + r['en']).encode())
        if i not in exclude and 700 <= size < 1000:
            pool[r['chapter'].split('_')[0]].append(i)
    groups = defaultdict(list)
    for ids in product(pool['Sword'], pool['Dusack'], pool['Rapier']):
        demo = ''.join('German: ' + train[i]['de'] + '\nEnglish: ' + train[i]['en'] + '\n\n' for i in ids)
        words = tuple(sum(len(train[i][k].split()) for i in ids) for k in ('de', 'en'))
        groups[len(demo.encode())].append((ids, words, demo))
    choices = []
    for size, group in groups.items():
        for a, b in combinations(group, 2):
            if not set(a[0]).intersection(b[0]):
                distance = sum(abs(x-y) for x, y in zip(a[1], b[1]))
                rank = sha256(f'42:{a[0]}:{b[0]}'.encode()).hexdigest()
                choices.append(((distance, abs(size-2600), rank), a, b))
    _, a, b = min(choices)
    return dict(A=a, B=b)


def plan():
    return {k: dict(ids=ids, words=words, bytes=len(demo.encode()), digest=sha256(demo.encode()).hexdigest())
            for k, (ids, words, demo) in examples().items()}


def tasks():
    rows = client.development(ROOT / 'data/local/meyer-dev.jsonl')
    sets = examples()
    result = []
    for n, r in enumerate(rows):
        if any(r['id'] in ids for ids, _, _ in sets.values()):
            raise ValueError('Training overlap')
        pair = []
        for arm, (_, _, demo) in sets.items():
            body = ('Use these three examples of translation style.\n\n' + demo
                    + 'Translate only the following passage.\nGerman: ' + r['de'])
            pair.append(dict(id=arm+'-'+str(r['id']), de=body))
        result.append(pair[::-1] if n % 2 else pair)
    return result


def run(stage):
    os.umask(0o077)
    if stage == 'plan':
        print(json.dumps(plan(), indent=2))
        return
    if stage not in ('pilot', 'finish'):
        raise ValueError('Choose plan, pilot or finish')
    if json.loads((HERE/'examples.json').read_text()) != json.loads(json.dumps(plan())):
        raise ValueError('Example drift')
    pairs = tasks()
    folder = HERE / 'private' / 'outputs'
    start = HERE / 'private' / 'start'
    if stage == 'pilot':
        folder.mkdir(parents=True, exist_ok=False)
        start.write_text(str(time.time()))
    limit = float(start.read_text()) + 7200
    with ThreadPoolExecutor(2) as pool:
        for i, pair in enumerate(pairs[:2] if stage == 'pilot' else pairs):
            if i < 2 and stage == 'finish':
                for r in pair:
                    record = json.loads((folder / f"dev-{r['id']}.json").read_text())
                    if not client.validate(record, r).strip():
                        raise ValueError('Bad pilot')
                continue
            states = list(pool.map(lambda row: client.execute(row, folder, limit), pair))
            if i < 2 and states != ['ok', 'ok']:
                raise ValueError('Bad pilot')


if __name__ == '__main__':
    run(sys.argv[1])

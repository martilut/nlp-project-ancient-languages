"""Audit the archived raw suffixes, including batch padding."""
import argparse
import json
from pathlib import Path

from replay import SPEC, digest, matches


def summarize(rows, ids):
    if [r['id'] for r in rows] != ids:
        raise ValueError('Trace ID order mismatch')
    for i, row in enumerate(rows):
        raw = row['raw']
        end = next((j for j, token in enumerate(raw, 1) if token in row['stop']), None)
        length = end or len(raw)
        if not 0 < len(raw) <= 896 or (end is None and length != 896):
            raise ValueError('Unfinished generation')
        if any(token != row['pad'] for token in raw[length:]):
            raise ValueError('Unexpected tokens after stop')
        if (row['length'], row['eos'], row['cap'], row['batch']) != (
                length, end is not None, length == 896, i // 16):
            raise ValueError('Trace metadata mismatch')
    excluded = matches(8)
    strict = [r for r in rows if r['id'] not in excluded]
    return {key: {k: sum(row[k] for row in panel) for k in ('length','cap','eos','reason')}
            for key, panel in [('all', rows), ('strict', strict)]}


def audit(dev, output):
    if digest(dev) != SPEC['dev']:
        raise ValueError('Wrong dev digest')
    ids = [json.loads(line)['id'] for line in dev.read_text().splitlines()]
    result = {'all': {}, 'strict': {}}
    for model in ('base', 'tuned'):
        path = output / (model + '.trace')
        if digest(path) != SPEC['outputs'][path.name]:
            raise ValueError('Wrong trace digest')
        for label, totals in summarize(list(map(json.loads, path.read_text().splitlines())), ids).items():
            totals['tokens'] = totals.pop('length')
            result[label][model] = totals
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('dev', type=Path)
    parser.add_argument('output', type=Path)
    print(json.dumps(audit(**vars(parser.parse_args())), indent=2))

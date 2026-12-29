"""Recompute both development panels. No model or network needed."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT), str(HERE.parent / 'Meyer-Op26/replay')]
from evaluation.failure_detection import flags
from evaluation.overlap_analysis import matches
from evaluation.statistical_tests import ChapterSamples
from evaluation.translation_metrics import score
import relations

SPEC = json.loads((HERE / 'inventory.json').read_text())


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path, ids, pin):
    if pin and digest(path) != pin:
        raise ValueError('Wrong prediction digest')
    with path.open(newline='', encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f, strict=True))
    if [int(r['id']) for r in rows] != ids or len(set(ids)) != len(ids):
        raise ValueError('Duplicate, missing or misordered ID')
    if any(not isinstance(r.get('prediction'), str) or r.get('hit_limit') not in
           ('True', 'False') or None in r for r in rows):
        raise ValueError('Malformed prediction')
    return dict(zip(ids, rows, strict=True))


def panel(rows, systems, pairs):
    samples = ChapterSamples([r['chapter'] for r in rows])
    metrics, paired, curves = {}, {}, {}
    for name, system in systems.items():
        hyp = [system[r['id']]['prediction'] for r in rows]
        curves[name] = samples.scores(hyp, [[r['en'] for r in rows]])
        diagnostics = [flags(r['de'], p) for r, p in zip(rows, hyp, strict=True)]
        slots, _ = relations.evaluate(rows, system)
        metrics[name] = dict(score(rows, system), empty=sum(not s.strip() for s in hyp),
            flagged=sum(map(bool, diagnostics)), flags=dict(Counter(f for v in diagnostics for f in v)),
            legacy=sum(system[r['id']]['hit_limit'] == 'True' for r in rows), relations=slots)
    for a, b in pairs:
        paired[f'{a} minus {b}'] = samples.summarize(curves[a] - curves[b])
    return dict(metrics=metrics, paired=paired, chapters=samples.chapters)


def replay(dev, archive, outputs, fresh=False):
    if digest(dev) != SPEC['dev']:
        raise ValueError('Wrong development file')
    rows = list(map(json.loads, dev.read_text().splitlines()))
    ids = [r['id'] for r in rows]
    systems = {}
    for name, item in SPEC['systems'].items():
        path = (outputs if item['new'] else archive) / item['file']
        pin = None if fresh and item['new'] else item['sha256']
        systems[name] = read(path, ids, pin)
    excluded = matches(8)
    strict = [r for r in rows if r['id'] not in excluded]
    if (len(rows), len(strict)) != (98, 89):
        raise ValueError('Unexpected membership')
    return {key: panel(part, systems, SPEC['pairs']) for key, part in [('all', rows), ('strict', strict)]}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('dev', type=Path)
    parser.add_argument('archive', type=Path)
    parser.add_argument('outputs', type=Path)
    parser.add_argument('--fresh', action='store_true', help='allow new challenger files only')
    print(json.dumps(replay(**vars(parser.parse_args())), indent=2, allow_nan=False))

"""Recompute the aggregate using the six archived, private prediction files."""
import argparse
import csv
import hashlib
import json
import statistics
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

import sacrebleu
from sacrebleu.metrics import BLEU, CHRF

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from evaluation.failure_detection import flags
from evaluation.overlap_analysis import matches
from evaluation.statistical_tests import ChapterSamples

SEEDS = (42, 7, 123)
DEV = 'f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72'
METRIC = CHRF()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def read(path, sha):
    raw = path.read_bytes()
    if digest(raw) != sha:
        raise ValueError(f'Unexpected file digest for {path.name}')
    rows = list(csv.DictReader(raw.decode('utf-8-sig').splitlines(keepends=True), strict=True))
    if len(rows) != 98 or len({int(r['id']) for r in rows}) != 98:
        raise ValueError('Expected 98 distinct IDs')
    if any(set(r) != {'id', 'prediction', 'hit_limit'} or r['hit_limit'] not in
           ('True', 'False') or r['prediction'] is None for r in rows):
        raise ValueError('Unexpected prediction record')
    return {int(r['id']): r['prediction'] for r in rows}


def select(triple):
    if len(triple) != 3:
        raise ValueError('Need three candidates in the frozen order')
    sums = [0.0] * 3
    for i, j in combinations(range(3), 2):
        x, y = triple[i], triple[j]
        s = (METRIC.sentence_score(x, [y]).score + METRIC.sentence_score(y, [x]).score) / 2
        sums[i] += s
        sums[j] += s
    return sums.index(max(sums)), sums.count(max(sums)) > 1


def choose(folder, fresh):
    pins = json.loads((HERE / 'inventory.json').read_text())
    systems, digests = {}, {}
    for item in pins:
        seed, stage = item['seed'], item['stage']
        path = folder / f'q8-{seed}' / f'{stage}.csv'
        key = f'{stage}-{seed}'
        sha = digest(path.read_bytes()) if fresh else item['csv']
        digests[key] = sha
        systems[key] = read(path, sha)
    ids = list(systems['base-42'])
    if any(list(p) != ids for p in systems.values()):
        raise ValueError('ID order mismatch')
    picks = [select([systems[f'tuned-{s}'][i] for s in SEEDS]) for i in ids]
    systems['consensus'] = {i: systems[f'tuned-{SEEDS[j]}'][i]
                            for i, (j, _) in zip(ids, picks, strict=True)}
    winners = [f'{j+1:02d}-{SEEDS[j]}' for j, _ in picks]
    return systems, dict(inputs=digests, counts=dict(Counter(winners)), ties=sum(t for _, t in picks),
                         digest=digest(json.dumps(list(zip(ids, winners))).encode()))


def panel(rows, systems):
    samples = ChapterSamples([r['chapter'] for r in rows])
    ref = [[r['en'] for r in rows]]
    scores, metrics, comparisons = {}, {}, {}
    for key, system in systems.items():
        pred = [system[r['id']] for r in rows]
        errors = [flags(r['de'], p) for r, p in zip(rows, pred, strict=True)]
        scores[key] = samples.scores(pred, ref)
        metrics[key] = dict(chrF=float(scores[key][0]),
                            chrFpp=CHRF(word_order=2).corpus_score(pred, ref).score,
                            BLEU=BLEU().corpus_score(pred, ref).score,
                            empty=sum(not s.strip() for s in pred),
                            flagged=sum(bool(x) for x in errors),
                            flags=dict(Counter(f for x in errors for f in x)))
    for seed in SEEDS:
        tuned = f'tuned-{seed}'
        for a, b in ((tuned, f'base-{seed}'), ('consensus', tuned)):
            pair = samples.summarize(scores[a] - scores[b])
            pair['without_chapter'] = list(pair['without_chapter'].values())
            comparisons[f'{a} minus {b}'] = pair
    values = [metrics[f'tuned-{s}']['chrF'] for s in SEEDS]
    return dict(n=len(rows), metrics=metrics, paired=comparisons,
                mean=statistics.mean(values), sd=statistics.stdev(values))


def replay(dev, folder, fresh=False):
    if sacrebleu.__version__ != '2.5.1':
        raise ValueError('Use SacreBLEU 2.5.1')
    systems, audit = choose(folder, fresh)
    raw = dev.read_bytes()
    if digest(raw) != DEV:
        raise ValueError('Unexpected development panel')
    rows = list(map(json.loads, raw.splitlines()))
    if [r['id'] for r in rows] != list(systems['consensus']):
        raise ValueError('ID alignment')
    excluded = matches(8)
    filtered = [r for r in rows if r['id'] not in excluded]
    if len(filtered) != 89:
        raise ValueError('Overlap panel mismatch')
    return dict(dev_sha256=DEV, selection=audit, full=panel(rows, systems),
                filtered=panel(filtered, systems))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('dev', type=Path)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--fresh', action='store_true', help='record new input hashes instead of enforcing archive pins')
    print(json.dumps(replay(**vars(parser.parse_args())), indent=2, allow_nan=False))

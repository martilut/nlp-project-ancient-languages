"""Frozen, reference-free QDUEL consensus followed by private development scoring."""
from collections import Counter
import csv
import hashlib
from itertools import combinations
import json
from math import fsum
from pathlib import Path
import sys

import sacrebleu
from sacrebleu.metrics import CHRF, BLEU

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from evaluation.overlap_analysis import matches
from evaluation.statistical_tests import ChapterSamples

RUNS = tuple(f'QDUEL-0{n}' for n in range(1, 5))
DEV_HASH = 'f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72'
METRIC = CHRF()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def agree(a, b):
    return (METRIC.sentence_score(a, [b]).score + METRIC.sentence_score(b, [a]).score) / 2


def select(candidates):
    names = sorted(candidates)
    if len(names) < 2:
        raise ValueError('Need at least two candidates')
    votes = {name: [] for name in names}
    for left, right in combinations(names, 2):
        score = agree(candidates[left], candidates[right])
        votes[left].append(score)
        votes[right].append(score)
    means = {k: fsum(v) / len(v) for k, v in votes.items()}
    ties = [k for k in names if means[k] == max(means.values())]
    return ties[0], len(ties) > 1


def choose_all(fits):
    # Authenticate and select on candidate files only. No human reference enters this step.
    pins = {}
    for line in (HERE.parent / 'QDUEL-01' / 'artifacts.sha256').read_text().splitlines():
        sha, path = line.split(maxsplit=1)
        pins[path] = sha
    systems = {}
    hashes = {}
    for k in RUNS:
        key = k + '/tuned.csv'
        f = fits / key
        hashes[k] = digest(f.read_bytes())
        if hashes[k] != pins[key]:
            raise ValueError(f'Wrong prediction artifact for {k}')
        with f.open(newline='') as stream:
            rows = list(csv.DictReader(stream))
        if len(rows) != 98 or len({int(r['id']) for r in rows}) != 98:
            raise ValueError('Expected 98 distinct predictions')
        if any(r['hit_limit'] not in ('True', 'False') for r in rows):
            raise ValueError('Unexpected length flag')
        systems[k] = {int(r['id']): r for r in rows}
    ids = list(systems[RUNS[0]])
    if any(list(by_id) != ids for by_id in systems.values()):
        raise ValueError('Input ID alignment')
    audit = {}
    for omit in (None, *RUNS):
        key = 'consensus' if not omit else 'without-' + omit
        members = [k for k in RUNS if k != omit]
        selections = []
        for i in ids:
            selections.append(select({k: systems[k][i]['prediction'] for k in members}))
        winners = [k for k, _ in selections]
        systems[key] = {i: systems[k][i] for i, k in zip(ids, winners, strict=True)}
        audit[key] = dict(chosen=dict(Counter(winners)), ties=sum(t for _, t in selections),
                          selection_sha256=digest(json.dumps(list(zip(ids, winners))).encode()),
                          changed_from_01=sum(systems[key][i]['prediction'] != systems[RUNS[0]][i]['prediction'] for i in ids))
    return ids, systems, hashes, audit


def score(devfile, fits):
    if sacrebleu.__version__ != '2.5.1':
        raise ValueError('Use SacreBLEU 2.5.1')
    ids, systems, hashes, audit = choose_all(fits)
    raw = devfile.read_bytes()
    if digest(raw) != DEV_HASH:
        raise ValueError('Unexpected development panel')
    dev = [json.loads(line) for line in raw.splitlines()]
    if ids != [r['id'] for r in dev]:
        raise ValueError('Reference alignment')
    exclude = matches(8)
    if len(set(ids) - exclude) != 89:
        raise ValueError('Unexpected eight-word overlap panel')
    panels = {}
    for title, subset in [('full', dev), ('no_overlap', [r for r in dev if r['id'] not in exclude])]:
        samples = ChapterSamples([r['chapter'] for r in subset])
        refs = [[r['en'] for r in subset]]
        scores, summary, comparisons = {}, {}, {}
        for k, by_id in systems.items():
            rows = [by_id[r['id']] for r in subset]
            hyp = [r['prediction'] for r in rows]
            scores[k] = samples.scores(hyp, refs)
            summary[k] = dict(chrF=float(scores[k][0]), chrFpp=CHRF(word_order=2).corpus_score(hyp, refs).score,
                              BLEU=BLEU().corpus_score(hyp, refs).score, empty=sum(not s.strip() for s in hyp),
                              capped=sum(r['hit_limit']=='True' for r in rows))
        for k in audit:
            for baseline in (RUNS[0], RUNS[2]):
                result = samples.summarize(scores[k] - scores[baseline])
                result['without_chapter'] = list(result['without_chapter'].values())
                comparisons[k + ' minus ' + baseline] = result
        panels[title] = dict(n=len(subset), scores=summary, paired=comparisons)
    return dict(dev_sha256=DEV_HASH, prediction_sha256=hashes, selection=audit, panels=panels)


if __name__ == '__main__':
    print(json.dumps(score(Path(sys.argv[1]), Path(sys.argv[2])), ensure_ascii=False, indent=2, allow_nan=False))

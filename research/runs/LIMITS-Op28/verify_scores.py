"""Offline aggregate verification with owner-supplied development artifacts."""
import csv
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from sacrebleu.metrics import BLEU, CHRF

ROOT = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_text())


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def samples(chapters, systems, reference):
    metric = CHRF()
    names = sorted(set(chapters))
    n = len(names)
    weights = np.random.default_rng(42).multinomial(n, [1/n]*n, 10000)
    full = np.ones(n, dtype=int)
    matrix = np.vstack([full, full-np.eye(n, dtype=int), weights])
    unique, inverse = np.unique(matrix, return_inverse=True, axis=0)
    for name, predictions in systems.items():
        stats = np.asarray(metric._extract_corpus_statistics(predictions, [reference]))
        grouped = np.array([stats[np.asarray(chapters) == key].sum(axis=0) for key in names])
        scores = [metric._compute_score_from_stats(row.tolist()).score for row in unique @ grouped]
        yield name, np.array(scores)[inverse.ravel()]


def check(delta, expected):
    np.testing.assert_allclose(delta[0], expected['delta_chrF'], atol=1e-8)
    np.testing.assert_allclose(np.percentile(delta[8:], [2.5, 97.5]), expected['interval95'], atol=1e-8)
    np.testing.assert_allclose([min(delta[1:8]), max(delta[1:8])], expected['leave_one_range'], atol=1e-8)


def verify(folder):
    if not __debug__:
        raise RuntimeError("Enable Python assertions")
    meta = read(ROOT/'identity.json')
    metrics = read(ROOT/'metrics.json')
    source = folder/'meyer-dev.jsonl'
    assert digest(source) == meta['sources'][source.name]
    dev = list(map(json.loads, source.open()))
    assert len(dev) == len({x['id'] for x in dev}) == 98
    chapters = [r['chapter'] for r in dev]
    assert len(set(chapters)) == 7
    reference = [r['en'] for r in dev]
    systems = {}
    for name, key in meta['prediction_files'].items():
        path = folder / (name + ('.jsonl' if name.endswith('-new') else '.csv'))
        assert digest(path) == key, name
        with path.open() as stream:
            rows = list(map(json.loads, stream)) if path.suffix == '.jsonl' else list(csv.DictReader(stream))
        assert [int(r['id']) for r in rows] == [r['id'] for r in dev]
        predictions = [r['prediction'] for r in rows]
        systems[name] = predictions
        scores = metrics['arms'][name]
        for metric, field in [(CHRF(), 'chrF'), (CHRF(word_order=2), 'chrFpp'), (BLEU(), 'BLEU')]:
            value = metric.corpus_score(predictions, [reference]).score
            assert abs(value - scores[field]) < 1e-8
        capped = [any(part['cap'] for part in r['parts']) if 'parts' in r
                  else r['hit_limit'].lower() == 'true' for r in rows]
        assert sum(capped) == scores['cap']
        assert sum(not p.strip() for p in predictions) == scores['empty']
    assert systems.keys() == metrics['arms'].keys()
    draws = dict(samples(chapters, systems, reference))
    primary = []
    for label, estimate in metrics['paired'].items():
        a, b = label.split(' minus ')
        diff = draws[a] - draws[b]
        check(diff, estimate)
        if a.startswith(('letters', 'opus-letters')) and b.startswith(('replay', 'opus-replay')):
            primary.append(diff)
    if primary:
        assert len(primary) == 3
        check(np.mean(primary, axis=0), metrics['diagnostic_fixed_seed_mean']['all'])
    print(len(systems), 'conditions and', len(metrics['paired']), 'paired estimates verified')


if __name__ == '__main__':
    verify(Path(sys.argv[1]))

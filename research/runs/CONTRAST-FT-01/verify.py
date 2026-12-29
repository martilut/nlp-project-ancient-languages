"""Recompute the aggregate decision and paired chapter uncertainty offline."""
import json
import math
from pathlib import Path
import numpy as np


def bootstrap(counts, sums):
    assert len(counts) == len(sums) == 7 and sum(counts) == 62
    assert min(counts) > 0
    full = np.ones(7, dtype=int)
    rng = np.random.default_rng(42)
    weights = rng.multinomial(7, full / 7, size=10000)
    leave = full - np.eye(7, dtype=int)
    combined = np.vstack([full, leave, weights])
    ratios = (combined @ sums) / (combined @ counts)
    return ratios[0], ratios[1:8], np.percentile(ratios[8:], [2.5, 97.5])


def gate(lower, delta):
    return lower > 0 and delta >= -0.5


def verify(result, registry):
    primary = result['primary']
    by = result['chapter_totals']
    assert len(by) == primary['chapters'] == 7
    n = [c['n'] for c in by]
    a, b = [[c[key] for c in by] for key in ('control', 'contrast')]
    assert all(0 <= x <= i and 0 <= y <= i for x, y, i in zip(a, b, n))
    delta, leave, interval = bootstrap(n, np.subtract(b, a))
    assert np.allclose([sum(a)/62, sum(b)/62], primary['rates'], atol=1e-12, rtol=0)
    assert np.allclose(leave, primary['leave'], atol=1e-12, rtol=0)
    assert np.allclose(interval, primary['ci'], atol=1e-12, rtol=0)
    assert math.isclose(delta, primary['delta'], abs_tol=1e-12)
    assert sum(primary['paired'].values()) == primary['n'] == 272
    assert sum(primary[k] for k in ('wins','losses','ties')) == primary['sources'] == 62
    for i, key in enumerate(result['conditions']):
        row, = [r for r in registry if r['id'] == key]
        assert row['n'] == 98 and row['evidence'].endswith('/report.md')
        for metric in ('chrF','chrFpp','BLEU'):
            assert row[metric] == result['full']['arms'][i][metric]
        for group, size in [('full',98),('clean',89)]:
            arm = result[group]['arms'][i]
            assert arm['n'] == size
            for entry in result[group]['paired']:
                a1, b1 = result[group]['arms']
                assert math.isclose(b1[entry['metric']]-a1[entry['metric']], entry['delta'], abs_tol=1e-9)
        diag = result['diagnostics'][i]
        assert diag['coverage']['dev']['n'] == 98 and diag['coverage']['edits']['n'] == 443
        assert sum(r['n'] for r in diag['edits'].values()) == 443
        assert diag['edits']['direction']['directional_shift'] == primary['paired'].get('both',0) + primary['paired'].get(('lost','gained')[i],0)
    assert gate(interval[0], result['full']['paired'][0]['delta']) == result['gate']


if __name__ == '__main__':
    here = Path(__file__).resolve().parent
    verify(json.loads((here/'aggregate.json').read_text()),
           json.loads((here.parents[2]/'docs/experiments.json').read_text()))
    print('Paired direction, gate, coverage, metric deltas and registry agree.')

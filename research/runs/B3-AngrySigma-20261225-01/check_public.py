"""Public arithmetic and manifest checks. Requires only the standard library."""
from collections import Counter
import csv
import json
from pathlib import Path
import re
import unittest

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = json.loads((HERE/'results.json').read_text())
EXAMPLES = json.loads((HERE/'examples.json').read_text())
with (ROOT/'data/meyer-splits.csv').open() as f:
    SPLITS = {int(r['id']): r for r in csv.DictReader(f)}
DEV = {i for i, r in SPLITS.items() if r['split'] == 'dev'}


class Public(unittest.TestCase):
    def test_examples(self):
        self.assertEqual(len(set(EXAMPLES['A']['ids']+EXAMPLES['B']['ids'])), 6)
        for arm in 'AB':
            group = EXAMPLES[arm]
            self.assertEqual(group['words'], [210, 226])
            self.assertEqual(group['bytes'], 2600)
            rows = [SPLITS[i] for i in group['ids']]
            self.assertEqual({r['split'] for r in rows}, {'train'})
            self.assertEqual([r['chapter'].split('_')[0] for r in rows], ['Sword','Dusack','Rapier'])

    def test_manifests(self):
        pairs = [line.split() for line in (HERE/'artifacts.sha256').read_text().splitlines()]
        self.assertEqual(len(pairs), 196)
        self.assertEqual({p for h, p in pairs}, {f'dev-{arm}-{i}.json' for arm in 'AB' for i in DEV})
        self.assertTrue(all(re.fullmatch('[a-f0-9]{64}', h) for h, p in pairs))

    def test_contrasts(self):
        for panel in ['primary', 'pronoun_mapping']:
            scores = RESULTS[panel]['scores']
            a, b, z = (scores[k]['chrF'] for k in ('A','B','zero'))
            for name, value in {'mean_minus_zero': (a+b)/2-z, 'B_minus_A': b-a,
                                'A_minus_zero': a-z, 'B_minus_zero': b-z}.items():
                result = RESULTS[panel]['comparisons'][name]
                self.assertAlmostEqual(result['delta_chrF'], value)
                self.assertEqual((result['draws'],result['seed']), (10000,42))
                self.assertEqual(len(result['without_chapter']), 7)
                self.assertLessEqual(*result['interval95'])
        for name, change in RESULTS['change_in_contrasts'].items():
            self.assertAlmostEqual(change['delta_chrF'],
                RESULTS['pronoun_mapping']['comparisons'][name]['delta_chrF'] -
                RESULTS['primary']['comparisons'][name]['delta_chrF'])
        self.assertAlmostEqual(RESULTS['primary']['scores']['zero']['chrF'], 50.66193000863337)

    def test_usage(self):
        counts = Counter()
        for arm in 'AB':
            diag = RESULTS['diagnostics'][arm]
            res = diag['resources']
            self.assertEqual(sum(res['status'].values()), len(DEV))
            self.assertEqual(diag['nonempty'], res['status'].get('ok', 0))
            self.assertTrue(set(map(int, diag['flagged'])) <= DEV)
            counts.update(res['status'])
        self.assertEqual(dict(counts), RESULTS['total']['status'])
        for k in ['input_tokens','output_tokens','cached_input_tokens','reasoning_output_tokens']:
            self.assertEqual(RESULTS['total'][k], sum(
                RESULTS['diagnostics'][arm]['resources'][k] for arm in 'AB'))

    def test_registry(self):
        data = json.loads((ROOT/'docs/experiments.json').read_text())
        for arm in 'AB':
            row, = [r for r in data if r['id'] == HERE.name+'-'+arm]
            self.assertEqual(row['n'], len(DEV))
            self.assertEqual(row['flagged'], len(RESULTS['diagnostics'][arm]['flagged']))
            for k, value in RESULTS['primary']['scores'][arm].items():
                self.assertEqual(row[k], value)


if __name__ == '__main__':
    unittest.main()

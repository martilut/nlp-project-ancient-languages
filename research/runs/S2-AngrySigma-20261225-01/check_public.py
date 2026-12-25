"""Public consistency checks without the translations, credentials or model calls."""
import csv
import json
import re
import unittest
from pathlib import Path
from chart import render

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE/'results.json').read_text())


class TestReport(unittest.TestCase):
    def test_selection(self):
        with (HERE.parent/'B2-AngrySigma-20261223-01/source-checks.csv').open() as f:
            old = {int(row['id']): row for row in csv.DictReader(f)}
        cases = DATA['cases']
        self.assertEqual(len(cases), 24)
        self.assertEqual(set(old), {c['id'] for c in cases})
        for case in cases:
            before = old[case['id']]
            self.assertEqual(before['category'], case['category'])
            self.assertEqual(int(before['paired']), case['glm_paired'])
            self.assertEqual(case['paired'], case['original'] * case['edit'])
            self.assertGreater(case['Qwen_chrF'], case['Astra_chrF'])
        for field in ('paired', 'glm_paired', 'Astra', 'GLM'):
            self.assertEqual([x[field] for x in cases], [1]*24)
        self.assertEqual([x['id'] for x in cases if not x['Qwen']], [1252])
        self.assertEqual(sum(x['identical'] for x in cases), 0)
        self.assertEqual(sum(x['category'] != 'detail' for x in cases), 18)

    def test_differences(self):
        for name, n in [('all', 98), ('selected', 24), ('movement', 18), ('remaining', 74),
                        ('fresh', 24), ('pronoun_mapping', 98), ('pronoun_deletion', 98),
                        ('exclude8', 89), ('exclude10', 97)]:
            panel = DATA[name]
            self.assertEqual(panel['n'], n)
            for model in ('Qwen', 'GLM'):
                x = panel[model+'_minus_Astra']
                self.assertAlmostEqual(x['delta_chrF'], panel['chrF'][model]-panel['chrF']['Astra'])
                self.assertEqual((x['draws'], x['seed']), (10000, 42))
                self.assertLess(x['interval95'][0], x['interval95'][1])
        self.assertAlmostEqual(DATA['fresh']['change']['delta_chrF'],
                               DATA['fresh']['chrF']['Astra']-DATA['selected']['chrF']['Astra'])
        for name in ('all', 'pronoun_mapping', 'pronoun_deletion'):
            panel = DATA[name]
            for m, result in (DATA if name == 'all' else panel)['by_budget'].items():
                self.assertAlmostEqual(result['delta_chrF'], panel['chrF'][m]-panel['chrF']['Astra'])
            if name != 'all':
                self.assertAlmostEqual(panel['gap_change']['delta_chrF'],
                    panel['Qwen_minus_Astra']['delta_chrF']-DATA['all']['Qwen_minus_Astra']['delta_chrF'])

    def test_inventory(self):
        pairs = [line.split() for line in (HERE/'artifacts.sha256').read_text().splitlines()]
        self.assertEqual(len(pairs), 64)
        self.assertEqual(len({f for h, f in pairs}), 64)
        self.assertEqual(sum(f.startswith('responses/') for h, f in pairs), 48)
        self.assertTrue(all(re.fullmatch('[a-f0-9]{64}', h) for h, f in pairs))

    def test_render(self):
        self.assertEqual((HERE/'budget.svg').read_text(), render(DATA))


if __name__ == '__main__':
    unittest.main()

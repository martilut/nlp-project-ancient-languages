import json
from pathlib import Path
import tempfile
import unittest

import replay

HERE = replay.HERE


class Audit(unittest.TestCase):
    def test_digest_and_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'sample.csv'
            path.write_text('id,prediction,hit_limit\n1,one,False\n2,two,False\n')
            pin = replay.digest(path)
            self.assertEqual(len(replay.read(path, [1, 2], pin)), 2)
            for ids in ([2, 1], [1], [1, 1]):
                with self.assertRaises(ValueError):
                    replay.read(path, ids, pin)
            path.write_text(path.read_text().replace('one', 'changed'))
            with self.assertRaises(ValueError):
                replay.read(path, [1, 2], pin)

    def test_source_pins(self):
        pins = replay.SPEC['inputs']
        sources = list((HERE / 'worker').rglob('*.py'))
        self.assertTrue(sources)
        for f in sources:
            self.assertEqual(replay.digest(f), pins[str(f.relative_to(HERE / 'worker'))])

    def test_panel(self):
        data = json.loads((HERE / 'aggregate.json').read_text())
        lengths = json.loads((HERE / 'coverage.json').read_text())
        for label, n in [('all', 98), ('strict', 89)]:
            panel = data[label]
            self.assertEqual(len(panel['chapters']), 7)
            for k, v in panel['metrics'].items():
                self.assertEqual(v['n'], n)
                slots = v['relations']['all']
                f1 = 2 * slots['matched'] / (slots['gold_proxy'] + slots['found'])
                self.assertEqual(round(f1, 4), slots['f1'])
                if replay.SPEC['systems'][k]['new']:
                    self.assertEqual(lengths[label][k]['eos'], n)
                    self.assertEqual(lengths[label][k]['cap'], 0)
            for a, b in replay.SPEC['pairs']:
                pair = panel['paired'][f'{a} minus {b}']
                self.assertEqual(len(pair['without_chapter']), 7)
                self.assertEqual(pair['draws'], 10000)
                self.assertAlmostEqual(pair['delta_chrF'],
                    panel['metrics'][a]['chrF'] - panel['metrics'][b]['chrF'])

    def test_registry(self):
        docs = replay.ROOT / 'docs'
        rows = {r['id']: r for r in json.loads((docs / 'experiments.json').read_text())}
        metrics = json.loads((HERE / 'aggregate.json').read_text())['all']['metrics']
        for k, spec in replay.SPEC['systems'].items():
            if spec['new']:
                row = rows[HERE.name + '-' + k]
                for field in ('n', 'chrF', 'chrFpp', 'BLEU', 'empty', 'flagged'):
                    self.assertEqual(row[field], metrics[k][field])
        if replay.SPEC['task'] == 'TOKEN8':
            self.assertEqual(rows[HERE.name + '-setup']['status'], 'failed')

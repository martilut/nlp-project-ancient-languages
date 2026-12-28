import json
import statistics
import unittest

import replay


class Checks(unittest.TestCase):
    def test_vote(self):
        self.assertEqual(replay.select(['three steps', 'three steps', 'parry']), (0, True))
        self.assertEqual(replay.select(['stop', 'stop', 'stop']), (0, True))
        with self.assertRaises(ValueError):
            replay.select(['one', 'two'])

    def test_pins(self):
        with self.assertRaises(ValueError):
            replay.read(replay.HERE / 'coverage.json', '0'*64)

    def test_aggregate(self):
        data = json.loads((replay.HERE / 'aggregate.json').read_text())
        self.assertEqual(sum(data['selection']['counts'].values()), 98)
        for key, n in [('full', 98), ('filtered', 89)]:
            p = data[key]
            self.assertEqual(p['n'], n)
            metrics = p['metrics']
            scores = [metrics[f'tuned-{s}']['chrF'] for s in replay.SEEDS]
            self.assertAlmostEqual(statistics.mean(scores), p['mean'])
            self.assertAlmostEqual(statistics.stdev(scores), p['sd'])
            for name, result in p['paired'].items():
                a, b = name.split(' minus ')
                self.assertAlmostEqual(metrics[a]['chrF'] - metrics[b]['chrF'], result['delta_chrF'])
                self.assertEqual(len(result['without_chapter']), 7)

    def test_board(self):
        rows = json.loads((replay.HERE.parents[2] / 'docs/experiments.json').read_text())
        metrics = json.loads((replay.HERE / 'aggregate.json').read_text())['full']['metrics']
        records = {r['id']: r for r in rows}
        for name, result in metrics.items():
            row = records[replay.HERE.name + '-' + name]
            for field in ('chrF', 'chrFpp', 'BLEU', 'empty', 'flagged'):
                self.assertEqual(row[field], result[field])
        self.assertEqual(records[replay.HERE.name + '-lost-7']['status'], 'failed')

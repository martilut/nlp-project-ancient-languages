"""Offline B3 checks. No external service or real texts required."""
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import client
import experiment
import score


class B3(unittest.TestCase):
    def test_examples(self):
        plan = json.loads((client.HERE / 'examples.json').read_text())
        self.assertEqual(len(set(plan['A']['ids']+plan['B']['ids'])), 6)
        for arm in 'AB':
            self.assertEqual(plan[arm]['words'], [210, 226])
            self.assertEqual(plan[arm]['bytes'], 2600)

    def test_inputs(self):
        examples = {'A': ([1], [], 'Demo one.'), 'B': ([2], [], 'Demo two.')}
        dev = [dict(id=i, de='SYNTHETIC', en='HIDDEN') for i in [3, 4]]
        with patch.object(experiment, 'examples', return_value=examples), \
             patch.object(client, 'development', return_value=dev):
            tasks = experiment.tasks()
            self.assertEqual([[r['id'] for r in p] for p in tasks], [['A-3', 'B-3'], ['B-4', 'A-4']])
            for pair in tasks:
                for r in pair:
                    req = client.request(r)
                    self.assertTrue(req.endswith(b'German: SYNTHETIC'))
                    self.assertNotIn(b'HIDDEN', req)
            dev[0]['id'] = 1
            with self.assertRaises(ValueError):
                experiment.tasks()

    def test_mismatch_and_tools(self):
        row = dict(id='A-1', de='SYNTHETIC')
        r = dict(key='dev-A-1', cmd=['codex', *client.ARGS],
                 sha256=sha256(client.request(row)).hexdigest(), status='ok', rc=0,
                 errors=[], events=list(client.EVENTS), usage=[{}], prediction='output')
        self.assertEqual(client.validate(r, row), 'output')
        with self.assertRaises(ValueError):
            client.validate(r, dict(row, de='changed'))
        r['events'].insert(2, 'tool_call')
        with self.assertRaises(ValueError):
            client.validate(r, row)

    def test_partial(self):
        with tempfile.TemporaryDirectory() as d:
            pairs = [[dict(id=f'{k}-{i}') for k in 'AB'] for i in range(98)]
            with self.assertRaises(ValueError):
                score.archive(Path(d), pairs)

    def test_contrasts(self):
        rows = [dict(chapter=str(i % 3), en='He holds his sword in the right hand.') for i in range(9)]
        a = [r['en'] for r in rows]
        b = ['They hold their sword in the right hand.']*len(rows)
        systems = {'A': a, 'B': b, 'zero': ['']*len(rows)}
        result, draws = score.score(rows, systems, lambda s: s)
        stats = result['scores']
        diff = result['comparisons']
        self.assertAlmostEqual(diff['mean_minus_zero']['delta_chrF'],
                               (stats['A']['chrF'] + stats['B']['chrF'])/2)
        self.assertAlmostEqual(diff['B_minus_A']['delta_chrF'], stats['B']['chrF']-stats['A']['chrF'])
        self.assertEqual(draws['A'].shape, (10004,))

    def test_screen(self):
        self.assertEqual(score.normalize('He helps him with his shield.'), 'They helps them with their shield.')
        self.assertEqual(score.grams('a b c d e f g'), set())
        self.assertEqual(len(score.grams('a b c d e f g h')), 1)


if __name__ == '__main__':
    unittest.main()

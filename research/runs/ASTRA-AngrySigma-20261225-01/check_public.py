"""Public arithmetic and synthetic CLI checks. No network or private files."""
import json
from hashlib import sha256
from pathlib import Path
import subprocess
import tempfile
import time
import unittest
from unittest.mock import patch

from translate import ROOT, HERE, execute, validate, development


class Public(unittest.TestCase):
    def test_registry(self):
        results = json.loads((HERE / 'scores.json').read_text())
        rows = json.loads((ROOT / 'docs/experiments.json').read_text())
        row, = [r for r in rows if r['id'] == HERE.name]
        self.assertEqual(row['n'], results['astra']['nonempty'])
        self.assertEqual(row['n'], 98)
        for k in ('chrF', 'BLEU', 'flagged'):
            self.assertEqual(row[k], results['astra'][k])
        self.assertEqual(row['chrFpp'], results['astra']['chrF++'])
        hashes = dict(line.split()[::-1] for line in (HERE / 'artifacts.sha256').read_text().splitlines())
        self.assertEqual(hashes['PLAN.md'], sha256((HERE / 'PLAN.md').read_bytes()).hexdigest())
        self.assertEqual(sum(k.startswith('outputs/dev-') for k in hashes), 98)
        self.assertEqual(sum(k.startswith('outputs/check-') for k in hashes), 48)
        common = results['both_nonempty']
        self.assertEqual(common['n'], results['glm']['nonempty'])
        for panel in [results, common]:
            for key, stats in panel.items():
                if key.startswith('astra_vs_'):
                    delta = panel['astra']['chrF'] - panel[key[9:]]['chrF']
                    self.assertAlmostEqual(stats['delta_chrF'], delta)
                    self.assertEqual(len(stats['without_chapter']), 7)
                    self.assertEqual((stats['seed'], stats['draws']), (42, 10000))
                    self.assertLess(stats['interval95'][0], stats['interval95'][1])

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)
        self.row = dict(id=1, de='SYNTHETIC', en='HIDDEN')
        self.file = self.out / 'dev-1.json'

    def fake(self, kind, text):
        events = [{'type': 'thread.started'}, {'type': 'turn.started'},
                  {'type': 'item.completed', 'item': {'type': kind, 'text': text}},
                  {'type': 'turn.completed', 'usage': {'output_tokens': 2}}]
        return subprocess.CompletedProcess([], 0, '\n'.join(map(json.dumps, events)).encode(), b'')

    def test_skip_and_prompt(self):
        with patch('subprocess.run', return_value=self.fake('agent_message', 'Synthetic')) as call:
            for _ in range(2):
                self.assertEqual(execute(self.row, self.out, time.time()+60), 'ok')
            call.assert_called_once()
            self.assertNotIn(b'HIDDEN', call.call_args.kwargs['input'])
            self.assertTrue(call.call_args.kwargs['input'].endswith(b'German: SYNTHETIC'))
        record = json.loads(self.file.read_text())
        record['cmd'][3] = 'other'
        with self.assertRaises(ValueError):
            validate(record, self.row)
        with self.assertRaises(ValueError):
            development(self.file)

    def test_tool_stops(self):
        with patch('subprocess.run', return_value=self.fake('command_execution', 'invalid')):
            with self.assertRaises(ValueError):
                execute(self.row, self.out, time.time()+60)
        self.assertEqual(json.loads(self.file.read_text())['prediction'], '')

    def test_empty(self):
        with patch('subprocess.run', return_value=self.fake('agent_message', '')):
            self.assertEqual(execute(self.row, self.out, time.time()+60), 'empty')

    def test_timeout(self):
        with patch('subprocess.run', side_effect=subprocess.TimeoutExpired('codex', 180)):
            self.assertEqual(execute(self.row, self.out, time.time()+60), 'timeout')


if __name__ == '__main__':
    unittest.main()

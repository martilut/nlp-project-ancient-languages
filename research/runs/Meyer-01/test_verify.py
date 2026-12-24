"""Small fixtures for the Meyer-01 evidence checks. No trained weights needed."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import verify


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def manifest(folder):
    files = {p.relative_to(folder).as_posix(): sha(p) for p in folder.rglob('*')
             if p.is_file() and p.name != 'SHA256SUMS'}
    (folder/'SHA256SUMS').write_text(''.join(f'{v} {k}\n' for k, v in files.items()))
    return files


class TrialEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.published = json.loads(verify.PUBLISHED.read_text())['models']
        for trial, model in self.published.items():
            folder = self.root/trial
            (folder/'fit').mkdir(parents=True)
            for name in verify.WEIGHTS[trial]:
                (folder/name).write_bytes(b'fixture')
            (folder/'config.json').write_text(json.dumps(model['config']))
            (folder/'loss.csv').write_text('epoch,step,loss\n' +
                                           ''.join(f'0,{i},1.0\n' for i in range(484)))
            score = dict(n=4, chrF=0, chrFpp=0, BLEU=0)
            for stage in ('base', 'tuned'):
                (folder/(stage+'.csv')).write_text('id,prediction\n1,\n2,\n3,\n4,\n')
            (folder/'metrics.json').write_text(json.dumps(
                dict(base=score, tuned=score, seconds=1, peak_cuda_bytes=0)))
            manifest(folder)
        self.folder = self.root/'F1'

    def check(self, trial='F1', replay=True):
        return verify.check_trial(self.root/trial, trial, self.published[trial], replay=replay)

    def test_published_vs_fresh(self):
        for trial in ('F1', 'F3'):
            cfg, files = self.check(trial)
            self.assertEqual(cfg, self.published[trial]['config'])
            with self.assertRaisesRegex(ValueError, 'published run'):
                self.check(trial, replay=False)
            self.published[trial]['files'] = files
            self.check(trial, replay=False)

    def test_each_required_entry(self):
        for trial in ('F1', 'F3'):
            path = self.root/trial/'SHA256SUMS'
            original = path.read_text().splitlines()
            for omitted in original:
                with self.subTest(trial=trial, omitted=omitted), self.assertRaisesRegex(
                        ValueError, 'incomplete inventory'):
                    path.write_text('\n'.join(line for line in original if line != omitted))
                    self.check(trial)
            path.write_text('')
            with self.assertRaisesRegex(ValueError, 'incomplete inventory'):
                self.check(trial)

    def test_duplicate_path_escape_and_corruption(self):
        path = self.folder/'SHA256SUMS'
        original = path.read_text()
        for extra in (original.splitlines()[0], '0 ../F3/loss.csv'):
            path.write_text(original + extra + '\n')
            with self.assertRaisesRegex(ValueError, 'inventory path'):
                self.check()
        path.write_text(original)
        weights = self.folder/'fit/adapter_model.safetensors'
        weights.write_bytes(b'changed')
        with self.assertRaisesRegex(ValueError, 'checksum mismatch'):
            self.check()
        weights.write_bytes(b'')
        manifest(self.folder)
        with self.assertRaisesRegex(ValueError, 'empty file'):
            self.check()
        weights.unlink()
        with self.assertRaisesRegex(ValueError, 'missing'):
            self.check()

    def test_wrong_recipe_with_new_hashes(self):
        path = self.folder/'config.json'
        original = path.read_text()
        for key, value in [('train', 'wrong'), ('dev', 'wrong'), ('subset.sha256', 'wrong'),
                           ('args.run', 'F3'), ('args.model', 'other'), ('args.epochs', 2),
                           ('args.seed', 43), ('args.pct', 75)]:
            cfg = json.loads(original)
            if '.' in key:
                parent, field = key.split('.')
                cfg[parent][field] = value
            else:
                cfg[key] = value
            path.write_text(json.dumps(cfg))
            manifest(self.folder)
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, 'configuration'):
                self.check()

    def test_full_single_epoch(self):
        path = self.folder/'loss.csv'
        lines = path.read_text().splitlines()
        for bad in (lines[:-1], lines + [lines[-1]], lines[:-1] + [lines[-2]],
                    lines[:-1] + ['8,483,1'], lines[:-1] + ['0,483,nan'],
                    lines[:-1] + ['0,483,inf']):
            path.write_text('\n'.join(bad))
            manifest(self.folder)
            with self.assertRaises(ValueError):
                self.check()

    def test_end_to_end_and_stale_score(self):
        dev = self.root/'dev.jsonl'
        dev.write_text(''.join(json.dumps(dict(id=i, de='abc', en='sample text',
                                               chapter=str(i % 2)))+'\n' for i in range(1, 5)))
        for trial, model in self.published.items():
            model['config']['dev'] = sha(dev)
            (self.root/trial/'config.json').write_text(json.dumps(model['config']))
            model['files'] = manifest(self.root/trial)
        spec = self.root/'results.json'
        spec.write_text(json.dumps({'models': self.published}))
        with (patch.object(verify, 'PUBLISHED', spec), patch.object(verify, 'DEV', dev),
              patch.object(verify, 'DIGEST', sha(dev))):
            report = verify.verify(self.root)
            self.assertEqual(len(report['contrasts']), 3)
            for contrast in report['contrasts'].values():
                self.assertEqual(contrast['0']['delta_chrF'], 0)
                self.assertEqual(set(contrast), {'0', '8', '10'})
            path = self.folder/'metrics.json'
            log = json.loads(path.read_text())
            log['base']['chrF'] = 95
            path.write_text(json.dumps(log))
            manifest(self.folder)
            with self.assertRaisesRegex(ValueError, 'chrF mismatch'):
                verify.verify(self.root, replay=True)

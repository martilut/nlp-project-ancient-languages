import hashlib
import json
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
from evidence import validate, WEIGHTS


class Evidence(unittest.TestCase):
    def test_incomplete_or_wrong_trial(self):
        for trial,weight in WEIGHTS.items():
            with tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                (folder/'fit').mkdir()
                cfg = json.loads(Path(__file__).with_name('results.json').read_text())['models'][trial]['config']
                for name in (weight,'fit/config.json','fit/adapter_config.json','metrics.json','base.csv','tuned.csv'):
                    (folder/name).write_text('fixture')
                manifest = folder/'SHA256SUMS'
                def write(epoch=0):
                    (folder/'config.json').write_text(json.dumps(cfg))
                    (folder/'loss.csv').write_text('epoch,step,loss\n'+''.join(
                        f'{epoch},{i},1\n' for i in range(484)))
                    manifest.write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+
                        str(p.relative_to(folder))+'\n' for p in folder.rglob('*') if p.is_file() and p!=manifest))
                write()
                # Give the synthetic archive its own published inventory.
                _, files = validate(folder, trial)
                with tempfile.TemporaryDirectory() as testdir:
                    pinned = Path(testdir)/'results.json'
                    record = dict(config=cfg, files=files)
                    pinned.write_text(json.dumps({'models': {trial: record}}))
                    with patch('evidence.RESULTS', pinned):
                        validate(folder, trial, published=True)
                        # A fresh run can be internally valid but use new weights.
                        (folder/weight).write_text('different fixture')
                        write()
                        validate(folder, trial)
                        with self.assertRaisesRegex(ValueError, 'published artifacts'):
                            validate(folder, trial, published=True)
                        (folder/weight).write_text('fixture')
                        write()
                manifest.write_text('')
                with self.assertRaises(ValueError):
                    validate(folder,trial)
                write(8)
                with self.assertRaises(ValueError):
                    validate(folder,trial)
                for obj,key in [(cfg,'train'),(cfg['subset'],'sha256'),(cfg['args'],'epochs'),(cfg['args'],'run')]:
                    old = obj[key]
                    obj[key] = 'incorrect'
                    write()
                    with self.assertRaises(ValueError):
                        validate(folder,trial)
                    obj[key] = old
                (folder/weight).unlink()
                write()
                with self.assertRaises(ValueError):
                    validate(folder,trial)


if __name__ == '__main__':
    unittest.main()

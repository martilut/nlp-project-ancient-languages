import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from . import score
from .prepare import sentences
from .train import encode, vocab, SEEDS


class TestPOS(unittest.TestCase):
    def test_leaves(self):
        tree = '( (IP (CODE note) (META x) (N^X abc) (V-2 def) (NP *T*) (D 0) (. .)) (ID a))'
        self.assertEqual(list(sentences(tree)), [[('abc', 'N'), ('def', 'V'), ('.', '.')]])
        with self.assertRaises(ValueError):
            list(sentences(tree[:-1]))

    def test_unknown(self):
        train = [(None, ['a', 'b', 'C'], ['N', 'V', 'V'])]
        known, fallback = score.profiles(train)
        self.assertEqual((known['c'], fallback), ('V', 'V'))
        for labels in (['X'], None):
            x = encode([(None, ['d'], labels)], vocab(train))[0]
            self.assertEqual(x[0, :2].tolist(), [1, -1])

    def test_freeze_and_scoring(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            keys = [[doc, 0] for doc in 'abc']
            gold = b''.join((json.dumps([k, ['N', 'X']])+'\n').encode() for k in keys)
            rows = dict(train=[(None, ['a', 'b'], ['N', 'V'])],
                        dev=[(None, ['a'], ['N'])],
                        blind=[(k, ['a', 'c'], None) for k in keys])
            (root/'tags.json').write_text('["N","V"]')
            models = {}
            for kind in ('char', 'qwen'):
                for seed in SEEDS:
                    name = f'{kind}-{seed}'
                    models[name] = dict(epoch=1, correct=[1, 1], seconds=1,
                                        sha256=hashlib.sha256(b'x').hexdigest())
                    (root/(name+'.pt')).write_bytes(b'x')
                    (root/(name+'.dev.json')).write_text('[[0]]')
                    p = 0 if kind == 'qwen' else 1
                    (root/(name+'.blind.json')).write_text(json.dumps([[p, 0]]*3))
            (root/'freeze.json').write_text(json.dumps(dict(primary='qwen', models=models,
                                                            seconds_to_freeze=1)))
            with patch.multiple(score, DATA=root, GOLD=hashlib.sha256(gold).hexdigest(),
                                read=rows.__getitem__):
                # No gold file exists. A premature read would raise FileNotFoundError.
                (root/(name+'.pt')).write_bytes(b'y')
                with self.assertRaises(AssertionError):
                    score.evaluate(root)
                (root/(name+'.pt')).write_bytes(b'x')
                (root/'gold.jsonl').write_bytes(gold)
                result = score.evaluate(root)
                self.assertEqual(result['unseen_labels'], 3)
                self.assertEqual(result['summaries']['qwen']['mean'], 50)
                self.assertEqual(result['sensitivity']['interval'], [50, 50])

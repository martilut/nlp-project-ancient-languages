import unittest
from unittest.mock import patch
from pathlib import Path
import tempfile

from .adapt import tokenize, groups
from .chlg import trees
from .prepare import sentences
from .verify import load_gold


class Tokenizer:
    cls_token_id, sep_token_id = 1, 2
    def encode(self, word, add_special_tokens):
        return [ord(c) for c in word]


class AdaptTests(unittest.TestCase):
    def test_alignment(self):
        rows = [(0,['a'*509,'bb','c'],None)]
        chunks = tokenize(rows, Tokenizer(), True)
        self.assertEqual(chunks[0][3], [509])
        self.assertEqual(chunks[1],(0,1,[1,98,98,99,2],[2,3]))
        self.assertEqual(len(list(groups(chunks,512))),2)
        self.assertEqual(tokenize(rows,Tokenizer(),False)[1],(0,1,[98,98,32,99],[1,3]))

    def test_features(self):
        tree = '( (IP (PRO^N^SG x) (VB y)) (ID 2))'
        self.assertEqual(list(sentences(tree,True)),[[('x','N^SG'),('y','_')]])
        self.assertEqual(list(sentences(tree)),[[('x','PRO'),('y','VB')]])

    def test_chlg(self):
        row = '( (IP (NA (META (CASE nom)) (ORTHO a)) (NP (ORTHO *T*)))\n (ID doc))'
        self.assertEqual(list(trees(row)),[[('a','NA')]])

    def test_gold_key(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'gold'
            p.write_text('[1,["N"]]\n')
            with patch('research.refpos.verify.digest',return_value='ok'):
                with self.assertRaises(AssertionError):
                    load_gold(p,'ok',[(2,['a'],None)])

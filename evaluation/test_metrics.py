import csv
from pathlib import Path
import tempfile
import unittest
from sacrebleu.metrics import CHRF
from .statistical_tests import compare
from .translation_metrics import read
from .overlap_analysis import matches
from .failure_detection import flags
from .fragmentation import measure


class Checks(unittest.TestCase):
    def test_paired(self):
        refs=['eins two','some thing','words','test abc']
        x=['one two','some thing','word','example']
        score=CHRF().corpus_score(x,[refs]).score
        res=compare(x,refs,refs,['a','a','b','c'],draws=25)
        self.assertAlmostEqual(res['delta_chrF'],100-score)
        self.assertEqual(len(res['without_chapter']),3)
        self.assertEqual(compare(x,x,refs,['a','a','b','c'],draws=10)['interval95'],[0,0])

    def test_ids(self):
        refs={1:{'chapter':'a'},2:{'chapter':'b'}}
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'scores.csv'
            for data in ['1,text\n','1,test\n1,text\n','1,test\n3,text\n']:
                p.write_text('id,prediction\n'+data)
                with self.assertRaises(ValueError):
                    read(p,refs)
            p.write_text('id,prediction\n2,\n1,text\n')
            self.assertEqual(read(p,refs)[2]['prediction'],'')

    def test_overlap(self):
        self.assertEqual([len(matches(k,s)) for k in [8,10] for s in ['dev','test']],[9,18,1,2])

    def test_flags(self):
        self.assertEqual(flags('abc',''),['empty'])
        self.assertIn('repetition',flags('a','one two three four '*6))
        self.assertIn('possible_german',flags('a','und mit dem er die der'))
        self.assertEqual(measure('a b',lambda w:[1] if w==' a' else [1,2])['split_pct'],50)

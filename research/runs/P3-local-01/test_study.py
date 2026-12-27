import json
from pathlib import Path
import tempfile
import unittest
from study import (edit, occurrences, words, nearest, contexts, copy_length,
                   stress)
from review import partition


class Tests(unittest.TestCase):
    def test_historical(self):
        self.assertEqual(occurrences(words('ſterck, starck Ochs Winden')),[(0,'sterck'),(1,'sterck'),(2,'ochs'),(3,'winden')])

    def test_no_spanning(self):
        self.assertEqual(copy_length(['a','b'],{'a':[(1,0)],'b':[(2,1)]}),1)
        self.assertEqual(copy_length(['a','a'],{'a':[(1,0),(1,1)]}),2)

    def test_single_edit(self):
        self.assertEqual(edit('Right, bright right',{'right':'left'}),'Left, bright right')
        self.assertIsNone(edit('bright',{'right':'left'}))

    def test_matching(self):
        with tempfile.TemporaryDirectory() as d:
            groups=stress([dict(id=1,en='Right hand and left foot.'),
                           dict(id=2,en='Then take the left hand.')],Path(d))
            self.assertEqual(groups['direction']['n'],1)
            self.assertEqual(groups['edge']['n'],0)

    def test_rank(self):
        self.assertEqual(nearest(['a','b','c'],[set(),{('a','b','c')}]),(1,1))

    def test_evidence(self):
        self.assertEqual(contexts({'de':'mit Sterck'}),dict(force=1,blade=0))
        self.assertEqual(contexts({'de':'Sterck seiner Klingen'}),dict(force=0,blade=1))

    def test_sense(self):
        rows=[dict(family='x',sense=s,id=i,group=g,adjudicated=True)
              for i,s,g in [(1,'a',1),(2,'b',1),(3,'b',2)]]
        self.assertEqual(partition(rows,'x','a'),dict(train=[3],held=[1,2]))
        rows[0]['adjudicated']=False
        with self.assertRaises(ValueError):
            partition(rows,'x','a')

    def test_reject_unreviewed_or_inconsistent_annotations(self):
        rows = [dict(id=i, family='x', group=i, sense=s, adjudicated=True)
                for i, s in [(1, 'a'), (2, 'b')]]
        for flag in ['false', 1, None]:
            with self.assertRaises(ValueError):
                partition([dict(rows[0], adjudicated=flag), rows[1]], 'x', 'a')
        with self.assertRaises(ValueError):
            partition(rows + [dict(rows[0], group=3)], 'x', 'a')

    def test_summary(self):
        s=json.loads(Path(__file__).with_name('summary.json').read_text())
        p=s['predictions']
        self.assertEqual(p['high']['n']+p['low']['n'],98)
        for k,r in s['alignment'].items():
            self.assertEqual(r['n'],s['inventory']['corpora']['train']['by_term'][k])
        for name in ('F1','F3'):
            self.assertEqual(len(p[name+'_tuned_leave_one_chapter_out']),7)
        self.assertEqual(sum(r['n'] for r in s['stress'].values()),344)


if __name__=='__main__':
    unittest.main()

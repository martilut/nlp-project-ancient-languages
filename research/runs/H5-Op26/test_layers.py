import unittest,sys,json
from pathlib import Path
src=Path(__file__).parent
sys.path.insert(0,str(src))
from layers import changed,union
class Audit(unittest.TestCase):
 def test_boundaries(self):
  self.assertEqual(changed(['ab'],['a','b']),'split')
  self.assertEqual(changed(['a','b'],['ab']),'join')
  self.assertEqual(changed(['ab','c'],['a','bc']),'recut')
  self.assertEqual(changed(['ab'],['a','c']),'content')
  self.assertEqual(changed(['ab'],[]),'missing')
  self.assertEqual(changed(['ab'],['ab']),'unchanged')
 def test_union(self):
  self.assertEqual(union(['ab','c'],['a','bc']),['a','b','c'])
  self.assertEqual(union(['ab'],['a','c']),['ab'])
 def test_aggregate(self):
  report=json.loads((src/'results.json').read_text())
  b=report['boundaries']
  self.assertEqual(sum(b[k] for k in ('unchanged','recut','join','split','missing','content')),b['tokens'])
  for entry in report['conditions'].values():
   self.assertEqual(len(entry['per_chapter']),7)
   n,size,w,total,split,punct=map(sum,zip(*entry['per_chapter'].values()))
   self.assertEqual((n,w,punct),(entry['tokens'],entry['words'],entry['isolated_punctuation_tokens']))
   self.assertEqual(entry['values'],[1000*n/size,total/w,100*split/w])
if __name__=='__main__':unittest.main()

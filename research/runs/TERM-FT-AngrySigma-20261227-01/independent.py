"""Enumerate the chapter bootstrap PMF and recover every supported primary difference."""
from evaluate import *
from pathlib import Path
from itertools import product
import sys
def verify(data,out):
 dv=dev(data)
 report=json.loads((out/'aggregate.json').read_text())
 labels=sorted(set(r['chapter'] for r in dv))
 arms={arm:list(map(json.loads,open(out/'trio'/(arm+'.jsonl')))) for arm in ('full','excluded','matched')}
 import re
 def signal(s):
  return bool(re.search(r'(?<![^\W\d_])(?:high|overhead)(?![^\W\d_])',unicodedata.normalize("NFC",s).casefold()))
 def selected(r):
  return bool(re.search(r'(?<![^\W\d_])oberha[uw]',unicodedata.normalize('NFC',r['de']).casefold())) and signal(r['en'])
 assert [selected(r) for r in dv]==[('oberhau' in hits(r['de']) and cue(r['en'],'oberhau')>0) for r in dv]
 reuse=overlap(dv,train(data))
 for name,skip in [('all',set()),('clean',reuse)]:
  panel=report['scores'] if not skip else report['scores']['without_overlap']
  idx=[i for i,r in enumerate(dv) if r['id'] not in skip and selected(r)]
  den=np.array([sum(dv[i]['chapter']==k for i in idx) for k in labels])
  vals={}
  for k,rows in arms.items():
   nums=np.array([sum(dv[i]['chapter']==g and signal(rows[i]['prediction']) for i in idx) for g in labels])
   assert int(nums.sum())==panel['systems'][k]['target']['hits']
   vals[k]=nums
  z=vals['excluded']-vals['matched']
  w=np.random.default_rng(42).multinomial(7,[1/7]*7,10000)
  valid=(w@den)>0
  finite=(w@z)[valid]/(w@den)[valid]
  observed=panel['contrasts']['excluded minus matched']
  assert int(valid.sum())==observed['cue']['n']
  if len(finite):np.testing.assert_allclose(np.percentile(finite,[2.5,97.5]),observed['cue']['bounds'])
  groups=list(product(range(7),repeat=7))
  ix=np.asarray(groups)
  q=den[ix].sum(axis=1)
  good=q>0
  vals=z[ix].sum(axis=1)[good]/q[good]
  print(name,len(idx),len(vals),int(sum(~good)),np.percentile(vals,[2.5,97.5]).tolist() if len(vals) else None)
if __name__=='__main__':verify(*map(Path,sys.argv[1:]))

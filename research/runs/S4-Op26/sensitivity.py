"""Private post hoc calculation. Input file paths refer to original successful recipes."""
from pathlib import Path
from inputs import dev
from evaluation.translation_metrics import read,score
import sys
import numpy as np
def check(data,archive,partial,nbase,nlow,nhigh,opus):
 dv=dev(data)
 ref={r['id']:r for r in dv}
 xs=[10,25,50,75,100]
 arms={}
 for m in ['orig','nllb','opus']:
  for x in [0,*xs]:
   if m=='orig':d=archive if x in (0,100) else partial/f'S4-Q42-{x}'
   else:
    job=opus if m=='opus' else nbase if x in (0,100) else nlow if x<=25 else nhigh
    d=job/'result'/f'{m}-{x or 100}-42-standard'
   arms[m,x]=read(d/('tuned.csv' if x else 'base.csv'),ref)
 w=np.convolve(np.diff(xs),[.5,.5])/90
 for label,keys in [('all',[]),('no control cap',[k for k in arms if k[1]==0]),('no cap',list(arms))]:
  rows=[r for r in dv if all(arms[k][r['id']]['hit_limit'].lower() not in ('true','1') for k in keys)]
  print(label,len(rows))
  for m in ['orig','nllb','opus']:
   points=[score(rows,arms[m,x])['chrF'] for x in [0,*xs]]
   area=float(np.dot(w,points[1:]))
   print(m,'absolute',area,'gain',area-points[0])
if __name__=='__main__':check(*map(Path,sys.argv[1:]))

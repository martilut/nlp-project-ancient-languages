"""Post hoc cue-rate sensitivity outside the source family."""
from evaluate import *
from pathlib import Path
import sys
def measures(inp,out):
 arm={}
 for k in ('excluded','matched'):
  arm[k]=list(map(json.loads,open(out/'trio'/(k+'.jsonl'))))
 tr=train(inp)
 rows=dev(inp)
 common=overlap(rows,tr)
 key='oberhau'
 result={}
 for name,skip in [('all',set()),('clean',common)]:
  chapters=[r['chapter'] for r in rows]
  base=[r['id'] not in skip and key not in hits(r['de']) for r in rows]
  assert all([x['id'] for x in v]==[r['id'] for r in rows] for v in arm.values())
  y,p=[ratios([bool(cue(x['prediction'],key)) for x in arm[k]],base,chapters) for k in ['excluded','matched']]
  result[name]=dict(excluded=y[0],matched=p[0],delta=y[0]['ratio']-p[0]['ratio'],paired=uncertain(y[1]-p[1]))
 return result
if __name__=='__main__':print(json.dumps(measures(*map(Path,sys.argv[1:])),indent=2,sort_keys=True))

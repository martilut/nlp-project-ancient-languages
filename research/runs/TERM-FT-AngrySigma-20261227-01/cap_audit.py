"""Cross-tabulate cue and generation limit on the twelve eligible examples."""
from evaluate import *
from pathlib import Path
import sys
def summary(inp,out):
 dv=dev(inp)
 eligible=[i for i,r in enumerate(dv) if 'oberhau' in hits(r['de']) and cue(r['en'],'oberhau')]
 assert len(eligible)==12
 table={}
 for arm in ['full','excluded','matched']:
  raw=list(map(json.loads,open(out/'trio'/(arm+'.jsonl'))))
  assert [x['id'] for x in raw]==[r['id'] for r in dv]
  table[arm]=dict(Counter(str(int(bool(cue(raw[i]['prediction'],'oberhau'))))+str(int(raw[i]['cap'])) for i in eligible))
 return table
if __name__=='__main__':print(json.dumps(summary(*map(Path,sys.argv[1:])),indent=2,sort_keys=True))

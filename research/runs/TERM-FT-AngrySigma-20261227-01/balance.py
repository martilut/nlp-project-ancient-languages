"""Audit matching imbalance independently. Print aggregates only."""
from design import *
from pathlib import Path
import math,statistics,sys

def diagnostics(inp):
 tr=train(inp)
 rows={r['id']:r for r in tr}
 p=match(tr,'oberhau')
 target={r['id'] for r in tr if 'oberhau' in hits(r['de'])}
 assert set(x for x,y in p['pairs'])==target
 assert len(set(y for x,y in p['pairs'])-target)==42
 def features(r):
  return [len(r['de'].split()),len(r['en'].split()),cue(r['en'],'oberhau'),len(hits(r['de'])-{'oberhau'})]
 out={}
 for i,k in enumerate(['source_words','target_words','cue_occurrences','other_family_count']):
  a,b=zip(*[(features(rows[x])[i],features(rows[y])[i]) for x,y in p['pairs']])
  scale=math.sqrt((statistics.variance(a)+statistics.variance(b))/2)
  out[k]=dict(dropped_family=sum(a),dropped_control=sum(b),exact=sum(x==y for x,y in zip(a,b)),absolute_gap=sum(abs(x-y) for x,y in zip(a,b)),standardized_gap=(statistics.mean(a)-statistics.mean(b))/scale if scale else None)
 assert all(rows[x]['chapter']==rows[y]['chapter'] for x,y in p['pairs'])
 for i in ('excluded','matched'):
  assert len(set(p['ids']['full'])-set(p['ids'][i]))==42
 assert len(set(p['ids']['excluded'])&set(p['ids']['matched']))==400
 out['matched_cue_presence']=sum(bool(cue(rows[x]['en'],'oberhau'))==bool(cue(rows[y]['en'],'oberhau')) for x,y in p['pairs'])
 return out
if __name__=='__main__':print(json.dumps(diagnostics(Path(sys.argv[1])),indent=2))

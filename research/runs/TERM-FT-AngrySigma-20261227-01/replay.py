"""Rebuild aggregates from private arm outputs in a fresh directory."""
from evaluate import *
import math,sys,random,csv,shutil
from pathlib import Path
from freeze import freeze
def replay(inp,out,repo,d):
 sys.path.insert(0,str(repo))
 lock=json.loads((Path(__file__).parent/'frozen.json').read_text())
 tr=train(inp)
 plan=out/'design.json'
 if not plan.exists():
  save(plan,{k:match(tr,k) for k in ('oberhau','unterhau','binden','winden')})
 dv=dev(inp)
 assert freeze(inp,d,plan,dict(files=lock['files'],ids=[r['id'] for r in dv],sha=lock['dev'],max_source=846))==lock
 p=json.loads(plan.read_text())['oberhau']
 details={}
 arms={}
 folder=out/'trio'
 for key in ('full','excluded','matched'):
  order=json.loads((folder/(key+'-order.json')).read_text())
  assert digest(order)==lock['order'][key]
  losses=list(csv.DictReader((folder/(key+'-loss.csv')).open()))
  assert len(losses)==len(order)
  assert all(float(r['loss'])>=0 and math.isfinite(float(r['norm'])) and float(r['seconds'])>=0 for r in losses)
  v=list(map(json.loads,(folder/(key+'.jsonl')).open()))
  assert [r['id'] for r in dv]==[t['id'] for t in v]
  assert all(isinstance(t['prediction'],str) and t['generated']>=1 and t['seconds']>=0 for t in v)
  arms[key]=v
  details[key]=dict(updates=len(order),loss_mean=statistics.mean(float(z['loss']) for z in losses),generated=sum(t['generated'] for t in v),fit_seconds=sum(float(z['seconds']) for z in losses),predict_seconds=sum(t['seconds'] for t in v))
 main(inp,out,repo)
 scores=json.loads((out/'scores.json').read_text())
 repeated=overlap(dv,tr)
 for panel,skip in [(scores,set()),(scores['without_overlap'],repeated)]:
  from evaluation.statistical_tests import ChapterSamples
  keep=[i for i,r in enumerate(dv) if r['id'] not in skip]
  panel['rows']=len(keep)
  ch=[dv[i]['chapter'] for i in keep]
  groups=sorted(set(ch))
  assert len(groups)==7
  ref=[dv[i]['en'] for i in keep]
  pos=[i for i in keep if 'oberhau' in hits(dv[i]['de']) and cue(dv[i]['en'],'oberhau')]
  target={}
  for k,arm in arms.items():
   guesses=[arm[i]['prediction'] for i in keep]
   assert abs(CHRF().corpus_score(guesses,[ref]).score-panel['systems'][k]['chrF'])<1e-8
   target[k]=set(i for i in pos if cue(arm[i]['prediction'],'oberhau'))
   assert len(target[k])==panel['systems'][k]['target']['hits']
  for name,z in panel['contrasts'].items():
   left,right=name.split(' minus ')
   row=[int(i in target[left])-int(i in target[right]) for i in pos]
   assert not row or abs(sum(row)/len(row)-z['delta'])<1e-10
   z['cue_leave_one']=[statistics.mean(v) if (v:=[x for i,x in zip(pos,row) if dv[i]['chapter']!=g]) else None for g in groups]
   z['chrF']['leave_one']=list(z['chrF'].pop('without_chapter').values())
   a=z['cue']
   assert a['n']+a['missing']==10000
  for s in panel['systems'].values():
   s['chapter_counts']=list(s.pop('hits_by_chapter').values())
 audit=json.loads((out/'audit.json').read_text())['oberhau']
 balance={}
 for k,m in p['metrics'].items():
  balance[k]={q:v for q,v in m.items() if q not in ('chapters','other_counts')}
  balance[k].update(audit['exposure'][k])
  balance[k]['chapter_count']=len(m['chapters'])
  balance[k]['cofamily_passages']=sum(bool((hits(r['de'])-{'oberhau'})) for r in tr if r['id'] in p['ids'][k])
 gaps=Counter(p['metrics']['excluded']['other_counts'])
 gaps.subtract(p['metrics']['matched']['other_counts'])
 detail=dict(balance=balance,other_gap=dict(gaps),pairs=len(p['pairs']),training=details,dev={k:v for k,v in audit.items() if k!='exposure'})
 save(out/'aggregate.json',dict(scores=scores,diagnostics=detail))
if __name__=='__main__':replay(*map(Path,sys.argv[1:]))

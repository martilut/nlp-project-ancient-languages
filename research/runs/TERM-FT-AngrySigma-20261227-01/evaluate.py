"""Development only. Join IDs strictly and include every capped or empty row."""
from design import *
from sacrebleu.metrics import CHRF,BLEU
from itertools import chain
import numpy as np
from collections import Counter
import statistics
def blocks(s):
 t=words(s)
 return set(zip(*(t[i:] for i in range(8))))
def overlap(rows,tr):
 seen=set().union(*(blocks(x['de']) for x in tr))
 return {r['id'] for r in rows if blocks(r['de']) & seen}
def uncertain(v):
 ok=v[np.isfinite(v)]
 return dict(n=len(ok),missing=len(v)-len(ok),bounds=np.percentile(ok,[2.5,97.5]).tolist() if len(ok) else None)
def ratios(p,g,ch):
 cnt=np.array([sum(int(z and ok) for z,ok,t in zip(p,g,ch) if t==k) for k in sorted(set(ch))])
 den=np.array([sum(int(ok) for ok,t in zip(g,ch) if t==k) for k in sorted(set(ch))])
 nc=len(den)
 w=np.random.default_rng(42).multinomial(nc,[1/nc]*nc,size=10000)
 ratio=np.divide(w@cnt,w@den,out=np.full(len(w),np.nan),where=(w@den)>0)
 return dict(n=int(den.sum()),hits=int(cnt.sum()),chapters=int(sum(den>0)),ratio=float(cnt.sum()/den.sum()) if den.sum() else None),ratio
def metrics(dv,arms,k):
 from evaluation.statistical_tests import ChapterSamples
 from evaluation.failure_detection import flags
 chapters=[r['chapter'] for r in dv]
 sample=ChapterSamples(chapters)
 en=[r['en'] for r in dv]
 weak=[k in hits(r['de']) for r in dv]
 gold=[cue(r['en'],k)>0 for r in dv]
 eligible=[a and b for a,b in zip(weak,gold)]
 stats={}
 table={}
 for name,v in arms.items():
  assert len(dv)==len(v)
  assert all(t['id']==r['id'] for r,t in zip(dv,v))
  pred=[t['prediction'] for t in v]
  signals=[bool(cue(x,k)) for x in pred]
  hit,bs=ratios(signals,eligible,chapters)
  diag=Counter(tag for r,p in zip(dv,pred) for tag in flags(r['de'],p))
  draws=sample.scores(pred,[en])
  table[name]=dict(chrF=draws[0],chrFpp=CHRF(word_order=2).corpus_score(pred,[en]).score,bleu=BLEU().corpus_score(pred,[en]).score,cap=sum(bool(x['cap']) for x in v),empty=sum(not p.strip() for p in pred),flags=dict(diag),target=hit,source_only=ratios(signals,weak,chapters)[0],context_only=ratios(signals,[not q for q in weak],chapters)[0],off_reference=ratios(signals,[not q for q in gold],chapters)[0],hits_by_chapter={c:[sum(t==c and q and z for t,q,z in zip(chapters,eligible,signals)),sum(t==c and q for t,q in zip(chapters,eligible))] for c in sorted(set(chapters))})
  assert abs(draws[0]-CHRF().corpus_score(pred,[en]).score)<1e-8
  stats[name]=draws,bs,signals
 paired={}
 for a,b in [('excluded','matched'),('excluded','full'),('matched','full')]:
  if not {a,b}<=stats.keys():continue
  x,y,z=stats[a]
  p,q,s=stats[b]
  turn=Counter(f'{int(m)}{int(n)}' for m,n,t in zip(z,s,eligible) if t)
  diff=(table[a]['target']['hits']-table[b]['target']['hits'])/sum(eligible) if sum(eligible) else None
  paired[a+' minus '+b]=dict(delta=diff,cue=uncertain(y-q),paired_cells=dict(turn),chrF=sample.summarize(x-p))
 return dict(systems=table,contrasts=paired)
def main(inp,out,repo):
 sys.path.insert(0,str(repo))
 tr=train(inp);dv=dev(inp)
 plan=json.loads((out/'design.json').read_text())
 assert len(dv)==98
 audit={}
 for k,p in plan.items():
  by={r['id']:r for r in tr}
  assert p==json.loads(json.dumps(match(tr,k)))
  snapshot={}
  for key,seq in p['ids'].items():
   pool=[by[i] for i in seq]
   src=[w for r in pool for w in words(r['de']) if family(w)==k]
   snapshot[key]=dict(surface=len(src),cue_support=Counter(len(set(words(r['en']))&set(CUES[k].split())) for r in pool),overlap_dev=len(overlap(dv,pool)))
  rows=[r for r in dv if k in hits(r['de'])]
  v={w for r in rows for w in words(r['de']) if family(w)==k}
  audit[k]=dict(exposure=snapshot,dev_support=len(rows),eligible=sum(cue(r['en'],k)>0 for r in rows),chapters=len(set(r['chapter'] for r in rows)),forms_in_train=len(v&set(p['variants'])),unseen_forms=len(v-set(p['variants'])))
 save(out/'audit.json',audit)
 folder=out/'trio'
 paths={k:folder/(k+'.jsonl') for k in ['full','excluded','matched']}
 presence={k:len(p.read_text().splitlines()) if p.is_file() else 0 for k,p in paths.items()}
 print(presence,flush=True)
 if any(n!=98 for n in presence.values()):return
 order_all=plan['oberhau']['ids']
 import random,csv
 for key in paths:
  ordered_ids=order_all[key].copy()
  random.Random(42).shuffle(ordered_ids)
  losses=list(csv.DictReader((folder/(key+'-loss.csv')).open()))
  assert len(losses)==len(ordered_ids)
  assert all(int(x['step'])==j and int(x['id'])==row and np.isfinite(float(x['loss'])) for j,(row,x) in enumerate(zip(ordered_ids,losses)))
 predictions={k:list(map(json.loads,p.open())) for k,p in paths.items()}
 assert all(len(z)==98 for z in predictions.values())
 report=metrics(dv,predictions,'oberhau')
 for name,p in predictions.items():
  assert all(0<=r['generated']<=896 and r['cap']==(r['generated']>=896) and r['empty']==(not r['prediction'].strip()) for r in p)
 reuse=overlap(dv,tr)
 keep=[i for i,x in enumerate(dv) if x['id'] not in reuse]
 report['without_overlap']=metrics([dv[i] for i in keep],{k:[w[i] for i in keep] for k,w in predictions.items()},'oberhau')
 save(out/'scores.json',report)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))

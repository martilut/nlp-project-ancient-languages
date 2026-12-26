"""Exploratory private reference probes, blinded review packets and word drift."""
import json,re,hashlib,csv,sys,collections,random
import numpy as np
from pathlib import Path
from inputs import dev,load,sha
from score import identify,save,lod
from evaluation.translation_metrics import read,score
from evaluation.terminology import candidates
from relations import evaluate
def panel(dv):
 # Equal weapon quotas and guaranteed representation of all seven chapters.
 ranked=sorted(dv,key=lambda r:hashlib.sha256(f"paired26:{r['id']}".encode()).digest())
 panel=[];seen=set()
 for r in ranked:
  if r['chapter'] not in seen:
   panel.append(r);seen.add(r['chapter'])
 for w in ('Sword','Dusack','Rapier'):
  rows=[r for r in ranked if r['chapter'].startswith(w)]
  left=8-sum(r in panel for r in rows)
  panel.extend([r for r in rows if r not in panel][:left])
 assert len(set(r['id'] for r in panel))==len(panel)==24
 return panel
def held(dv,models,out):
 sample=panel(dv)
 for k,keys in [('direct',['nllb-base','q4-base']),('tuned',['opus-100','nllb-100','q4fit-tuned'])]:
  norm=lambda s:s.replace('-100','-norm') if s.endswith('-100') else s+'_norm'
  names=keys+list(map(norm,keys))
  if not set(names)<=models.keys():continue
  p=out/k
  if (p/'done').exists():continue
  p.mkdir(exist_ok=True,parents=True)
  items=[(r,name) for r in sample for name in names]
  random.SystemRandom().shuffle(items)
  f=(p/'read.jsonl').open('x')
  with (p/'key.csv').open('x') as table:
   w=csv.writer(table);w.writerow(['item','id','arm'])
   for j,(r,name) in enumerate(items):
    tag=k[0]+str(1001+j)
    obs=dict(item=tag,source=r['de'],candidate=models[name][r['id']]['prediction'],**dict.fromkeys(['term','actor','action','direction','timing','confidence','evidence','reviewer'],''))
    f.write(json.dumps(obs,ensure_ascii=False)+'\n');w.writerow([tag,r['id'],name])
  f.close()
  assert len(list(map(json.loads,(p/'read.jsonl').open())))==len(items)
  (p/'done').write_text(sha(p/'read.jsonl')+'  read.jsonl\n'+sha(p/'key.csv')+'  key.csv\n')
def main():
 d,folder,out=map(Path,sys.argv[1:4]);dv=dev(d)
 out.mkdir(parents=True,exist_ok=True)
 norm=load(d/'meyer-normalized.jsonl','b84e364322a75c667576b759b3c1a4efb9195dd4974e44512247346a84db0156')
 ref={r['id']:r for r in dv}
 assert [r['id'] for r in dv]==[r['id'] for r in norm]
 rank=sorted(dv,key=lambda r:(len(r['de'].split()),r['id']))
 groups={'length'+str(i+1):list(g) for i,g in enumerate(np.array_split(rank,4))}
 for w in ['Sword','Dusack','Rapier']:groups[w]=[r for r in dv if r['chapter'].startswith(w)]
 term=[a for a,b in zip(dv,norm) if set(candidates(a['de']))-set(candidates(b['de']))]
 groups['lost_term_surface']=term
 groups['other']=[a for a in dv if a not in term]
 item=dict(changed=sum(a['de']!=b['de'] for a,b in zip(dv,norm)),any_term=sum(bool(candidates(r['de'])) for r in dv),term_loss=len(term),panel_sha=hashlib.sha256(json.dumps([r['id'] for r in panel(dv)]).encode()).hexdigest())
 save(out/'design.json',item)
 print(item)
 paths={}
 for job in map(Path,sys.argv[4:]):
  assert 'exit=0' in (job/'result/status').read_text()
  for f in (job/'result').glob('*/*.csv'):
   if f.name=='loss.csv':continue
   name=identify(f)
   assert name not in paths
   paths[name]=f
 models={}
 for key,f in sorted(paths.items()):
  assert sha(f)==lod(folder/(key+'.json'))['csv_sha256']
  models[key]=read(f,ref)
  if (out/(key+'.json')).exists():continue
  a,_=evaluate(dv,models[key])
  assert a['all']['gold_proxy']==140
  data=dict(terms=a,strata={g:dict(n=len(rows),chrF=score(rows,models[key])['chrF']) for g,rows in groups.items() if rows})
  save(out/(key+'.json'),data)
  print(key,a['all']['matched'],a['all']['f1'],flush=True)
 held(dv,models,out/'review')
if __name__=='__main__':main()

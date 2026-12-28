from pathlib import Path
from terms import *
import collections,json,hashlib,sys
def sha(f):
 with Path(f).open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def digest(a):return hashlib.sha256(json.dumps(a).encode()).hexdigest()
def load(path,h):
 assert sha(path)==h
 return list(map(json.loads,path.open()))
def train(p):return load(p/'meyer-train.jsonl','9dba1e0e085f51e9d2cd086a930dffa276508e58b11a7b27a1f7b6f2901d9d4d')
def dev(p):return load(p/'meyer-dev.jsonl','f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72')
def save(p,v):
 b=json.dumps(v,indent=2,sort_keys=True,ensure_ascii=False)+'\n'
 if p.exists():assert b==p.read_text(),p
 else:p.write_text(b)
def hits(s):return set(filter(None,map(family,words(s))))
def cue(s,k):return sum(t in CUES[k].split() for t in words(s))
def ordered(v):return sorted(v,key=lambda x:hashlib.sha256(f"42:{x['id']}".encode()).hexdigest())
def match(train,k):
 from scipy.optimize import linear_sum_assignment
 rows=sorted(train,key=lambda x:x['id'])
 def features(r):
  terms=hits(r['de'])
  return dict(id=r['id'],group=r['chapter'],a=len(r['de'].split()),b=len(r['en'].split()),c=cue(r['en'],k),terms=sorted(terms-{k}),member=k in terms)
 by={r['id']:features(r) for r in rows}
 positives=[r for r in by.values() if r['member']]
 pairs=[]
 for group in sorted({p['group'] for p in positives}):
  targets=[p for p in positives if p['group']==group]
  choices=[r for r in by.values() if r['group']==group and not r['member']]
  assert len(targets)<=len(choices)
  def cost(a,b):
   return int(bool(a['c'])!=bool(b['c']))*100000000+12*abs(a['c']-b['c'])+abs(a['a']-b['a'])+abs(a['b']-b['b'])+4*abs(len(a['terms'])-len(b['terms']))
  x,y=linear_sum_assignment([[cost(a,b) for b in choices] for a in targets])
  pairs.extend([[targets[i]['id'],choices[j]['id']] for i,j in zip(x,y)])
 cut,sham=map(set,zip(*pairs))
 assert len(cut)==len(sham)==len(pairs)==len(positives) and not cut&sham
 ids={key:[r['id'] for r in ordered(train) if r['id'] not in drop] for key,drop in [('full',set()),('excluded',cut),('matched',sham)]}
 def measure(key):
  v=[by[i] for i in ids[key]]
  return dict(n=len(v),exposed=sum(t['member'] for t in v),source=sum(t['a'] for t in v),target=sum(t['b'] for t in v),cue_count=sum(t['c'] for t in v),cue_rows=sum(bool(t['c']) for t in v),chapters=dict(collections.Counter(t['group'] for t in v)),other_counts=dict(collections.Counter(u for t in v for u in t['terms'])),joint=sum(t['member'] and bool(t['terms']) for t in v),substring_only=sum(any(PAT[k].search(w) and family(w)!=k for w in words(r['de'])) for r in train if r['id'] in ids[key]))
 metrics={key:measure(key) for key in ids}
 assert not metrics['excluded']['exposed'] and metrics['excluded']['chapters']==metrics['matched']['chapters']
 assert metrics['matched']['exposed']==len(positives)
 return dict(variants=dict(collections.Counter(w for x in train for w in words(x['de']) if family(w)==k)),pairs=pairs,ids=ids,metrics=metrics,digests={key:digest(v) for key,v in ids.items()})
if __name__=='__main__':
 path=Path(sys.argv[1])
 out=Path(sys.argv[2])
 tr=train(path)
 assert len(tr)==484==len(set(r['id'] for r in tr))
 panels={k:match(tr,k) for k in ('oberhau','unterhau','binden','winden')}
 save(out/'design.json',panels)
 for k,p in panels.items():print(k,[(name,v['n'],v['cue_rows']) for name,v in p['metrics'].items()])
 assert len(panels['oberhau']['pairs'])==42

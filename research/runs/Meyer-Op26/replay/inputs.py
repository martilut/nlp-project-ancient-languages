"""Generate H4 length matches and frozen S4 subsets on the CPU, without test access."""
from pathlib import Path
import hashlib,json,sys
def sha(f):
 with Path(f).open('rb') as s:return hashlib.file_digest(s,'sha256').hexdigest()
def load(path,h):
 assert sha(path)==h
 return list(map(json.loads,Path(path).open()))
def train(d):
 return load(d/'meyer-train.jsonl','9dba1e0e085f51e9d2cd086a930dffa276508e58b11a7b27a1f7b6f2901d9d4d')
def dev(d):
 return load(d/'meyer-dev.jsonl','f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72')
def letters(d):
 return load(d/'bullinger-synthetic-train.jsonl','96615ba5acc0251bb08b43a92edf45700173e39f08e7338534a7755101ca2716')
def subset(rows,pct,seed):
 ordered=sorted(rows,key=lambda r:hashlib.sha256(f"{seed}:{r['id']}".encode()).hexdigest())
 return ordered[:(len(ordered)*pct+50)//100]
def digest(rows):
 return hashlib.sha256(json.dumps([r['id'] for r in rows]).encode()).hexdigest()
if __name__=='__main__':
 import numpy as np
 from scipy.optimize import linear_sum_assignment
 from scipy.spatial.distance import cdist
 from transformers import AutoTokenizer
 d=Path(sys.argv[1]);t=AutoTokenizer.from_pretrained(sys.argv[2],local_files_only=True)
 a,b=train(d),letters(d)
 def lengths(data):
  e=t([x['de'] for x in data],text_target=[x['en'] for x in data],verbose=False)
  return np.stack([list(map(len,e[k])) for k in ['input_ids','labels']],axis=1)
 x,y=lengths(a),lengths(b)
 dist=cdist(x,y,metric='cityblock')
 # Global assignment with 363 dummy matches leaves the best 121 real pairs.
 cost=np.hstack([dist,np.zeros((len(a),len(a)-121))])
 i,j=linear_sum_assignment(cost)
 keep=j<len(b);i,j=i[keep],j[keep]
 assert len(i)==len(j)==121 and y[j].max()<=2048
 result={}
 for name,rows,z,idx in [('replay',a,x,i),('letters',b,y,j)]:
  rs=[rows[k] for k in idx]
  result[name]=dict(ids=[r['id'] for r in rs],sha256=digest(rs),tokens=z[idx].sum(0).tolist())
  print(name,len(idx),z[idx].sum(0),z[idx].max(0))
 print('sum abs within pairs',abs(x[i]-y[j]).sum(0))
 Path('matched.json').write_text(json.dumps(result,indent=2))

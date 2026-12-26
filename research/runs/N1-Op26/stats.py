"""Rescore normalization, including paired accuracy by source-form clusters."""
import hashlib,sys,json,collections,math
from pathlib import Path
import numpy as np
from ridges_dev import distance
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pairs(p):
 return [tuple(line.split('\t')) for line in p.read_text().splitlines() if line.strip()]
def interval(df,sizes):
 rng=np.random.default_rng(42)
 total=np.bincount(df[1],weights=df[0])
 samples=[]
 for _ in range(100):
  z=rng.integers(len(sizes),size=(100,len(sizes)))
  samples.extend(100*total[z].sum(1)/sizes[z].sum(1))
 return np.percentile(samples,[2.5,97.5]).tolist()
def main(d,tag,ref=None):
 corpus='anselm' if tag.startswith('N2') else 'ridges'
 src=d/tag
 summary=json.loads((src/'summary.json').read_text())
 arch=summary['arch']
 dev=pairs(d/f'{corpus}-dev.tsv');tr=pairs(d/f'{corpus}-train.tsv')
 assert (len(tr),len(dev))==((233937,45996) if corpus=='anselm' else (48987,11329))
 dic=collections.defaultdict(collections.Counter)
 for x,y in tr:dic[x][y]+=1
 def read(where):
  v=json.loads((d/where/'dev.json').read_text())
  assert [(x,y) for x,y,_,_ in v]==dev
  return v
 v=read(tag)
 seen=np.array([x in dic for x,y in dev])
 expected=[dic[x].most_common(1)[0][0] if x in dic else x for x,y in dev]
 assert all(r[3]==(w if known else r[2]) for r,w,known in zip(v,expected,seen))
 _,cluster=np.unique([x for x,y in dev],return_inverse=True)
 sizes=np.bincount(cluster)
 stats={};correct={}
 for name,pred in [('lookup',expected),('alone',[r[2] for r in v]),('hybrid',[r[3] for r in v])]:
  c=np.array([a==r[1] for a,r in zip(pred,dev)],int);correct[name]=c
  stats[name]=dict(accuracy=100*c.mean(),cer=100*sum(distance(a,y)/len(y) for a,(x,y) in zip(pred,dev))/len(dev),novel_accuracy=100*c[~seen].mean())
  if name!='lookup':
   for k in ['accuracy','cer']:assert math.isclose(stats[name][k],summary[arch if name=='alone' else 'dictionary_'+arch][k])
 if ref:
  other=read(ref)
  correct['cnn']=np.array([a==y for x,y,z,a in other],int)
 for key in ['lookup']+(['cnn'] if ref else []):
  gap=correct['hybrid']-correct[key]
  stats['vs_'+key]=dict(pp=100*gap.mean(),interval95=interval((gap,cluster),sizes),wins=int((gap>0).sum()),losses=int((gap<0).sum()))
 print(json.dumps(dict(metrics=stats,summary=summary,unseen=int((~seen).sum()),transfer=json.loads((src/'transfer.json').read_text()),sha256={p.name:digest(p) for p in list(src.iterdir())+[d/f'{corpus}-train.tsv',d/f'{corpus}-dev.tsv'] if p.is_file()}),indent=2))
if __name__=='__main__':main(Path(sys.argv[1]),*sys.argv[2:])

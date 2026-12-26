"""Rescore a local result tree. Requires project evaluation/ on PYTHONPATH. Never uploads predictions."""
import argparse,csv,hashlib,collections,json,math,sys,os
from pathlib import Path
import numpy as np
from sacrebleu.metrics import CHRF
from evaluation.translation_metrics import read,score,evaluate,matches
from evaluation.statistical_tests import ChapterSamples
from evaluation.cpu_study import h2
from inputs import sha,train,dev,subset,digest

def save(path,data):
 tmp=path.with_suffix('.tmp')
 tmp.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n')
 tmp.replace(path)
def lod(p):return json.loads(Path(p).read_text())
def identify(src):
 stage=src.stem
 base=src.parent.name
 if base.startswith('direct-'):return base[7:].replace('q06','q6')+'-'+stage
 if base=='qnorm':return 'q4fit-'+stage
 m,p,s,pre=base.split('-')
 if stage=='base':return m+'-control'
 if stage=='tuned_norm':return m+'-norm'
 assert stage=='tuned'
 return m+'-'+(pre if pre!='standard' else (p if s=='42' else 's'+s))
def check(f):
 for line in (f/'SHA256SUMS').read_text().splitlines():
  h,k=line.split(maxsplit=1)
  assert (f/k).resolve().is_relative_to(f.resolve()) and sha(f/k)==h,k
def fits(f,tr):
 info=lod(f/'config.json')
 m,pct,seed,pre,primary=info['case']
 assert not info['smoke'] and info['device']=='cuda'
 chosen=subset(tr,pct,seed)
 assert digest(chosen)==info['subset']
 loss=list(csv.DictReader((f/'loss.csv').open()))
 assert len(loss)==len(chosen)+(121 if pre!='standard' else 0)
 for k in ['loss','norm']:
  assert all(math.isfinite(float(r[k])) for r in loss)
 by={}
 for stage in dict.fromkeys(r['stage'] for r in loss):
  z=[r for r in loss if r['stage']==stage]
  assert [int(r['step']) for r in z]==list(range(len(z)))
  assert len(z)==(len(chosen) if stage=='meyer' else 121)
  by[stage]=dict(n=len(z),tokens=[sum(int(r[k]) for r in z) for k in ['input','target']],max_sequence=[max(int(r[k]) for r in z) for k in ['input','target']],mean_loss=float(np.mean([float(r['loss']) for r in z])))
 assert 'meyer' in by and (pre=='standard' or pre in by)
 model,=list((f/'fit').glob('*.safetensors'))
 from safetensors import safe_open
 with safe_open(str(model),framework='numpy') as weights:
  assert weights.keys()
  for k in weights.keys():
   a=weights.get_tensor(k)
   assert np.isfinite(a).all(),k
 return dict(info=info,training=by,weights_sha256=sha(model),loss_sha256=sha(f/'loss.csv'),manifest_sha256=sha(f/'SHA256SUMS'))
def calculate(src,key,ref,tr,dv,groups,out):
 system=read(src,ref)
 normalized=key.endswith('norm')
 gold=[x['en'] for x in dv]
 metric=CHRF()
 pred=[system[r['id']]['prediction'] for r in dv]
 report,flags,errors=evaluate(dv,system)
 report['any_flag']=sum(bool(v) for v in flags.values())
 report['chunked']=sum(int(r.get('chunks',1))>1 for r in system.values())
 report['empty']=sum(not p.strip() for p in pred)
 report['capped']=sum('hit_limit' in v for v in flags.values())
 report['prediction_digest']=hashlib.sha256(json.dumps(sorted((int(i),r['prediction']) for i,r in system.items()),separators=(',',':')).encode()).hexdigest()
 report['csv_sha256']=sha(src)
 report['screen_source']='original'
 for k in ('seconds','input_tokens','generated_tokens','peak_GiB'):
  if k in next(iter(system.values())):
   v=[float(r[k]) for r in system.values()]
   report[k]=max(v) if k=='peak_GiB' else sum(v)
 if 'generated_tokens' in report:report['tokens_per_sec']=report['generated_tokens']/report['seconds']
 samples=ChapterSamples(groups)
 scores=samples.scores(pred,[gold]); assert math.isclose(scores[0],report['chrF'])
 report['chapter95']=samples.summarize(scores)['interval95']
 if 'split_pct' in next(iter(system.values())) and not normalized:
  h=h2(src,tr,dv,groups)
  assert math.isclose(h['rho'][0],report['rho']);report['h2']=h
 # Private per-ID arrays remain in the local cache.
 np.savez(out/(key+'.npz'),samples=scores,sentence=100-np.asarray(errors))
 save(out/(key+'.json'),report)
 print(key,round(report['chrF'],4),report['any_flag'],flush=True)
def main():
 a=argparse.ArgumentParser()
 a.add_argument('data',type=Path);a.add_argument('out',type=Path)
 a.add_argument('--job',type=Path,nargs='*',default=[])
 a.add_argument('--qduel',type=Path);a.add_argument('--s4',type=Path)
 args=a.parse_args();d,out=args.data,args.out
 tr=train(d);dv=dev(d);ref={r['id']:r for r in dv}
 groups=np.array([r['chapter'] for r in dv])
 assert len(ref)==len(dv)==98 and len(set(groups))==7
 out.mkdir(parents=True,exist_ok=True)
 files={}
 for job in args.job:
  result=job/'result'
  assert 'exit=0' in (result/'status').read_text().splitlines()
  for f in sorted(result.iterdir()):
   if not f.is_dir():continue
   check(f)
   if (f/'loss.csv').exists():save(out/(identify(f/'tuned.csv')+'.fit.json'),fits(f,tr))
   for src in f.glob('*.csv'):
    if src.name!='loss.csv':
     key=identify(src);assert key not in files
     files[key]=src
 if args.qduel:
  check(args.qduel)
  files.update({'orig-control':args.qduel/'base.csv','orig-100':args.qduel/'tuned.csv'})
  for x in (10,25,50,75):
   f=args.s4/('S4-Q42-'+str(x));check(f)
   assert lod(f/'config.json')['subset']['sha256']==digest(subset(tr,x,42))
   files['orig-'+str(x)]=f/'tuned.csv'
 for key,src in files.items():
  if (out/(key+'.json')).exists():
   assert sha(src)==lod(out/(key+'.json'))['csv_sha256']
   continue
  calculate(src,key,ref,tr,dv,groups,out)
if __name__=='__main__':main()

"""Aggregate paired scores and overlap sensitivities for the private dev experiment."""
import json,sys,collections,itertools
from pathlib import Path
import numpy as np
from evaluation.statistical_tests import ChapterSamples
from inputs import dev
def analyze(data,folder):
 dv=dev(data)
 groups=[r['chapter'] for r in dv]
 sample=ChapterSamples(groups)
 scores={};arrays={};sent={};res={};comparisons={}
 for f in folder.glob('*.npz'):
  name=f.stem
  report=scores[name]=json.loads(f.with_suffix('.json').read_text())
  with np.load(f) as z:
   a=arrays[name]=z['samples']
   s=sent[name]=z['sentence']
   assert a.shape==(10008,) and s.shape==(98,) and np.isfinite(a).all() and np.isfinite(s).all()
   assert abs(a[0]-report['chrF'])<1e-8 and report['n']==98
  res[name]=dict(zip(('full','minus8','minus10','pp','bleu'),[report['chrF'],*[report['excluding_overlap'][k]['chrF'] for k in ('8','10')],report['chrFpp'],report['BLEU']]))
 def contrast(label,terms,unit=False):
  if not set(terms)<=arrays.keys():return
  delta=sum(w*arrays[n] for n,w in terms.items())
  result=sample.summarize(delta)
  result.update(coefficients=terms,estimates={k:sum(w*res[n][k] for n,w in terms.items()) for k in res[next(iter(terms))]})
  if unit:
   s=sum(w*sent[n] for n,w in terms.items())
   def counts(x):return [int(np.sum(x>1e-9)),int(np.sum(np.abs(x)<=1e-9)),int(np.sum(x< -1e-9))]
   result['wtl']=counts(s)
   result['weapon']={k:counts(s[np.array([g.split('_')[0]==k for g in groups])]) for k in sorted({g.split('_')[0] for g in groups})}
  comparisons[label]=result
 def diff(label,a,b):contrast(label,{a:1,b:-1},True)
 fracs=[10,25,50,75,100]
 models=['orig','nllb','opus']
 weights=np.convolve(np.diff(fracs),[.5,.5])/90
 assert abs(sum(weights)-1)<1e-10
 auc={}
 for m in models:
  for pct in fracs:diff(m+'-gain'+str(pct),f'{m}-{pct}',m+'-control')
  for seed in ['7','123']:diff(m+'-seed'+seed,m+'-s'+seed,m+'-100')
  a={f'{m}-{p}':float(w) for p,w in zip(fracs,weights)}
  for key,terms in [('area',a),('uplift',{**a,m+'-control':-1})]:
   label=m+'-'+key
   auc[label]=terms
   contrast(label,terms)
 for m,n in itertools.combinations(models,2):
  for key in ['area','uplift']:
   contrast(f'{m}-vs-{n}-{key}',{**auc[m+'-'+key],**{k:-v for k,v in auc[n+'-'+key].items()}})
  for f in fracs:diff(f'{m}-vs-{n}-{f}',f'{m}-{f}',f'{n}-{f}')
 for a,b in [('letters','replay'),('letters','100'),('replay','100')]:
  diff(a+'-'+b,'opus-'+a,'opus-'+b)
 for m in ['q6','q17','q8','nllb']:diff(m+'-vs-q4',m+'-base','q4-base')
 diff('q17-vs-q6','q17-base','q6-base')
 diff('q4-vs-q17','q4-base','q17-base')
 diff('prompt','q4fit-alternate','q4fit-tuned')
 diff('reload','q4fit-tuned','orig-100')
 norm={'direct-Qwen':('q4-base_norm','q4-base'),'direct-NLLB':('nllb-base_norm','nllb-base'),'Qwen':('q4fit-tuned_norm','q4fit-tuned'),'NLLB':('nllb-norm','nllb-100'),'OPUS':('opus-norm','opus-100')}
 for m,(a,b) in norm.items():diff('norm-'+m,a,b)
 for left,right in [('OPUS','Qwen'),('OPUS','NLLB'),('NLLB','Qwen'),('OPUS','direct-Qwen'),('direct-NLLB','direct-Qwen')]:
  a,b=norm[left];c,d=norm[right]
  contrast('norm-'+left+'-vs-'+right,{a:1,b:-1,c:-1,d:1})
 return comparisons
if __name__=='__main__':
 result=analyze(Path(sys.argv[1]),Path(sys.argv[2]))
 Path(sys.argv[3]).write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')
 for k,v in result.items():
  print(k,*(round(x,3) for x in [v['delta_chrF'],*v['interval95']]),v.get('wtl',''))

"""Private verification of complete model return, ordering and paired scores."""
from replay import *
import hashlib,math
def verify(d,data,model,repo):
 import torch,transformers as hf
 from safetensors.torch import load_file
 from pilot import load_model
 sys.path.insert(0,str(repo))
 from evaluation.failure_detection import flags
 m=load_model(model,torch,hf)
 from transformers import AutoTokenizer
 tok=AutoTokenizer.from_pretrained(model,local_files_only=True)
 tr={r['id']:r for r in train(data)}
 dv=dev(data)
 ref=[r['en'] for r in dv]
 report=json.loads((d/'aggregate.json').read_text())
 assert len(tr)==484 and len(dv)==98
 folder=d/'trio'
 initial={k:p for k,p in m.named_parameters()}
 hashes={}
 extra={}
 for arm in ['full','excluded','matched']:
  weights=folder/(arm+'.safetensors')
  params=load_file(weights)
  assert initial.keys()==params.keys()
  for k,v in params.items():
   assert v.shape==initial[k].shape and torch.isfinite(v).all() and v.dtype==torch.float32
   if not initial[k].requires_grad:assert torch.equal(v,initial[k])
  assert not torch.equal(params['model.shared.weight'],initial['model.shared.weight'])
  hashes[arm]=sha(weights)
  del params
  for j,r in enumerate(csv.DictReader(open(folder/(arm+'-loss.csv')))):
   assert j==int(r['step']) and all(math.isfinite(float(r[f])) for f in ('loss','norm','seconds'))
   row=tr[int(r['id'])]
   z=tok(row['de'],text_target=row['en'],verbose=False)
   assert len(z.input_ids)==int(r['input']) and len(z.labels)==int(r['target'])
  preds=list(map(json.loads,open(folder/(arm+'.jsonl'))))
  assert all(t['empty']==(not t['prediction'].strip()) and t['cap']==(t['generated']>=896) for t in preds)
  text=[r['prediction'] for r in preds]
  extra[arm]=dict(flagged=sum(bool(flags(r['de'],x)) for r,x in zip(dv,text,strict=True)),
                 caps=sum(r['generated']==896 for r in preds),rows=len(text))
  s=report['scores']['systems'][arm]
  for metric,k in [(CHRF(),'chrF'),(CHRF(word_order=2),'chrFpp'),(BLEU(),'bleu')]:
   assert abs(metric.corpus_score(text,[ref]).score-s[k])<1e-8
 assert len(set(hashes.values()))==3
 save(d/'extra.json',extra)
 print('Three distinct complete checkpoints and corpora verified')
if __name__=='__main__':verify(*map(Path,sys.argv[1:]))

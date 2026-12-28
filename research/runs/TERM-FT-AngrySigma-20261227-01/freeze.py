"""Prepare and verify the protocol before running a fit."""
from pilot import *

def check_time(seconds, projection=0):
 if seconds>=2880 or seconds+projection>2880:
  raise TimeoutError('GPU replication time gate')

def freeze(inp,d,design,base):
 import torch
 from transformers import AutoTokenizer
 tr=train(inp)
 assert len(tr)==484==len(set(r['id'] for r in tr))
 p=match(tr,'oberhau')
 assert json.loads(design.read_text())['oberhau']==json.loads(json.dumps(p))
 assert sha(design)==base['files']['design.json']
 arms={}
 for name,n in zip(('full','excluded','matched'),(484,442,442)):
  ids=p['ids'][name].copy()
  assert len(ids)==len(set(ids))==n
  random.Random(42).shuffle(ids)
  arms[name]=digest(ids)
 assert {f.name:sha(f) for f in d.iterdir()}=={k:v for k,v in base['files'].items() if k not in ('PLAN.md','design.json') and not k.endswith('.py')}
 dv=dev(inp)
 assert len(dv)==98 and [r['id'] for r in dv]==base['ids']
 assert digest(base['ids'])==base['sha']
 assert len(set(base['ids']))==98 and len({r['chapter'] for r in dv})==7
 tok=AutoTokenizer.from_pretrained(d,local_files_only=True)
 data=[tok(r['de'],text_target=r['en'],verbose=False) for r in tr]
 devx=[tok(r['de'],verbose=False).input_ids for r in dv]
 assert max(map(len,devx))==base['max_source']
 assert max(max(len(x.input_ids),len(x.labels)) for x in data)<=2048
 return dict(order=arms,dev=base['sha'],train_sha=sha(inp/'meyer-train.jsonl'),dev_sha=sha(inp/'meyer-dev.jsonl'),tokens=digest([[z.input_ids,z.labels] for z in data]+devx),files=base['files'])
if __name__=='__main__':
 import transformers as hf,torch
 inp,d,plan,baseline=map(Path,sys.argv[1:])
 f=freeze(inp,d,plan,json.loads(baseline.read_text()))
 m=load_model(d,torch,hf)
 assert all(p.dtype==torch.float32 for p in m.parameters())
 assert m.model.decoder.embed_positions.weight.shape[0]==m.model.encoder.embed_positions.weight.shape[0]==2048
 save(Path('public/frozen.json'),f)
 print('stock and tokenizer passed',torch.__version__,hf.__version__,f['order'])

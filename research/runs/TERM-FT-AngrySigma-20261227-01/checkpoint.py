"""Private first-row decoder audit. A strict CPU mismatch is recorded, never substituted."""
from pilot import *
import torch,transformers as hf
from safetensors.torch import load_file
import sys
def audit(data,model,root,all_rows=False):
 dv=dev(data)
 tok=hf.AutoTokenizer.from_pretrained(model,local_files_only=True)
 torch.set_num_threads(3)
 for arm in ('full','excluded','matched'):
  m=load_model(model,torch,hf)
  state=load_file(root/'trio'/(arm+'.safetensors'))
  assert set(state)==set(dict(m.named_parameters()))
  with torch.no_grad():
   for name,z in m.named_parameters():z.copy_(state[name])
  del state
  rows=list(map(json.loads,open(root/'trio'/(arm+'.jsonl'))))
  assert len(dv)==len(rows)
  n=0
  stop=len(dv) if all_rows else 1
  for r,q in zip(dv[:stop],rows[:stop],strict=True):
   assert q['id']==r['id']
   x=tok(r['de'],verbose=False).input_ids
   y,l=generate(m,tok,x,torch,896)
   n+=int((y,l)==(q['prediction'],q['generated']))
  print(arm,n,stop,flush=True)
  del m
if __name__=='__main__':audit(*map(Path,sys.argv[1:4]),sys.argv[4:]==['--all'])

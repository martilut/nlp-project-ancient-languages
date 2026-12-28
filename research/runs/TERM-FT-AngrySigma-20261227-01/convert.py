from pathlib import Path
import torch, json,shutil,hashlib
from transformers import MarianMTModel, MarianConfig
from safetensors.torch import load_file
d=Path('opus-base')
p=d/'pytorch_model.bin'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
assert sha(p)=='e743c3070f61f477cb62fe95ef2c9be2e77f3e488cb6b8030ff8a19e8295c87d'
print(torch.__version__)
assert tuple(map(int,torch.__version__.split('.')[:2]))>=(2,6)
w=torch.load(p,weights_only=True,map_location='cpu')
cfg=MarianConfig.from_pretrained(d,local_files_only=True)
m=MarianMTModel(cfg)
res=m.load_state_dict(w,strict=False)
print(res,len(w))
assert res.missing_keys==['lm_head.weight'] and not res.unexpected_keys
assert torch.equal(m.lm_head.weight,w['model.shared.weight'])
for k,v in w.items():assert torch.equal(m.state_dict()[k],v),k
dst=Path('verified/opus')
assert not dst.exists()
m.save_pretrained(dst,safe_serialization=True)
for f in d.iterdir():
 if f.name not in ['config.json','pytorch_model.bin']:shutil.copyfile(f,dst/f.name)
n=MarianMTModel.from_pretrained(dst,local_files_only=True,use_safetensors=True)
assert len({x.weight.data_ptr() for x in [n.model.shared,n.model.encoder.embed_tokens,n.model.decoder.embed_tokens,n.lm_head]})==1
for k,v in w.items():assert torch.equal(n.state_dict()[k],v)
print('roundtrip',sha(dst/'model.safetensors'),sum(x.numel() for x in n.parameters()))

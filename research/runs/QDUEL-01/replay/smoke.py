"""Offline plumbing test with an invented vocabulary and synthetic pairs."""
import sys
import csv
import json
import tempfile
from pathlib import Path
import torch
import transformers as hf
from tokenizers import Tokenizer, models, pre_tokenizers
from peft import PeftModel, prepare_model_for_kbit_training
if not __debug__:
    raise RuntimeError("Run the smoke test with assertions enabled")
if sys.argv[1] == "QDUEL-01":
    from baseline import adapt, encode, inputs, rate, run, Namespace
else:
    from fit import adapt, encode, inputs, rate, run, Namespace

torch.set_num_threads(1)
hf.set_seed(42)
train, dev = inputs()
print('Frozen splits verified', len(train),len(dev))
lrs = [rate(i,484,5e-5) for i in range(484)]
assert lrs.index(max(lrs)) == 23 and abs(lrs[-1]-5e-6)<1e-12
assert all(a>b for a,b in zip(lrs[23:],lrs[24:]))
tok=Tokenizer(models.WordLevel({'[UNK]':0,'[PAD]':1,'[EOS]':2,'das':3,'the':4,'blade':5,'cut':6},unk_token='[UNK]'))
tok.pre_tokenizer=pre_tokenizers.Whitespace()
tok=hf.PreTrainedTokenizerFast(tokenizer_object=tok,unk_token='[UNK]',pad_token='[PAD]',eos_token='[EOS]')
cfg=hf.Qwen3Config(vocab_size=7,hidden_size=32,intermediate_size=64,num_hidden_layers=1,
    num_attention_heads=2,num_key_value_heads=1,head_dim=16,max_position_embeddings=256,
    bos_token_id=0,eos_token_id=2,pad_token_id=1,tie_word_embeddings=True)
base=hf.Qwen3ForCausalLM(cfg)
model=adapt(prepare_model_for_kbit_training(base))
rows=[dict(id=900001+i,chapter=str(i%2),de='das',en='the blade cut') for i in range(4)]
x,y=encode(tok,rows[0],True,True)
assert y[-4:]==[4,5,6,2] and set(y[:-4])=={-100}
assert encode(tok,dict(de='das'),True,False)[0]==x[:-4]
with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    args=Namespace(run=sys.argv[1],device='cpu',family='llm',tokens=4,target=None,lr=5e-5,seed=42,epochs=1)
    for r in rows:
        r['spans']=[[10,13]]
        r['context']='Weapon: longsword.\n' if args.run!='QDUEL-04' else ''
    run(args,folder,model,tok,rows,rows)
    assert len(list(csv.DictReader((folder/'loss.csv').open())))==(1 if args.run=='QDUEL-04' else 4)
    assert json.loads((folder/'metrics.json').read_text())['tuned']['n']==4
    restored=PeftModel.from_pretrained(hf.Qwen3ForCausalLM(cfg),folder/'fit')
    b=[p for n,p in restored.named_parameters() if 'lora_B' in n]
    assert len(b)==7 and all(torch.count_nonzero(p) for p in b)
print('SMOKE PASS: synthetic CPU only')

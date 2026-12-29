import os,json,time,csv,hashlib,sys
from pathlib import Path
import torch
import transformers as hf
from peft import PeftModel,prepare_model_for_kbit_training
from translation.h7 import chat,prompt
from translation.run_environment import create_trial
from mixture import generate
path=Path('results/token8')
names=['42','7','123']
def save(k,v):
 (path/k).write_text(json.dumps(v,allow_nan=False,indent=2))
def decode(tok,ids):return tok.decode(ids,skip_special_tokens=True).strip()
def rows(tok):
 q=json.loads(Path('queries.json').read_text())
 assert len(q)==98 and all(set(r)=={'id','de'} for r in q)
 return q
@torch.inference_mode()
def controls(m,t,inputs,eos):
 ids=inputs.input_ids
 mask=inputs.attention_mask
 pos=(mask.long().cumsum(-1)-1).masked_fill(mask==0,1)
 logits=[]
 caches=[]
 evidence=[]
 for name in names:
    m.set_adapter(name)
    m.eval()
    assert m.active_adapter==name and not any(x.training for x in m.modules())
    out=m(input_ids=ids,attention_mask=mask,position_ids=pos,use_cache=True,logits_to_keep=1,return_dict=True)
    caches.append(out.past_key_values)
    logits.append(out.logits[:,-1].float())
 assert len(set(map(id,caches)))==3
 from mixture import next_token
 common=next_token(logits)[:,None]
 mask2=torch.cat([mask,torch.ones_like(mask[:,:1])],1)
 assert torch.equal(common,torch.stack([x.softmax(-1) for x in logits]).mean(0).argmax(-1)[:,None])
 for j,name in enumerate(names):
    m.set_adapter(name);m.eval()
    delta=(logits[j]-logits[(j+1)%3]).abs().max().item()
    assert delta>0 and torch.isfinite(logits[j]).all()
    def last(x,p,c):
        return m(input_ids=x,attention_mask=mask2,position_ids=p,past_key_values=c,use_cache=True,logits_to_keep=1,return_dict=True).logits[:,-1].float()
    cache=last(common,pos[:,-1:]+1,caches[j])
    fresh=last(torch.cat([ids,common],1),torch.cat([pos,pos[:,-1:]+1],1),None)
    assert torch.isfinite(cache).all() and torch.isfinite(fresh).all()
    assert torch.equal(cache.argmax(1),fresh.argmax(1))
    evidence.append(dict(adapter=name,effect=delta,max_abs=(cache-fresh).abs().max().item(),mean_abs=(cache-fresh).abs().mean().item(),top_equal=True))
 m.set_adapter('7');m.eval()
 part={k:v[:2] for k,v in inputs.items()}
 ys=m.generate(**part,max_new_tokens=896,do_sample=False,pad_token_id=t.pad_token_id)[:,ids.shape[1]:]
 save('controls.json',dict(parity=evidence,single=ys.tolist(),prefix=common.flatten().tolist(),eos=eos))
 print('STEP controls verified',flush=True)
def main():
 assert torch.cuda.device_count()==1 and 'H100' in torch.cuda.get_device_name()
 assert Path('condition').read_text()=='token'
 create_trial(path)
 hf.set_seed(42)
 start=time.monotonic()
 tok=hf.AutoTokenizer.from_pretrained('model',padding_side='left')
 data=rows(tok)
 quant=hf.BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=torch.bfloat16)
 m=hf.AutoModelForCausalLM.from_pretrained('model',device_map={'':0},dtype=torch.bfloat16,quantization_config=quant,use_safetensors=True)
 m=prepare_model_for_kbit_training(m,gradient_checkpointing_kwargs={'use_reentrant':False})
 m=PeftModel.from_pretrained(m,'adapters/42',adapter_name='42',is_trainable=False)
 for k in names[1:]:m.load_adapter('adapters/'+k,adapter_name=k,is_trainable=False)
 m.eval()
 assert set(m.peft_config)==set(names) and m.config.num_hidden_layers==36
 assert all(sum(1 for n,v in m.named_parameters() if '.lora_B.'+k+'.' in n and torch.count_nonzero(v))==252 for k in names)
 stop=m.generation_config.eos_token_id
 stops=sorted(stop if isinstance(stop,list) else [stop])
 assert tok.eos_token_id in stops
 save('device.json',dict(gpu=torch.cuda.get_device_name(),torch=torch.__version__,cuda=torch.version.cuda,order=names))
 with (path/'mixture.csv').open('x',newline='') as f,(path/'mixture.trace').open('x') as trace:
    w=csv.writer(f);w.writerow(['id','prediction','hit_limit'])
    for i in range(0,len(data),16):
        t=time.monotonic()
        chunk=data[i:i+16]
        texts=[chat(tok,prompt(r['de']).removesuffix("\nEnglish:")) for r in chunk]
        batch=tok(texts,padding=True,add_special_tokens=False,return_tensors='pt').to('cuda')
        assert all(batch.input_ids[j][batch.attention_mask[j].bool()].tolist()==tok(v,add_special_tokens=False).input_ids for j,v in enumerate(texts))
        if i==0:controls(m,tok,batch,stops)
        m.eval()
        yy=generate(m,batch.input_ids,batch.attention_mask,names,stops,tok.pad_token_id)
        for r,y in zip(chunk,yy.tolist(),strict=True):
            L=next((k+1 for k,tokid in enumerate(y) if tokid in stops),len(y))
            assert all(x==tok.pad_token_id for x in y[L:]) and (y[L-1] in stops or L==896)
            w.writerow([r['id'],decode(tok,y),len(y)==896 and not set(y)&{tok.pad_token_id,tok.eos_token_id}])
            print(json.dumps(dict(id=r['id'],raw=y,stop=stops,pad=tok.pad_token_id,eos=y[L-1] in stops,length=L,cap=L==896,width=batch.input_ids.size(1),batch=i//16,seconds=time.monotonic()-t)),file=trace,flush=True)
        f.flush()
        print('STEP mixture rows',i+len(chunk),flush=True)
 save('timing.json',dict(seconds=time.monotonic()-start,peak_bytes=torch.cuda.max_memory_allocated()))
if __name__=='__main__':main()

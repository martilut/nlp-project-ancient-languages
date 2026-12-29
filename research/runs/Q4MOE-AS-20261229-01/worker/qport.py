"""Offline native Qwen4 text-only loading with bounded shard placement."""
import json,re,torch,transformers as hf
from pathlib import Path
from peft import get_peft_model,LoraConfig
from safetensors import safe_open
from accelerate import init_empty_weights
from translation.fit import prompt
targets=['q_proj','k_proj','v_proj','o_proj','in_proj_qkv','in_proj_z','in_proj_a','in_proj_b','out_proj','up_proj','gate_proj','down_proj']
def render(tok,de):
    user=prompt(de).removesuffix('\nEnglish:')
    message=[dict(role='user',content=user)]
    opts=dict(reasoning_effort='off',enable_thinking=False,add_generation_prompt=True)
    template=tok.apply_chat_template(message,**opts,tokenize=False)
    assert template.endswith('<think></think>') and template.count(user)==1
    ids=tok.encode(template,add_special_tokens=False)
    assert tok.decode(ids,skip_special_tokens=False)==template
    assert ids==tok.apply_chat_template(message,**opts,tokenize=True,return_dict=True)['input_ids']
    assert ids.count(tok.convert_tokens_to_ids('<|im_start|>'))==3
    assert ids.count(tok.convert_tokens_to_ids('<|im_end|>'))==2
    return template
def encode(tok,row):
    prefix=tok.encode(render(tok,row['de']),add_special_tokens=False)
    answer=tok.encode(row['en'],add_special_tokens=False)
    assert answer and not set(answer).intersection(tok.all_special_ids)
    assert tok.decode(answer)==row['en']
    answer+=[tok.eos_token_id]
    return prefix+answer,[-100]*len(prefix)+answer

def skeleton(path):
    cfg=hf.AutoConfig.from_pretrained(path,local_files_only=True).text_config
    cfg._experts_implementation='grouped_mm'
    with init_empty_weights(include_buffers=False):
        m=hf.Qwen4MoeForCausalLM(cfg)
    m.generation_config=hf.GenerationConfig.from_pretrained(path,local_files_only=True)
    return m

def locations(m,path):
    index=json.loads((Path(path)/'model.safetensors.index.json').read_text())['weight_map']
    found={}
    for k,f in index.items():
        if k.startswith(('model.visual.','mtp.')):continue
        key=k.replace('model.language_model.','model.')
        shard=re.search(r'ngram_embedding\.shard_(\d+)\.weight$',key)
        if shard:key=key.replace(shard[0],'ngram_embedding.weight')
        found.setdefault(key,[]).append((int(shard[1]) if shard else 0,f,k))
    params=m.state_dict()
    assert set(params)==set(found),sorted(set(params)^set(found))[:8]
    for k,v in found.items():
        n=m.config.split_ngram_parts if k.endswith('ngram_embedding.weight') else 1
        assert sorted(i for i,_,_ in v)==list(range(n))
    return found

def adapt(m):
    m.requires_grad_(False)
    m.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
    model=get_peft_model(m,LoraConfig(task_type='CAUSAL_LM',r=16,lora_alpha=32,lora_dropout=.05,target_modules=targets))
    for k,p in model.named_parameters():
        if p.requires_grad:
            assert '.lora_' in k and any('.'+t+'.lora_' in k for t in targets)
            p.data=p.data.float()
    return model

def stock(path,device,quant=True):
    m=skeleton(path)
    sources=locations(m,path)
    # Stream lexical parts directly into one host table, all other text tensors to device.
    for name,p in m.state_dict().items():
        layer,attr=name.rsplit('.',1)
        mod=m.get_submodule(layer)
        cpu=name.endswith('ngram_embedding.weight')
        dst='cpu' if cpu else device
        dtype=torch.bfloat16 if p.is_floating_point() else p.dtype
        buf=torch.empty(p.shape,device=dst,dtype=dtype)
        pos=0
        for i,file,key in sorted(sources[name]):
            with safe_open(str(Path(path)/file),framework='pt',device='cpu') as src:
                value=src.get_tensor(key)
                assert value.is_floating_point()==p.is_floating_point()
                buf.narrow(0,pos,len(value)).copy_(value)
                pos+=len(value)
                del value
        assert pos==len(buf)
        if attr in mod._buffers:
            setattr(mod,attr,buf)
        elif quant and isinstance(mod,torch.nn.Linear) and layer.split('.')[-1] in targets:
            from bitsandbytes.nn import Linear4bit,Params4bit
            with torch.device('meta'):
                linear=Linear4bit(mod.in_features,mod.out_features,bias=False,compute_dtype=dtype,compress_statistics=True,quant_type='nf4')
            assert mod.bias is None
            linear.weight=Params4bit(buf,requires_grad=False,compress_statistics=True,quant_type='nf4',module=linear).to(device)
            parent,last=layer.rsplit('.',1)
            setattr(m.get_submodule(parent),last,linear)
        else:
            setattr(mod,attr,torch.nn.Parameter(buf,requires_grad=False))
        del buf
    for module in m.modules():
        for k,b in module.named_buffers(recurse=False):
            setattr(module,k,b.to(device))
    m.is_loaded_in_4bit=quant
    print('STEP loaded text',sum(p.numel()*p.element_size() for p in m.parameters() if p.is_cuda),flush=True)
    return adapt(m)

def response_loss(model,ids,labels):
    from torch.utils.checkpoint import checkpoint
    core=model.get_base_model()
    states=core.model(input_ids=ids,attention_mask=torch.ones_like(ids),use_cache=False).last_hidden_state
    start=labels.size(1)-(labels!=-100).sum().item()
    assert start>=1 and (labels[:,start:]!=-100).all()
    def summed(x,y):
        scores=core.lm_head(x).float()
        return torch.nn.functional.cross_entropy(scores,y,reduction='sum')
    features=states[0,start-1:-1]
    answers=labels[0,start:]
    return sum(checkpoint(summed,x,y,use_reentrant=False) for x,y in zip(features.split(128),answers.split(128),strict=True))/len(answers)

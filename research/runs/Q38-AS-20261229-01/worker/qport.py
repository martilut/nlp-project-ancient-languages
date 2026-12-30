"""Text-only adapter and rendering port, offline."""
import json,torch,transformers as hf
from pathlib import Path
from peft import get_peft_model,LoraConfig,prepare_model_for_kbit_training
from translation.fit import prompt
targets=['q_proj','k_proj','v_proj','o_proj','in_proj_qkv','in_proj_z','in_proj_a','in_proj_b','out_proj','up_proj','gate_proj','down_proj']
def render(tok,de):
    user=prompt(de).removesuffix('\nEnglish:')
    message=[dict(role='user',content=user)]
    template=tok.apply_chat_template(message,enable_thinking=False,add_generation_prompt=True,tokenize=False)
    assert template.endswith('<think>\n\n</think>\n\n') and template.count(user)==1
    ids=tok.encode(template,add_special_tokens=False)
    assert tok.decode(ids,skip_special_tokens=False)==template
    assert ids==tok.apply_chat_template(message,enable_thinking=False,add_generation_prompt=True,tokenize=True,return_dict=True)['input_ids']
    return template
def encode(tok,row):
    prefix=tok.encode(render(tok,row['de']),add_special_tokens=False)
    answer=tok.encode(row['en'],add_special_tokens=False)
    assert answer and not set(answer).intersection(tok.all_special_ids)
    assert tok.decode(answer)==row['en']
    answer+=[tok.eos_token_id]
    return prefix+answer,[-100]*len(prefix)+answer
def adapt(model):
    m=prepare_model_for_kbit_training(model,gradient_checkpointing_kwargs={'use_reentrant':False})
    return get_peft_model(m,LoraConfig(task_type='CAUSAL_LM',r=16,lora_alpha=32,lora_dropout=.05,target_modules=targets))
def quant():
    return hf.BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=torch.bfloat16)
def stock(path,device):
    cfg=hf.Qwen3_5TextConfig.from_pretrained(path,local_files_only=True)
    model,info=hf.Qwen3_5ForCausalLM.from_pretrained(path,config=cfg,device_map={'':device},dtype=torch.bfloat16,quantization_config=quant(),local_files_only=True,use_safetensors=True,output_loading_info=True)
    assert not any(info.get(k) for k in ('missing_keys','mismatched_keys','error_msgs'))
    assert all(x.startswith(('model.visual.','mtp.','visual.')) for x in info['unexpected_keys'])
    return adapt(model)

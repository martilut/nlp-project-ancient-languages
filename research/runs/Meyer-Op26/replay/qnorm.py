"""Reopen the verified QDUEL-01 adapter. Raw, normalized and alternative instruction only."""
from pathlib import Path
import csv,time,json,torch,transformers as hf
from peft import PeftModel,prepare_model_for_kbit_training
from inputs import sha
from trial import sources,save
from c1 import PROMPT
@torch.inference_mode()
def predict(net,tok,out,name,rows):
 with (out/(name+'.csv')).open('x',newline='') as f:
  w=csv.writer(f);w.writerow(['id','prediction','hit_limit','empty_part','input_tokens','generated_tokens','seconds'])
  for ix,r in enumerate(rows):
   start=time.perf_counter()
   instr=PROMPT if name=='alternate' else 'Translate this Early New High German fencing passage into modern English. Return only the translation.\nGerman: '
   text='<|im_start|>user\n'+instr+r['de']+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
   x=tok(text,add_special_tokens=False,return_tensors='pt').input_ids.to('cuda')
   assert x.shape[1]+896<=net.config.max_position_embeddings
   new=net.generate(input_ids=x,attention_mask=torch.ones_like(x),max_new_tokens=896,do_sample=False,num_beams=1)[0,x.shape[1]:].tolist()
   y=tok.decode(new,skip_special_tokens=True)
   w.writerow([r['id'],y,len(new)>=896,not y.strip(),x.shape[1],len(new),time.perf_counter()-start]);f.flush()
   if ix%10==0:print('STEP qnorm',name,ix,flush=True)
def main():
 assert sha('adapter/adapter_config.json')=='8e2e4b2d1f715b3d8dc8a9ce7ba0e74e6f1ac06fe9c6a0acab1af020ba77c8c9'
 assert sha('adapter/adapter_model.safetensors')=='a317cdb2b6c25832040447dd56efd91037729672ea68d41915e1794986a1f384'
 assert torch.cuda.device_count()==1 and 'H100' in torch.cuda.get_device_name()
 hf.set_seed(42)
 out=Path('result/qnorm');out.mkdir()
 start=time.time()
 _,raw,norm=sources()
 modeldir=Path('hub/models--Qwen--Qwen3-4B/snapshots/1cfa9a7208912126459214e8b04321603b3df60c')
 tok=hf.AutoTokenizer.from_pretrained(modeldir,local_files_only=True)
 q=hf.BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=torch.bfloat16)
 model=hf.AutoModelForCausalLM.from_pretrained(modeldir,device_map={'':0},dtype=torch.bfloat16,quantization_config=q,use_safetensors=True,local_files_only=True)
 model=prepare_model_for_kbit_training(model,gradient_checkpointing_kwargs={'use_reentrant':False})
 net=PeftModel.from_pretrained(model,'adapter',local_files_only=True,is_trainable=False).eval()
 net.config.use_cache=True
 save(out.parent/'environment.json',dict(torch=torch.__version__,cuda=torch.version.cuda,gpu=torch.cuda.get_device_name(),transformers=hf.__version__,job='QN'))
 for name,rows in [('tuned',raw),('tuned_norm',norm),('alternate',raw)]:predict(net,tok,out,name,rows)
 save(out/'time.json',dict(start=start,finish=time.time(),peak_bytes=torch.cuda.max_memory_allocated()))
 (out/'SHA256SUMS').write_text(''.join(f'{sha(f)}  {f.name}\n' for f in sorted(out.iterdir())))
if __name__=='__main__':main()

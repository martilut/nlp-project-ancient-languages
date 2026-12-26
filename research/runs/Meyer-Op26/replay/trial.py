"""Private train/dev trials. One fresh model per fit. Evaluation runs separately on CPU."""
from pathlib import Path
import os,json,sys,random,csv,gc,math,hashlib,time,traceback,platform
from inputs import train,dev,letters,load,subset,digest,sha
D=Path('data')
def save(p,obj):p.write_text(json.dumps(obj,indent=2)+'\n')
def sources():
 tr=train(D);dv=dev(D)
 norm=load(D/'meyer-normalized.jsonl','b84e364322a75c667576b759b3c1a4efb9195dd4974e44512247346a84db0156')
 assert len(tr)==484 and len(dv)==98 and [r['id'] for r in dv]==[r['id'] for r in norm]
 assert len({r['id'] for r in tr+dv})==582 and all(set(r)=={'id','de'} for r in norm)
 return tr,[{k:r[k] for k in ('id','de')} for r in dv],norm
# Family, subset, seed, prefitting and evaluation.
cases={
'M1':[('nllb',100,42,'standard',True)],
'M2':[('nllb',x,42,'standard',False) for x in (10,25)],
'M3':[('nllb',x,42,'standard',False) for x in (50,75)],
'M4':[('nllb',100,s,'standard',False) for s in (7,123)],
'M5':[('opus',x,42,'standard',x==100) for x in (100,10,25,50,75)],
'M6':[('opus',100,42,k,False) for k in ('letters','replay')]+[('opus',100,s,'standard',False) for s in (7,123)]}
def name(m,p,s,pre,primary):return f'{m}-{p}-{s}-{pre}'
def extend_marian(model, size):
    import torch
    for layer in (model.model.encoder, model.model.decoder):
        prior = layer.embed_positions
        extended = type(prior)(size, prior.embedding_dim)
        extended._init_weight()
        extended = extended.to(prior.weight)
        torch.testing.assert_close(extended.weight[:prior.num_embeddings], prior.weight, atol=1e-5, rtol=1e-5)
        layer.embed_positions = extended
    model.model.encoder.max_source_positions = size
    model.model.decoder.max_target_positions = size
    model.config.max_position_embeddings = size
def mt(case,folder,device='cuda',smoke=False):
 import torch,transformers as hf
 m,pct,seed,pre,primary=case
 begin=time.perf_counter()
 hf.set_seed(seed)
 if device=='cuda':torch.cuda.reset_peak_memory_stats()
 nllb=m=='nllb'
 d=Path('models')/m
 tok=hf.AutoTokenizer.from_pretrained(d,local_files_only=True,**(dict(src_lang='deu_Latn',tgt_lang='eng_Latn') if nllb else {}))
 tr,raw,norm=sources()
 chosen=subset(tr,pct,seed)
 if seed==42:
  assert dict(n=len(chosen),sha256=digest(chosen))==json.loads(Path('subsets.json').read_text())[str(pct)]
 stages=[]
 if pre!='standard':
  a=json.loads(Path('matched.json').read_text())[pre]
  pool={r['id']:r for r in (letters(D) if pre=='letters' else tr)}
  seq=[pool[i] for i in a['ids']]
  assert len(seq)==121 and digest(seq)==a['sha256']
  stages.append((pre,seq))
 stages.append(('meyer',chosen))
 if smoke:raw=raw[:1];norm=norm[:1]
 def encode(row):
  x=tok(row['de'],text_target=row['en'],verbose=False)
  assert max(len(x.input_ids),len(x.labels))<=2048
  if nllb:assert x.input_ids[0]==tok.convert_tokens_to_ids('deu_Latn') and x.labels[0]==tok.convert_tokens_to_ids('eng_Latn')
  return x.input_ids,x.labels
 encoded=[(k,[encode(r) for r in rows]) for k,rows in stages]
 model=hf.AutoModelForSeq2SeqLM.from_pretrained(d,dtype=torch.float32,local_files_only=True,trust_remote_code=False)
 if nllb:
  assert model.config.model_type=='m2m_100'
  # M2M100 regenerates sinusoidal positions automatically. Verify the original prefix.
  for layer in (model.model.encoder,model.model.decoder):
   pos=layer.embed_positions
   old=pos.weights.clone()
   pos.make_weights(2052,pos.embedding_dim,pos.padding_idx)
   torch.testing.assert_close(old,pos.weights[:len(old)])
  model.config.max_position_embeddings=2048
 else:extend_marian(model,2048)
 model.to(device)
 lr=1e-4 if nllb else 1e-5
 tags=['q_proj','k_proj','v_proj','out_proj','fc1','fc2']
 if nllb:
  from peft import get_peft_model,LoraConfig
  model=get_peft_model(model,LoraConfig(task_type='SEQ_2_SEQ_LM',r=16,lora_alpha=32,lora_dropout=.05,target_modules=tags))
 info=dict(case=case,trainable=sum(x.numel() for x in model.parameters() if x.requires_grad),lr=lr,subset=digest(chosen),mode='LoRA16' if nllb else 'full',device=device,smoke=smoke)
 save(folder/'config.json',info)
 def tens(x):return torch.tensor([x],device=device)
 def timing():return time.perf_counter()-begin
 @torch.inference_mode()
 def predict(label,rows):
  model.eval()
  started=timing()
  opts=dict(do_sample=False,num_beams=1,max_new_tokens=5 if smoke else 896)
  if nllb:opts.update(forced_bos_token_id=tok.convert_tokens_to_ids('eng_Latn'))
  with (folder/(label+'.csv')).open('x',newline='') as f:
   writer=csv.writer(f);writer.writerow(['id','prediction','hit_limit','empty_part','input_tokens','generated_tokens','seconds'])
   for j,r in enumerate(rows):
    x=tens(tok(r['de'],verbose=False).input_ids);assert x.shape[1]<=2048
    t0=timing()
    ids=model.generate(input_ids=x,attention_mask=torch.ones_like(x),**opts)[0,1:].tolist()
    pred=tok.decode(ids,skip_special_tokens=True)
    writer.writerow([r['id'],pred,len(ids)>=opts['max_new_tokens'],not pred.strip(),x.shape[1],len(ids),timing()-t0])
    if j%10==0:f.flush();print('STEP',folder.name,label,j,flush=True)
  info[label+'_seconds']=timing()-started
 if primary:predict('base',raw)
 with (folder/'loss.csv').open('x',newline='') as f:
  w=csv.writer(f);w.writerow(['stage','step','loss','input','target','norm'])
  for stage,pairs in encoded:
   # Reset RNG and AdamW before Meyer in both auxiliary arms and standard control.
   hf.set_seed(seed)
   random.Random(seed).shuffle(pairs)
   opt=torch.optim.AdamW((p for p in model.parameters() if p.requires_grad),lr=lr)
   model.train()
   start=timing()
   for step,(x,y) in enumerate(pairs):
    opt.zero_grad(set_to_none=True)
    loss=model(input_ids=tens(x),attention_mask=tens([1]*len(x)),labels=tens(y)).loss
    assert torch.isfinite(loss)
    loss.backward()
    normval=torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
    opt.step()
    w.writerow([stage,step,loss.item(),len(x),len(y),normval.item()])
    if step%50==0:f.flush();print('STEP',folder.name,stage,step,flush=True)
    if smoke:break
   del opt
   info[stage+'_seconds']=timing()-start
 if not smoke:
  model.save_pretrained(folder/'fit',safe_serialization=True)
  tok.save_pretrained(folder/'fit')
 predict('tuned',raw)
 if primary:predict('tuned_norm',norm)
 info['seconds']=timing()
 info['peak_bytes']=torch.cuda.max_memory_allocated() if device=='cuda' else 0
 save(folder/'config.json',info)
def direct(key,folder):
 import torch,transformers as hf
 import c1
 hf.set_seed(42)
 tr,raw,norm=sources()
 ismt=key=='nllb'
 d=Path('models')/key if key!='q4' else next(Path('hub/models--Qwen--Qwen3-4B/snapshots').iterdir())
 tok=hf.AutoTokenizer.from_pretrained(d,local_files_only=True,**(dict(src_lang='deu_Latn') if ismt else {}))
 opts={} if ismt else dict(quantization_config=hf.BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',bnb_4bit_compute_dtype=torch.float16))
 cls=hf.AutoModelForSeq2SeqLM if ismt else hf.AutoModelForCausalLM
 model=cls.from_pretrained(d,local_files_only=True,trust_remote_code=False,dtype=torch.float16,device_map={'':0},attn_implementation='sdpa',**opts).eval()
 for tag,rows in [('base',raw)]+([('base_norm',norm)] if key in ['q4','nllb'] else []):
  with (folder/(tag+'.csv')).open('x',newline='') as f:
   for j,r in enumerate(rows):
    v=dict(id=r['id'],**c1.translate('nllb' if ismt else 'qwen'+key[1:],tok,model,r['de']))
    if not j:writer=csv.DictWriter(f,fieldnames=v);writer.writeheader()
    writer.writerow(v);f.flush()
    if j%10==0:print('STEP',folder.name,tag,j,flush=True)
def main(job):
 import torch,transformers as hf
 out=Path('result')
 assert torch.cuda.device_count()==1 and 'H100' in torch.cuda.get_device_name()
 save(out/'environment.json',dict(torch=torch.__version__,cuda=torch.version.cuda,gpu=torch.cuda.get_device_name(),transformers=hf.__version__,python=platform.python_version(),job=job))
 for c in cases.get(job,[{'M7':'nllb'}.get(job,job.lower())]):
  tag=name(*c) if isinstance(c,tuple) else 'direct-'+c
  folder=out/tag;folder.mkdir()
  start=time.time()
  try:
   if isinstance(c,tuple):mt(c,folder)
   else:direct(c,folder)
  except Exception:
   (folder/'error.txt').write_text(traceback.format_exc());raise
  finally:
   save(folder/'time.json',dict(start=start,finish=time.time()))
   (folder/'SHA256SUMS').write_text(''.join(f'{sha(f)}  {f.relative_to(folder)}\n' for f in sorted(folder.rglob('*')) if f.is_file()))
  gc.collect();torch.cuda.empty_cache()
  print('STEP',tag,'complete',flush=True)
if __name__=='__main__':main(sys.argv[1])

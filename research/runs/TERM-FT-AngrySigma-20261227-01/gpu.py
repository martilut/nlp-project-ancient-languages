"""Independent GPU replication of the frozen CPU specification."""
from freeze import *
from pilot import note as timestamp
def note(tag,arm,phase,*args):
 print("STEP",tag,arm,phase,*args,flush=True)
 timestamp(arm,phase,*args)
def scoreprep():
 import torch,transformers as hf
 torch.set_num_threads(3)
 torch.set_num_interop_threads(1)
 assert torch.get_num_threads()==3 and torch.cuda.is_available() and torch.cuda.device_count()==1
 assert 'H100' in torch.cuda.get_device_name()
 torch.backends.cuda.matmul.allow_tf32=False
 torch.backends.cudnn.allow_tf32=False
 torch.set_float32_matmul_precision('highest')
 torch.backends.cuda.enable_flash_sdp(False)
 torch.backends.cuda.enable_mem_efficient_sdp(False)
 torch.backends.cuda.enable_cudnn_sdp(False)
 torch.use_deterministic_algorithms(True)
 hf.set_seed(42)
 return torch,hf
def load_model(d,torch,hf):
 hf.set_seed(42)
 m=hf.AutoModelForSeq2SeqLM.from_pretrained(d,dtype=torch.float32,local_files_only=True,use_safetensors=True)
 assert m.config.model_type=='marian'
 assert len({p.weight.data_ptr() for p in (m.model.shared,m.lm_head,m.model.encoder.embed_tokens,m.model.decoder.embed_tokens)})==1
 for layer in (m.model.encoder,m.model.decoder):
  prior=layer.embed_positions
  pos=type(prior)(2048,prior.embedding_dim)
  pos._init_weight()
  pos=pos.to(prior.weight)
  torch.testing.assert_close(pos.weight[:prior.num_embeddings],prior.weight,atol=1e-5,rtol=1e-5)
  layer.embed_positions=pos
 m.model.encoder.max_source_positions=2048
 m.model.decoder.max_target_positions=2048
 m.config.max_position_embeddings=2048
 assert sum(p.numel() for p in m.parameters() if p.requires_grad)==73886208
 return m
def generate(m,tok,x,torch,cap):
 m.eval()
 with torch.inference_mode():
  t=torch.tensor([x],device=next(m.parameters()).device)
  result=m.generate(input_ids=t,attention_mask=torch.ones_like(t),max_new_tokens=cap,num_beams=1,do_sample=False)[0,1:].tolist()
  return tok.decode(result,skip_special_tokens=True),len(result)
def main():
 inp,out,d=map(Path,sys.argv[1:])
 assert __debug__ and sha(d/'model.safetensors')=='406799a8255d51d5597e8ccbf2d31423ff9ef70240f452e6081a0070d2184e6e'
 tr=train(inp)
 plan=json.loads((out/'design.json').read_text())
 assert plan['oberhau']==json.loads(json.dumps(match(tr,'oberhau'),ensure_ascii=False))
 dv=dev(inp)
 assert len(dv)==98==len(set(r['id'] for r in dv)) and len({r['chapter'] for r in dv})==7
 assert not set(r['id'] for r in tr)&set(r['id'] for r in dv)
 assert not set(r['chapter'] for r in tr)&set(r['chapter'] for r in dv)
 xplan={r['id']:r for r in tr}
 arms=plan['oberhau']['ids']
 torch,hf=scoreprep()
 tok=hf.AutoTokenizer.from_pretrained(d,local_files_only=True)
 def encode(r):
  z=tok(r['de'],text_target=r['en'],verbose=False)
  assert max(len(z.input_ids),len(z.labels))<=2048
  return z.input_ids,z.labels
 pairs={r['id']:encode(r) for r in tr}
 devx=[tok(r['de'],verbose=False).input_ids for r in dv]
 assert max(map(len,devx))<=2048

 lock=json.loads((Path(__file__).parent/'frozen.json').read_text())
 assert lock==freeze(inp,d,out/'design.json',dict(files=lock['files'],ids=[r['id'] for r in dv],sha=lock['dev'],max_source=846))
 folder=out/'trio'
 folder.mkdir()
 save(folder/'device.json',dict(name=torch.cuda.get_device_name(),torch=torch.__version__,cuda=torch.version.cuda,hf=hf.__version__,tf32=torch.backends.cuda.matmul.allow_tf32))
 model=load_model(d,torch,hf)
 model.to('cuda')
 assert len({p.weight.data_ptr() for p in (model.model.shared,model.lm_head,model.model.encoder.embed_tokens,model.model.decoder.embed_tokens)})==1
 assert all(p.dtype==torch.float32 for p in model.parameters())
 generate(model,tok,next(iter(pairs.values()))[0],torch,4)
 t0=elapsed()
 smoke,n=generate(model,tok,next(iter(pairs.values()))[0],torch,20)
 assert n and smoke
 secpt=(elapsed()-t0)/n
 expected=sum(len(tok(r['en'],verbose=False).input_ids) for r in dv)
 check_time(elapsed(),3*expected*3.5*secpt+1368*0.15)
 del model
 clock=[]
 for i,arm in enumerate(['full','excluded','matched']):
  if i:check_time(elapsed(),max(clock)*(3-i)*1.25)
  begin=elapsed()
  model=load_model(d,torch,hf).to('cuda')
  assert all(p.dtype==torch.float32 for p in model.parameters())
  assert len({p.weight.data_ptr() for p in (model.model.shared,model.lm_head,model.model.encoder.embed_tokens,model.model.decoder.embed_tokens)})==1
  order=arms[arm].copy()
  random.Random(42).shuffle(order)
  assert digest(order)==lock["order"][arm]
  save(folder/(arm+'-order.json'),order)
  hf.set_seed(42)
  model.train()
  opt=torch.optim.AdamW((p for p in model.parameters() if p.requires_grad),lr=1e-5)
  def tensor(x):return torch.tensor([x],device="cuda")
  with (folder/(arm+'-loss.csv')).open('x',newline='') as stream:
   w=csv.writer(stream)
   w.writerow(['step','id','loss','input','target','norm','seconds'])
   stage=elapsed()
   for j,idx in enumerate(order):
    x,y=pairs[idx]
    t0=elapsed()
    opt.zero_grad(set_to_none=True)
    loss=model(input_ids=tensor(x),attention_mask=tensor([1]*len(x)),labels=tensor(y)).loss
    assert torch.isfinite(loss)
    loss.backward()
    norm=torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
    opt.step()
    w.writerow([j,idx,loss.item(),len(x),len(y),norm.item(),elapsed()-t0])
    if (j+1)%25==0 or j+1==len(order) or j==0:
     stream.flush();note('TERMFT',arm,'fit',j+1,round((elapsed()-stage)/(j+1),3))
    if not i and j==24:
     projected=elapsed()+(1368-25)*2*(elapsed()-stage)/25+3*expected*3.5*secpt
     note('TERMFT','updated projection',projected)
     check_time(projected)
    check_time(elapsed())
  del opt
  model.zero_grad(set_to_none=True)
  from safetensors.torch import save_file
  assert all(torch.isfinite(p).all() for p in model.parameters())
  save_file({k:p.detach().cpu() for k,p in model.named_parameters()},folder/(arm+'.safetensors'))
  note('TERMFT',arm,'fit done' ,elapsed()-begin)
  with (folder/(arm+'.jsonl')).open('x') as stream:
   for j,(r,x) in enumerate(zip(dv,devx,strict=True)):
    t0=elapsed()
    pred,n=generate(model,tok,x,torch,896)
    print(json.dumps(dict(id=r['id'],prediction=pred,generated=n,cap=n>=896,empty=not pred.strip(),seconds=elapsed()-t0)),file=stream,flush=True)
    if j%10==0:note('TERMFT',arm,'predict',j)
    check_time(elapsed())
  clock.append(elapsed()-begin)
  note('TERMFT',arm,'finished',clock[-1],resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
  del model
  gc.collect()
 save(folder/'ledger.json',dict(peak_gpu=torch.cuda.max_memory_allocated(),arms=clock,elapsed=elapsed(),wall=time.time(),cpu=time.process_time(),peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss))
if __name__=='__main__':
 assert __debug__ and os.environ['CUBLAS_WORKSPACE_CONFIG']==':4096:8'
 main()

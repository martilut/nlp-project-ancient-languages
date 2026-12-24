import os,subprocess,sys,torch,json,time
from pathlib import Path
assert torch.cuda.is_available()
print(torch.cuda.get_device_name(),torch.__version__,flush=True)
models={
'F3':['--family','bilingual','--model','Helsinki-NLP/opus-mt-de-en','--revision','1a922f3b32a8e809e17a47d4b32142d8105924e5','--lr','0.00001','--dtype','float32','--marian-positions','2048'],
'F1':['--family','llm','--model','Qwen/Qwen3-4B','--revision','1cfa9a7208912126459214e8b04321603b3df60c','--lr','0.00005']}
for name in sys.argv[1:] or models:
 folder=Path('data/local/fits')/name
 if folder.exists():
  print('Already exists',name,flush=True)
  continue
 print(name,time.ctime(),flush=True)
 result=subprocess.run([sys.executable,'-u','-m','translation.fit','--device','cuda','--tokens','896','--epochs','1','--run',name,*models[name]],timeout=14400)
 if result.returncode==0:
  print((folder/'metrics.json').read_text(),flush=True)
 else:
  print('Failed',name,result.returncode,flush=True)

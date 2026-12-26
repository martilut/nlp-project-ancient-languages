"""Fit five 16k byte BPEs on screened documents. Split rate uses isolated space-prefixed German words."""
import hashlib,sys,json,collections,time,re,unicodedata
from pathlib import Path
import numpy as np
from tokenizers import Tokenizer,models,pre_tokenizers,decoders,trainers,__version__
def readrows(path):
 assert hashlib.sha256(path.read_bytes()).hexdigest()=='f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72'
 data=list(map(json.loads,path.open()))
 assert len(data)==len(set(r['id'] for r in data))==98
 return data
def units(cache,layer,docs):
 for doc in docs:
  record=json.loads((cache/(doc+'.json')).read_text())
  if layer=='mixed':
   key=['dipl','ling'][hashlib.sha256(('42:'+doc).encode()).digest()[0]%2]
  else:key=layer
  data=record[key]
  for i in range(0,len(data),512):yield ' '.join(data[i:i+512])
def model(path,key,docs):
 target=path/(key+'.tok.json')
 if target.exists():return Tokenizer.from_file(str(target))
 t=Tokenizer(models.BPE())
 t.pre_tokenizer=pre_tokenizers.ByteLevel(add_prefix_space=False)
 t.decoder=decoders.ByteLevel()
 trainer=trainers.BpeTrainer(vocab_size=16000,min_frequency=2,initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),show_progress=False)
 t.train_from_iterator(units(path,key,docs),trainer=trainer)
 assert t.get_vocab_size()==16000
 t.save(str(target));return t
def words(s):
 w=''
 for c in s:
  if c.isalpha() or (w and unicodedata.category(c).startswith('M')):w+=c
  elif w:yield ' '+w;w=''
 if w:yield ' '+w
def main(cache,meyer):
 rows=readrows(meyer)
 st=json.loads((cache/'boundaries.json').read_text())
 docs=sorted(st['documents'])
 assert len(docs)==189 and 'F310' not in docs
 groups=sorted(set(r['chapter'] for r in rows));assert len(groups)==7
 bs=np.random.default_rng(42).multinomial(7,np.ones(7)/7,size=10000)
 summary=dict(tokenizers=__version__,boundaries=st['aggregate'],mix_ling_docs=sum(hashlib.sha256(('42:'+d).encode()).digest()[0]%2 for d in docs),conditions={})
 base=None
 for key in ('dipl','ling','ascii','mixed','union'):
  begin=time.monotonic();tok=model(cache,key,docs)
  g=np.zeros((7,6),int)
  for r in rows:
   text=r['de'];ids=tok.encode(text).ids
   assert tok.decode(ids)==text
   ns=[len(tok.encode(w).ids) for w in words(text)]
   g[groups.index(r['chapter'])]+=[len(ids),len(text.encode()),len(ns),sum(ns),sum(i>1 for i in ns),sum(len(tok.encode(t).ids) for t in re.findall(r'[^\w\s]+',text))]
  if base is None:base=g
  def measure(v):
   n,byte,word,total,split,punct=v.T
   return np.stack([1000*n/byte,total/word,100*split/word],axis=-1)
  a=g.sum(0)
  deltas=measure(bs@g)-measure(bs@base)
  entry=dict(tokens=int(a[0]),words=int(a[2]),isolated_punctuation_tokens=int(a[5]),values=measure(a).tolist(),delta_from_dipl=(measure(a)-measure(base.sum(0))).tolist(),delta_chapter95=np.percentile(deltas,[2.5,97.5],axis=0).T.tolist(),per_chapter=dict(zip(groups,g.tolist())),seconds=time.monotonic()-begin,model_sha256=hashlib.sha256((cache/(key+'.tok.json')).read_bytes()).hexdigest())
  print(key,entry['tokens'],entry['values'],entry['seconds'],flush=True)
  summary['conditions'][key]=entry
 summary['columns']=['tokens per 1000 bytes','subwords per isolated word','split percent']
 summary['chapter_columns']=['source tokens','bytes','words','isolated word tokens','split words','isolated punctuation tokens']
 (cache/'results.json').write_text(json.dumps(summary,indent=2)+'\n')
if __name__=='__main__':main(*map(Path,sys.argv[1:]))

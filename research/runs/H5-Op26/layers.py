"""ReF 1.0.2 layer audit. Private caches and derived text stay under OUT."""
import sys,html,hashlib,tarfile,re,collections,json,csv,unicodedata,time
from pathlib import Path
from xml.sax.saxutils import unescape
def fields(s,layer,key):
 return [unescape(x,{'&quot;':'"','&apos;':"'"}) for x in re.findall(r'<tok_'+layer+r'\b[^>]*?\b'+key+r'="([^"]*)"',s)]
def boundaries(v):
 b=set();i=0
 for a in v[:-1]:
  i+=len(a);b.add(i)
 return b
def changed(a,b):
 if not a or not b:return 'missing'
 if ''.join(a)!=''.join(b):return 'content'
 x,y=boundaries(a),boundaries(b)
 if x==y:return 'unchanged'
 if x<y:return 'split'
 if y<x:return 'join'
 return 'recut'
def union(a,b):
 s=''.join(a)
 if not a or not b or s!=''.join(b):return a
 bounds=sorted({0,len(s)}|boundaries(a)|boundaries(b))
 return [s[x:y] for x,y in zip(bounds,bounds[1:])]
def main(f,out):
 t=time.monotonic()
 with f.open('rb') as src:assert hashlib.file_digest(src,'sha256').hexdigest()=='288a478d02de5796d14faa0b669879dc6bf67c47e2d7ee261815e15120b99f0e'
 out.mkdir(exist_ok=True,parents=True)
 stats={};count=collections.Counter()
 with tarfile.open(f,'r|gz') as arc:
  for obj in arc:
   p=Path(obj.name);key=p.stem
   if p.suffix!='.xml' or p.parent.name not in ('ref-mlu','ref-rub') or key=='F310':continue
   assert key not in stats
   raw=arc.extractfile(obj).read().decode()
   c=collections.Counter()
   data={name:[] for name in ('dipl','ling','ascii','union')}
   for block in re.findall(r'<token\b[^>]*>(.*?)</token>',raw,re.S):
    a=fields(block,'dipl','utf');b=fields(block,'anno','utf');z=fields(block,'anno','ascii')
    k=changed(a,b)
    punctuation=any(unicodedata.category(x)[0]=='P' for x in ''.join(a+b))
    c[k]+=1;c['tokens']+=1
    if punctuation:c['punct_'+k]+=1
    if len(b)!=len(z):c['ascii_mismatch']+=1
    if b!=z:c['ascii_changed']+=1
    for name,v in zip(data,(a,b,z,union(a,b))):data[name].extend(v)
   for name,v in data.items():c['units_'+name]=len(v)
   assert c['tokens']==raw.count('<token '),(key,c['tokens'],raw.count('<token '))
   assert c['units_dipl']==raw.count('<tok_dipl ') and c['units_ling']==raw.count('<tok_anno '),key
   assert not c['ascii_mismatch'],key
   (out/(key+'.json')).write_text(json.dumps(data,ensure_ascii=False))
   stats[key]=dict(c);count.update(c)
   if len(stats)%20==0:print(len(stats),key,flush=True)
 assert len(stats)==189 and count['units_dipl']==3212354
 (out/'boundaries.json').write_text(json.dumps(dict(documents=stats,aggregate=dict(count)),indent=2))
 print(count,'seconds',time.monotonic()-t)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))

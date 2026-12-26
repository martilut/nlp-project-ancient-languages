"""Private post-hoc 4B vs 8B side-expression audit. Keep all examples and keys private."""
from pathlib import Path
import json,sys,random
from relations import slots
from inputs import dev
from evaluation.translation_metrics import read
from sacrebleu.metrics import CHRF
d=Path(sys.argv[1]);out=Path(sys.argv[2])
dv=dev(d)
refs={r['id']:r for r in dv}
q4,q8=[read(Path(p),refs) for p in sys.argv[3:5]]
def sides(s):return {e for e in slots(s) if e[0]=='side'}
result=[];a=b=both=failed=0
metric=CHRF()
for r in dv:
 i=r['id'];gold=sides(r['en'])
 x,y=[m[i]['prediction'] for m in [q4,q8]]
 h,j=[sides(v)&gold for v in [x,y]]
 if h==j:continue
 a+=len(h-j);b+=len(j-h)
 g=metric.sentence_score(y,[r['en']]).score-metric.sentence_score(x,[r['en']]).score
 lex=1 if len(j)>len(h) else -1 if len(j)<len(h) else 0
 if lex*g<0:both+=1
 result.append((i,x,y,lex,g,len(h-j),len(j-h)))
print('different sets, only4, only8, opposing score and hit count',len(result),a,b,both)
if len(result)>30:raise ValueError
rng=random.SystemRandom();rng.shuffle(result)
out.mkdir(parents=True,exist_ok=True)
with (out/'items.jsonl').open('x') as source,(out/'answer-key.jsonl').open('x') as keys:
 for k,(i,x,y,lex,delta,s,t) in enumerate(result,1):
  sw=rng.randrange(2)
  source.write(json.dumps(dict(item=k,source=refs[i]['de'],A=y if sw else x,B=x if sw else y),ensure_ascii=False)+'\n')
  keys.write(json.dumps(dict(item=k,id=i,larger='A' if sw else 'B',diff=delta,lex=lex,only4=s,only8=t))+'\n')

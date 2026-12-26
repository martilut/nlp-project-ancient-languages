"""One standalone chart, U.S. English labels and actual numeric data in embedded titles."""
import sys,json
from pathlib import Path
src=json.load(open(sys.argv[1]))
s=src['conditions']
parts=['''<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="450" viewBox="0 0 1040 450" role="img" aria-labelledby="heading descr">
<title id="heading">Meyer development learning curves</title>
<desc id="descr">Qwen leads on absolute score at all five sizes. OPUS gains more at ten percent. Qwen and OPUS each gain about 19 points with all training data.</desc>
<rect width="1040" height="450" fill="#FCFAF4" rx="14"/>
<style>text{font-family:DejaVu Sans,sans-serif;fill:#17383b;font-size:14px}.major{font-weight:bold;font-size:21px}.note{font-size:13px}.axis{fill:#4d5e60;font-size:13px}path,line{fill:none;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}</style>''']
def label(x,y,t,k='',a='start'):parts.append(f'<text x="{x}" y="{y}" class="{k}" text-anchor="{a}">{t}</text>')
ms=[('orig','Qwen3-4B','#046b62',''),('opus','OPUS-MT','#bc4b13','10 5'),('nllb','NLLB-600M','#5356a1','3 5')]
def mark(i,x,y,c):
 if i==0:return f'<circle cx="{x}" cy="{y}" r="5.3" fill="{c}"/>'
 if i==1:return f'<rect x="{x-5}" y="{y-5}" width="10" height="10" fill="{c}"/>'
 return f'<polygon points="{x},{y-6} {x-6},{y+5} {x+6},{y+5}" fill="{c}"/>'
label(32,37,'Training pairs · Meyer 1570', 'major')
for i,(m,n,c,dash) in enumerate(ms):
 x=478+i*177
 parts.append(f'<line x1="{x}" x2="{x+34}" y1="31" y2="31" stroke="{c}" stroke-dasharray="{dash or "none"}"/>'+mark(i,x+17,31,c))
 label(x+45,36,n)
for j,(lo,hi,step,title) in enumerate([(30,70,10,'Absolute chrF'),(0,20,5,'Gain over each base')]):
 x0=68+508*j
 X=lambda v: x0+(v-10)/90*400
 Y=lambda v: 334-222*(v-lo)/(hi-lo)
 label(x0,86,title,'major')
 for v in range(lo,hi+1,step):
  y=Y(v)
  parts.append(f'<line style="stroke-width:1" x1="{x0}" y1="{y}" x2="{x0+400}" y2="{y}" stroke="#cdd7cf"/>')
  label(x0-13,y+4,v,'axis','end')
 for p,v in [(10,48),(25,121),(50,242),(75,363),(100,484)]:label(X(p),359,v,'axis','middle')
 for i,(m,n,c,dash) in enumerate(ms):
  vs=[(p, s[m+'-'+str(p)]['chrF']-j*s[m+'-control']['chrF']) for p in (10,25,50,75,100)]
  pts=' L '.join(f'{X(p):.1f} {Y(v):.1f}' for p,v in vs)
  parts.append(f'<path d="M {pts}" stroke="{c}" stroke-dasharray="{dash or "none"}"/>')
  for p,v in vs:
   x,y=round(X(p),1),round(Y(v),1)
   parts.append(f'<g><title>{n}, {p}% · {v:.2f} chrF</title>'+mark(i,x,y,c)+'</g>')
 label(x0+200,386,'Training pairs','axis','middle')
label(32,427,'98 development passages   /   Garber only   /   seed 42   /   each fit starts from its own base   /   intervals in the accompanying table','note')
Path(sys.argv[2]).write_text('\n'.join(parts+['</svg>'])+'\n')

"""Conservative triage rules. Flags require human confirmation."""
import re
from collections import Counter


def tokens(s):
    return re.findall(r'[^\W_]+',s.casefold())


def flags(source,prediction):
    src,tgt=tokens(source),tokens(prediction)
    if not tgt:
        return ['empty']
    out=[]
    if len(tgt)<.4*len(src):
        out.append('short')
    if len(tgt)>2*len(src):
        out.append('long')
    grams=Counter(zip(tgt,tgt[1:],tgt[2:],tgt[3:]))
    if max(grams.values(),default=0)>=4:
        out.append('repetition')
    if len(tgt)>=10 and sum((Counter(src)&Counter(tgt)).values())/len(tgt)>.65:
        out.append('copy')
    if sum(t in {'der','die','das','und','vnd','dem','den','mit','auf','du','zu','er','sein'}
           for t in tgt)>=max(5,.12*len(tgt)):
        out.append('possible_german')
    return out

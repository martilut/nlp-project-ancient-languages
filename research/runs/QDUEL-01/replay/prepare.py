"""Private training-only memory. Save reproducible source-side views and masks."""
import collections
import hashlib
import json
import re
import unicodedata
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix

BASE = Path(__file__).resolve().parent
OUT = BASE/'views'
WEAPONS = {'Sword':'longsword', 'Rapier':'rapier', 'Dusack':'dusack'}
LEX = {
    'oberhauw':'high cut','underhauw':'low cut','mittelhauw':'middle cut','zornhauw':'wrath cut',
    'lange schneid':'long edge','langen schneide':'long edge',
    'kurtze schneid':'short edge','kurtzen schneid':'short edge',
    'kurtze schneide':'short edge','kurtzen schneide':'short edge',
    'pflug':'plow','schwech':'weak','blöß':'opening','stich':'thrust',
    'schneid':'edge','klingen':'blade','schwerdt':'sword','dusacken':'dusack',
    'wehr':'weapon','häuw':'cuts','hauw':'cut','hauwen':'cut','haue':'cut','hauwe':'cut',
    'lincken':'left','rechten':'right','gesicht':'face','kopff':'head','leib':'body',
    'brust':'chest','arm':'arm','fuß':'foot','halß':'neck'}
EMPHASIS = set(LEX.values()) | set('hands hand feet arms blades thrusts edges openings shoulder elbow knee leg'.split())
PATTERN = re.compile(r'(?<!\w)(?:'+'|'.join(map(re.escape,sorted(EMPHASIS,key=lambda s:(-len(s),s))))+r')(?!\w)',re.I)


def words(s):
    return re.findall(r'[^\W_]+',unicodedata.normalize('NFC',s).casefold())


def grams(seq,k):
    return set(zip(*(seq[j:] for j in range(k))))


def weapon(r):
    return WEAPONS[r['chapter'].split('_')[0]]


def data(rows):
    return [dict(id=r['id'],de=r['de'],weapon=weapon(r)) for r in rows]


def features(seq):
    # Source only. Word n-grams + character shingles capture spelling variants.
    s=' '.join(seq)
    return collections.Counter(['w'+str(k)+' '+' '.join(x) for k in (1,2,3) for x in sorted(grams(seq,k))]
                               + ['c'+s[i:i+4] for i in range(len(s)-3)])


def similarity(ws,n):
    df=collections.Counter()
    for seq in ws[:n]:
        df.update(features(seq).keys())
    vocab={k:i for i,k in enumerate(sorted(df))}
    idf=np.log((n+1)/(np.array([df[k] for k in vocab])+1))+1
    ii=[]; jj=[]; vv=[]
    for i,seq in enumerate(ws):
        for k,count in features(seq).items():
            if k in vocab:
                ii.append(i); jj.append(vocab[k]); vv.append(0.45 if k[0]=='c' else 1.)
    a=csr_matrix((vv,(ii,jj)),shape=(len(ws),len(vocab))).multiply(idf)
    a=a.multiply(1/np.maximum(np.sqrt(a.multiply(a).sum(axis=1)),1e-12)).tocsr()
    return (a@a[:n].T).toarray()


def build(train,queries):
    n=len(train)
    ws=[words(q['de']) for q in queries]
    sim=similarity(ws,n)
    g2=[grams(w,2) for w in ws]
    g3=[grams(w,3) for w in ws]
    g4=[grams(w,4) for w in ws]
    g8=[grams(w,8) for w in ws]
    index=collections.defaultdict(set)
    for j in range(n):
        for g in g4[j]:
            index[g].add(j)
    de=[' '+' '.join(w)+' ' for w in ws]
    en=[' '+' '.join(words(t['en']))+' ' for t in train]
    terms={}
    for s,t in LEX.items():
        src={j for j in range(n) if ' '+s.casefold()+' ' in de[j]}
        both={j for j in src if ' '+t+' ' in en[j]}
        terms[s]=(src,both)
    evidence=[dict(de=s,en=LEX[s],n=len(a),both=len(b)) for s,(a,b) in terms.items()]
    cost=[len(t['de'].split())+len(t['en'].split()) for t in train]
    views=[]
    for i,q in enumerate(queries):
        ban={i} if i<n else set()
        for j in set().union(*(index[g] for g in g4[i])):
            if (g8[i]&g8[j] or len(g4[i]&g4[j])>=.55*min(len(g4[i]),len(g4[j]))):
                ban.add(j)
        # Exclude very close paraphrases or spelling-only variations too.
        ban.update(np.flatnonzero(sim[i]>=.80).tolist())
        hints={}
        covered=set()
        for s,(a,b) in terms.items():
            src=a-ban
            if (' '+s.casefold()+' ' in de[i] and len(src)>=4 and len(b-ban)>=.90*len(src)
                    and LEX[s] not in hints.values() and s not in covered):
                hints[s]=LEX[s]
                covered.update(s.split())
            if len(hints)==8: break
        chosen=[]
        budget=160
        for j in sorted(range(n),key=lambda j:(-sim[i,j],train[j]['id'])):
            if sim[i,j]<.035: break
            if (j in ban or weapon(train[j])!=q['weapon'] or cost[j]>budget
                    or any(sim[j,k]>=.70 for k in chosen)):
                continue
            # Require local phrase support or a shared fencing term.
            if not (g3[i]&g3[j] or len(g2[i]&g2[j])>=2 or any(
                    ' '+s.casefold()+' ' in de[j] for s in hints
                    if hints[s] not in {'left','right','arm','body','foot','face','head'})):
                continue
            chosen.append(j)
            budget-=cost[j]
            if len(chosen)==2: break
        views.append(dict(**q,glossary=hints,examples=[train[j]['id'] for j in chosen],
                          excluded=sorted(train[j]['id'] for j in ban)))
    return views,evidence


def render(row,mode,memory):
    if mode=='04': return ''
    lines=['Weapon: '+row['weapon']+'.']
    if row['glossary']:
        lines.append('Possible translations where appropriate: '+', '.join(
            k+' = '+v for k,v in row['glossary'].items())+'.')
    if mode=='03' and row['examples']:
        lines.append('Related training examples for terminology only. Do not translate or repeat them.')
        for key in row['examples']:
            source=memory[key]
            lines.extend(['Example German: '+source['de'],'Example English: '+source['en']])
    return '\n'.join(lines)+'\n'


def save(path,rows):
    path.write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))


def generate(out,train,dev):
    out.mkdir(exist_ok=False)
    views,evidence=build(train,data(train)+data(dev))
    memory={t['id']:t for t in train}
    save(out/'memory.jsonl',[{k:t[k] for k in ('id','de','en','chapter')} for t in train])
    save(out/'glossary.jsonl',evidence)
    save(out/'weights.jsonl',[dict(id=t['id'],spans=[m.span() for m in PATTERN.finditer(t['en'])]) for t in train])
    length_order=sorted(train,key=lambda r:(len(words(r['de'])),r['id']))
    save(out/'curriculum.jsonl',[dict(id=t['id'],source_words=len(words(t['de']))) for t in length_order])
    stats={}
    for label,rows in [('train',views[:len(train)]),('dev',views[len(train):])]:
        save(out/(label+'.jsonl'),rows)
        stats[label]=dict(n=len(rows),with_terms=sum(bool(r['glossary']) for r in rows),
            with_memory=sum(bool(r['examples']) for r in rows),examples=sum(len(r['examples']) for r in rows),
            glossary_hints=sum(len(r['glossary']) for r in rows),
            max_context_words=max(len(render(r,'03',memory).split()) for r in rows))
    (out/'stats.json').write_text(json.dumps(stats,indent=2))
    print(stats)


if __name__=='__main__':
    from fit import inputs
    generate(OUT,*inputs())

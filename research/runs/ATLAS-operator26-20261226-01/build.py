"""Generate private offline concordance and redistributable statistical tables."""
import argparse, base64, csv, gzip, hashlib, json, re, unicodedata
from pathlib import Path
from collections import Counter, defaultdict

SHA = {'ref-core-train.jsonl':'f5d13da643ce94a574a521757e4ad886e0787f0d85acde238413d9d2a92050b9',
       'meyer-train.jsonl':'9dba1e0e085f51e9d2cd086a930dffa276508e58b11a7b27a1f7b6f2901d9d4d',
       'ref-sources.csv':'a0975d21cb940b262e885e909cf17bb7a73027f6e3813bd321f229d8b4aea432'}
QUERIES={'Ort':'ort','Sterck':'ster','Winden':'wind','Ochs':'ochs','Schiessen':'schie'}
def key(s):
    return unicodedata.normalize('NFC',s).lower().replace('ſ','s').replace('\u200d','')

def period(year):
    start = ((year-1)//50)*50+1
    return f'{start}–{start+49}'

def dateinfo(label):
    if re.fullmatch(r'\d{4}',label):
        return 'year',period(int(label))
    match=re.fullmatch(r'(\d{4})\s*[-/]\s*(\d{2}|\d{4})',label)
    if match:
        lo, hi=match.groups()
        hi = lo[:2]+hi if len(hi)==2 else hi
        if int(lo)<=int(hi) and period(int(lo))==period(int(hi)):
            return 'range',period(int(lo))
        return 'range','Unplaced'
    return 'complex','Unplaced'

def sources(data,meta):
    for f in (meta,data/'ref-core-train.jsonl',data/'meyer-train.jsonl'):
        if hashlib.sha256(f.read_bytes()).hexdigest()!=SHA[f.name]:
            raise ValueError(f'Unrecognized input {f.name}')
    with meta.open() as f:
        m={(r['id'],r['group']):r for r in csv.DictReader(f) if r['group'] in ('ref-mlu','ref-rub') and r['id']!='F310'}
    docs=[]
    with (data/'ref-core-train.jsonl').open() as f:
        for x in map(json.loads,f):
            a=m.pop((x['id'],x['layer']))
            docs.append(dict(id=x['id'],corpus='ReF',work=x['id'],loc=x['id'],title=a['title'],date=a['date'],
                             region=a['region'] or 'Unassigned',medium=a['medium'],layer=x['layer'],text=x['de'],units=x['units']))
    assert not m and len(docs)==189 and sum(d['units'] for d in docs)==3212354
    with (data/'meyer-train.jsonl').open() as f:
        for x in map(json.loads,f):
            docs.append(dict(id='M'+str(x['id']),corpus='Meyer',work='Meyer',loc=f"Row {x['id']} · PDF {x['pages']}",
                             title=x['chapter'],date='1570',region='Unassigned',medium='Druck',layer='Meyer',text=x['de']))
    assert len(docs)==len({d['id'] for d in docs})==673
    for d in docs:
        d['precision'],d['period']=dateinfo(d['date'])
    return docs

def token_classes(docs):
    chars=set().union(*(set(d['text']) for d in docs))
    assert max(map(ord,chars))<65536
    start=''.join(sorted(c for c in chars if c.isalnum()))
    more=''.join(sorted(c for c in chars if unicodedata.category(c).startswith('M')))+'\u200d'
    return f'[{start}][{start}{more}]*'

def build(data,meta,out):
    docs=sources(data,meta)
    pattern=token_classes(docs)
    token=re.compile(pattern)
    out.mkdir(mode=0o700,parents=True,exist_ok=False)
    totals, stats, exposure, profiles={},{},[],[]
    pilot=(out/'examples.csv').open('x')
    w=csv.writer(pilot,lineterminator='\n')
    w.writerow(['query','match','source','locator','title','date','region','start','stop','word_index','left','form','right'])
    for corpus in ['ReF','Meyer']:
        subset=[d for d in docs if d['corpus']==corpus]
        n=Counter()
        vocab,surfaces=set(),set()
        buckets=defaultdict(Counter)
        evidence=defaultdict(lambda:dict(contexts=set(),bywork=Counter(),bydoc=Counter(),neighbors=Counter()))
        for term in QUERIES:
            for mode in ('prefix','exact'):
                evidence[term,mode]
        for d in subset:
            text=d['text']
            pos=[m.span() for m in token.finditer(text)]
            raw=[text[s:e] for s,e in pos]
            keys=[key(s) for s in raw]
            d['n']=len(pos)
            surfaces.update(raw)
            vocab.update(keys)
            n['tokens']+=len(keys)
            n[d['precision']+'_rows']+=1
            if d['period']=='Unplaced':
                n['unplaced_rows']+=1
                n['unplaced_tokens']+=len(keys)
            bucket=buckets[d['period'],d['region'],d['medium']]
            bucket['tokens']+=len(keys)
            bucket['rows']+=1
            for term,stem in QUERIES.items():
                target=key(term)
                for j,k in enumerate(keys):
                    if not k.startswith(stem):
                        continue
                    left=max(j-6,0)
                    right=min(len(keys),j+7)
                    exact=k==target
                    if exact:
                        bucket[term]+=1
                    for match in (['prefix','exact'] if exact else ['prefix']):
                        x=evidence[term,match]
                        x['contexts'].add((j-left,tuple(keys[left:right])))
                        x['bywork'][d['work']]+=1
                        x['bydoc'][d['id']]+=1
                        x['neighbors'].update(set(keys[left:j]+keys[j+1:right]))
                    s,e=pos[j]
                    w.writerow([term,'exact' if exact else 'prefix_only',d['id'],d['loc'],d['title'],d['date'],d['region'],s,e,j,
                                text[pos[left][0]:s],text[s:e],text[e:pos[right-1][1]]])
        totals[corpus]=dict(n,rows=len(subset),keys=len(vocab),surfaces=len(surfaces))
        for (p,r,m),counter in sorted(buckets.items()):
            exposure.append([corpus,p,r,m,counter['rows'],counter['tokens'],*[counter[t] for t in QUERIES]])
        for (term,mode),x in evidence.items():
            hits=sum(x['bydoc'].values())
            if mode=='exact':
                for cue in ('schneiden','schwerdt','klingen','schwech','hand','leger','gesicht','ort','wind'):
                    profiles.append([corpus,term,cue,hits,x['neighbors'][cue]])
            largest=max(x['bywork'].values(),default=0)
            stats[corpus,term,mode]=[hits,len(x['bydoc']),len(x['bywork']),len(x['contexts']),largest,hits-largest,
                                     round(100000*hits/n['tokens'],3)]
    pilot.close()
    with (out/'counts.csv').open('x') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['corpus','term','match','key','hits','hit_rows','source_groups','unique_contexts','largest_group_hits','after_largest_removed','per_100k'])
        for (c,t,m),values in stats.items():
            w.writerow([c,t,m,key(t) if m=='exact' else QUERIES[t],*values])
    with (out/'profiles.csv').open('x') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['corpus','term','neighbor','windows','containing_neighbor'])
        w.writerows(profiles)
    with (out/'exposure.csv').open('x') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['corpus','period','region','medium','rows','tokens',*QUERIES])
        w.writerows(exposure)
    (out/'summary.json').write_text(json.dumps({'sha256':SHA,'coverage':totals},sort_keys=True,indent=2)+'\n')
    template=Path(__file__).with_name('atlas.html').read_text()
    assert template.count('DATA_PACKET')==1
    payload=json.dumps(dict(docs=docs,pattern=pattern),ensure_ascii=False,separators=(',',':')).encode()
    packet=base64.b64encode(gzip.compress(payload,compresslevel=5,mtime=0)).decode()
    (out/'index.html').write_text(template.replace('DATA_PACKET',packet))
    print(totals)

if __name__=='__main__':
    args=argparse.ArgumentParser()
    for name in ['data','meta','out']:
        args.add_argument(name,type=Path)
    p=args.parse_args()
    build(p.data,p.meta,p.out)

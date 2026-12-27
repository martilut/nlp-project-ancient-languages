"""Private corpus analysis. Only summary.json contains public aggregates."""
import argparse
import collections
import hashlib
import json
import math
import re
import statistics
import sys
import unicodedata
from pathlib import Path

import sacrebleu
from sacrebleu.metrics import BLEU, CHRF, TER

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from evaluation.translation_metrics import read, score

Counter = collections.Counter
mean = statistics.mean
# Broad spelling families, not lemmatization.
PAT = dict(sterck='st[aeä]r[cg]?k.*', schwach='schw[aeä]ch.*', ochs='ochs.*',
           winden='wind.*', binden='bind.*', versetzen='ver[sz]etz.*',
           abnehmen='abne[h]?m.*', zucken='zuck.*', stueck='st[uü]ck.*',
           bloss='bl[oö]ss.*', hau='ha[uw]+[e]?[nst]*', oberhau='oberha[uw].*',
           unterhau='un[dt]erha[uw].*', ort='ort(e|en|s)?', klinge='kling.*',
           schneide='schneid.*', hut='h[uü]t.*', schwert='schwer[dt]+.*',
           zufechten='zuf[eä]cht.*', stoss='st[oö]ss.*', schlag='schl[aä]g.*',
           vor='[vf]or', nach='nach', indes='inde[sz]+', fechten='fecht.*',
           zwerch='(uber|über)?zwerch.*', dolch='dolch.*', stange='stang.*',
           pflug='pflu[gk].*', alber='alber.*', schnitt='schnitt.*')
PAT = {k: re.compile(v) for k,v in PAT.items()}
CUES = dict(right='right', left='left', head='head', hand='hands?', arm='arms?',
            thrust='thrust(s|ing)?', cut='cut(s|ting)?', twice='twice|two times',
            three='three|thrice', edge='edges?', negation="not|never|no")
EDITS = dict(direction={'right':'left','left':'right'}, target={'head':'hand','hand':'head'},
             count={'twice':'thrice','two':'three','three':'two'},
             action={'cut':'thrust','thrust':'cut'}, edge={'long edge':'short edge','short edge':'long edge'},
             negation={'not':''}, timing={'before':'after','after':'before'},
             actor={'your':'their','their':'your'})
STYLE = {'then':'next','also':'additionally','therefore':'thus','thus':'therefore',
         'immediately':'instantly','quickly':'swiftly','again':'anew','opponent':'adversary',
         'simultaneously':'concurrently','toward':'towards','now':'presently'}
TOK = re.compile(r'[^\W\d_]+')
def words(s):
    return TOK.findall(unicodedata.normalize('NFC', s).casefold())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False)+'\n')

def grams(w,n):
    return [tuple(w[i:i+n]) for i in range(len(w)-n+1)]

def nearest(w, index):
    q = set(grams(w,3))
    return max((len(q & s)/max(1,len(q | s)),i) for i,s in enumerate(index))

def present(s,p):
    return bool(re.search(r'\b(?:'+p+r')\b',s,re.I))

def occurrences(w):
    return [(i,k) for i,t in enumerate(w) for k,p in PAT.items() if p.fullmatch(t)]

def rate(a,b):
    return round(a/b,5) if b else None

def ll(a,b,n,m):
    total=a+b
    return 2*sum(x*math.log(x/y) for x,y in [(a,total*n/(n+m)),(b,total*m/(n+m))] if x)

def inventory(train, dev, pools, out):
    docs=[words(r['de']) for r in train]
    bg=Counter()
    for r in pools['ref']:
        bg.update(words(r['de']))
    hist=Counter(t for d in docs for t in d)
    n,m=sum(hist.values()),sum(bg.values())
    keys=sorted(((ll(a,bg[w],n,m),w,a,bg[w]) for w,a in hist.items()
                 if a>=5 and a*m>bg[w]*n),reverse=True)
    phrases=Counter(g for d in docs for g in grams(d,2))
    dump(out/'keywords.json',dict(unigrams=keys,bigrams=phrases.most_common(250)))
    freq={}
    for name,rows in [('train',train),('dev',dev),*pools.items()]:
        counts=Counter()
        size=0
        for row in rows:
            w=words(row['de'])
            size+=len(w)
            counts.update(k for _,k in occurrences(w))
        freq[name]=dict(rows=len(rows),tokens=size,hits=sum(counts.values()),by_term=counts)
    # Passage incidence associations with English content forms. No target alignment assumed.
    targets=[set(words(r['en'])) for r in train]
    df=Counter(t for s in targets for t in s)
    kwic=collections.defaultdict(list)
    for r,w in zip(train,docs):
        for i,k in occurrences(w):
            kwic[k].append(dict(id=r['id'],position=i,form=w[i],context=w[max(0,i-6):i+7]))
    dump(out/'kwic.json',kwic)
    terms={}
    challenges=[]
    splits={}
    for k,hits in kwic.items():
        ids={x['id'] for x in hits}
        c=Counter(t for r,s in zip(train,targets) if r['id'] in ids for t in s)
        hits_en=sorted(((round(math.log2(a*len(train)/(len(ids)*df[t])),3),t,a)
                        for t,a in c.items() if a>=3 and len(t)>=4 and df[t]<len(train)/2),reverse=True)
        local=Counter(t for x in hits for t in x['context'] if t!=x['form'])
        coll=sorted(((round(math.log2(a*n/(sum(local.values())*hist[t])),3),t,a)
                    for t,a in local.items() if a>=3),reverse=True)
        dump(out/(k+'.json'),dict(associations=hits_en,collocations=coll))
        terms[k]=dict(forms=len({x['form'] for x in hits}),passages=len(ids),
                      chapters=len({r['chapter'] for r in train if r['id'] in ids}))
        held=[r['id'] for r in dev if k in {t for _,t in occurrences(words(r['de']))}]
        splits[k]=dict(train=[r['id'] for r in train if r['id'] not in ids],dev=held)
        # Least similar local windows are candidates, never a gold contrast.
        if len(ids)>1:
            a=min(hits,key=lambda x:x['id'])
            b=min((x for x in hits if x['id']!=a['id']),key=lambda x:len(set(a['context'])&set(x['context'])))
            challenges.append(dict(family=k,examples=[a,b],senses=[None,None],evidence=[None,None],
                                   relation=None,reviewer=None))
    dump(out/'sense_pairs.json',challenges)
    dump(out/'term_splits.json',splits)
    return dict(corpora=freq,terms=terms,candidate_pairs=len(challenges),
                keyword_candidates=len(keys),eligible_splits=sum(bool(x['dev']) for x in splits.values()))

def alignment(train,out):
    # IBM Model 1, German given English. Uniform lexical start, including NULL.
    pairs=[(Counter(words(r['de'])),Counter(['<NULL>']+words(r['en']))) for r in train]
    table={}
    for step in range(5):
        counts=collections.defaultdict(Counter)
        totals=Counter()
        for src,tgt in pairs:
            for w,f in src.items():
                probs={t:n*(table[w][t] if step else 1) for t,n in tgt.items()}
                z=sum(probs.values())
                for t,v in probs.items():
                    weight=f*v/z
                    counts[w][t]+=weight
                    totals[t]+=weight
        table={w:{t:n/totals[t] for t,n in row.items()} for w,row in counts.items()}
    mapping=collections.defaultdict(Counter)
    examples=[]
    for r,(_,tgt) in zip(train,pairs):
        w=words(r['de'])
        for i,k in occurrences(w):
            t=max(tgt,key=lambda t:table[w[i]][t])
            mapping[k][t]+=1
            examples.append([r['id'],i,k,t])
    dump(out/'alignments.json',examples)
    dump(out/'renderings.json',mapping)
    result={}
    for k,c in mapping.items():
        n=sum(c.values())
        result[k]=dict(n=n,distinct=len(c),null=c['<NULL>'],top_share=rate(max(c.values()),n),
                       entropy_bits=round(-sum(a/n*math.log2(a/n) for a in c.values()),3))
    return result

def edit(text,choices):
    p=re.compile(r'\b(?:'+'|'.join(map(re.escape,choices))+r')\b',re.I)
    m=p.search(text)
    if not m:
        return None
    t=choices[m.group().lower()]
    if m.group()[0].isupper():
        t=t.capitalize()
    return (text[:m.start()]+t+text[m.end():]).replace('  ',' ')

def stress(dev,out):
    result={}
    items=[]
    for label,choices in EDITS.items():
        pairs=[]
        for r in dev:
            ref=r['en']
            alt,style=edit(ref,choices),edit(ref,STYLE)
            if alt and style:
                pairs.append((ref,alt,style))
                items.append(dict(id=r['id'],category=label,technical=alt,style=style))
        if not pairs:
            result[label]={'n':0}
            continue
        ref,a,b=map(list,zip(*pairs))
        rec={'n':len(ref)}
        for name,metric in [('chrF',CHRF()),('BLEU',BLEU()),('TER',TER())]:
            rec[name]=[round(metric.corpus_score(x,[ref]).score,4) for x in (a,b)]
        metric=CHRF()
        rec['technical_scores_higher']=sum(metric.sentence_score(x,[z]).score >
                                           metric.sentence_score(y,[z]).score for z,x,y in pairs)
        result[label]=rec
    dump(out/'mutations.json',items)
    return result

def challenge(train,dev,pools,out):
    index=[set(grams(words(r['de']),3)) for r in train]
    retrieval={}
    frames=[]
    edits=[]
    for r in dev:
        w=words(r['de'])
        # Rank German training contexts only. No English target in challenge materials.
        q=set(grams(w,3))
        ranked=sorted([(len(q&s)/max(1,len(q|s)),t['id']) for t,s in zip(train,index)],reverse=True)
        retrieval[r['id']]=ranked[:5]
        frames.append(dict(id=r['id'],source=r['de'],actions=[],ambiguous=None,evidence=None))
        for m in re.finditer(r'\b(recht|linck|link)(e|en|er|em|es)?\b',r['de'],re.I):
            t=('linck' if m[1].lower()=='recht' else 'recht')+(m[2] or '')
            if m[0][0].isupper():
                t=t.capitalize()
            edits.append(dict(id=r['id'],offset=m.start(),original=r['de'],
                              modified=r['de'][:m.start()]+t+r['de'][m.end():],
                              plausible=None,expected_change=None))
    dump(out/'retrieval.json',retrieval)
    dump(out/'frames.json',frames)
    dump(out/'minimal_pairs.json',edits)
    cross=[]
    for pool in ['ringeck','danzig']:
        for r in pools[pool]:
            w=words(r['de'])
            sim,i=nearest(w,index)
            cross.append(dict(pool=pool,id=r['id'],terms=occurrences(w),nearest_train=train[i]['id'],
                              similarity=sim,witness_group=None,eligible=False))
    dump(out/'witness_audit.json',cross)
    return dict(direction_candidates=len(edits),passages=len(set(x['id'] for x in edits)),
                frames=len(frames),witnesses=len(cross))

def copy_length(tokens,positions):
    prev={}
    best=0
    for t in tokens:
        prev={(i,j):prev.get((i,j-1),0)+1 for i,j in positions.get(t,())}
        best=max(best,max(prev.values(),default=0))
    return best

def analyze(train,dev,systems,out):
    source=[set(grams(words(r['de']),3)) for r in train]
    src_vocab=set(t for r in train for t in words(r['de']))
    en=[words(r['en']) for r in train]
    positions=collections.defaultdict(list)
    for i,w in enumerate(en):
        for j,t in enumerate(w):
            positions[t].append((i,j))
    memory=set(g for w in en for g in grams(w,5))
    rows=[]
    flags=[]
    for r in dev:
        w=words(r['de'])
        sim,i=nearest(w,source)
        terms=[w[j] for j,_ in occurrences(w)]
        item=dict(id=r['id'],chapter=r['chapter'],similarity=sim,neighbor=train[i]['id'],
                  terms=len(terms),novel=sum(x not in src_vocab for x in terms))
        for name,p in [('Garber',r['en'])]+[(k,v[r['id']]['prediction']) for k,v in systems.items()]:
            tokens=words(p)
            g=grams(tokens,5)
            cues=[k for k,v in CUES.items() if present(r['en'],v)]
            missing=[k for k in cues if not present(p,CUES[k])]
            if missing:
                flags.append([r['id'],name,missing])
            item[name]=dict(copied=sum(x in memory for x in g),total=len(g),longest=copy_length(tokens,positions),
                            missing=len(missing),cues=len(cues),words=len(tokens),
                            third=sum(t in {'they','them','their','theirs'} for t in tokens),
                            male=sum(t in {'he','him','his'} for t in tokens),
                            archaic=sum(t in {'thou','thee','thy','thine','ye'} for t in tokens))
        rows.append(item)
    dump(out/'exposure.json',rows)
    dump(out/'cue_flags.json',flags)
    cut=statistics.median(r['similarity'] for r in rows)
    result={'median':cut}
    for group,part in [('all',rows),('low',[r for r in rows if r['similarity']<=cut]),
                       ('high',[r for r in rows if r['similarity']>cut])]:
        ids={r['id'] for r in part}
        subset=[r for r in dev if r['id'] in ids]
        rec=dict(n=len(part),terms=sum(r['terms'] for r in part),novel_forms=sum(r['novel'] for r in part))
        for name in ['Garber',*systems]:
            total=Counter()
            for r in part:
                total.update(r[name])
            rec[name]=dict(copy5=rate(total['copied'],total['total']),
                           median_longest=statistics.median(r[name]['longest'] for r in part),
                           missing=total['missing'],cues=total['cues'],
                           **{k:rate(total[k],total['words']) for k in ['third','male','archaic']})
            if name in systems:
                metrics=score(subset,systems[name])
                rec[name].update({k:round(metrics[k],4) for k in ['chrF','chrFpp','BLEU']})
                rec[name]['limits']=sum(systems[name][i].get('hit_limit','').lower() in ('true','1') for i in ids)
                rec[name]['empty']=sum(not systems[name][i]['prediction'].strip() for i in ids)
        result[group]=rec
    for name in systems:
        if name.endswith('_tuned'):
            base=name.replace('_tuned','_base')
            changes=[]
            for ch in sorted({r['chapter'] for r in dev}):
                sub=[r for r in dev if r['chapter']!=ch]
                changes.append(round(score(sub,systems[name])['chrF']-score(sub,systems[base])['chrF'],3))
            result[name+'_leave_one_chapter_out']=changes
    return result




def contexts(row):
    w=' '.join(words(row['de']))
    return {'force':len(re.findall(r'\bmit sterck\b',w)),
            'blade':len(re.findall(r'\bsterck (?:deiner|seiner|des|der) (?:kling\w*|schwer\w*|schneid\w*)',w))}


def contrast(train,dev,systems):
    """Post hoc spelling-controlled diagnostic."""
    result={}
    for group in ('force','blade'):
        rows=[r for r in train if contexts(r)[group] and sum(contexts(r).values())==1]
        result[group]=dict(n=len(rows),ids=[r['id'] for r in rows],
            strong_of=sum(present(r['en'],'strong of') for r in rows),
            manner=sum(present(r['en'],'strongly|with strength') for r in rows))
    for label,pat,cue in [('blade',r'sterck(?:e)? (?:deiner|seiner) klingen','strong of'),
                          ('manner','starck','strongly')]:
        ids=[r['id'] for r in dev if present(' '.join(words(r['de'])),pat)]
        ref={r['id']:{'prediction':r['en']} for r in dev}
        result['dev_'+label]=dict(ids=ids,markers={name:sum(present(rows[i]['prediction'],cue)
            for i in ids) for name,rows in dict(Garber=ref,**systems).items()})
    return result


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('private',type=Path)
    parser.add_argument('run')
    parser.add_argument('--pair',action='append',required=True,help='NAME=folder containing base.csv and tuned.csv')
    parser.add_argument('--predictions-only',action='store_true')
    a=parser.parse_args()
    if not re.fullmatch('[A-Za-z0-9_-]+',a.run):
        raise ValueError('Unsafe run ID')
    out=a.private/a.run
    frozen={k:h for h,k in (s.split() for s in (HERE/'inputs.sha256').read_text().splitlines())}
    hashes={}
    def check(path,key):
        h=digest(path)
        if key in frozen and h!=frozen[key]:
            raise ValueError('Input mismatch '+key)
        hashes[key]=h
    def load(file):
        key=file+'.jsonl'
        check(a.private/key,key)
        return [json.loads(s) for s in (a.private/key).read_text().splitlines()]
    train,dev=load('meyer-train'),load('meyer-dev')
    refs={r['id']:r for r in dev}
    if len(refs)!=98 or len(train)!=484 or set(refs)&{r['id'] for r in train}:
        raise ValueError('Split mismatch')
    systems={}
    for pair in a.pair:
        label,folder=pair.split('=',1)
        if not re.fullmatch('[A-Za-z0-9_-]+',label) or label+'_base' in systems:
            raise ValueError('Bad or duplicate label')
        for stage in ['base','tuned']:
            file=stage+'.csv'
            path=Path(folder)/file
            key=('colab02/' if label in ['F1','F3'] else '')+label+'/'+file
            check(path,key)
            systems[label+'_'+stage]=read(path,refs)
    out.mkdir(mode=0o700)
    summary=dict(inputs=hashes,sacrebleu=sacrebleu.__version__)
    summary["sterck"]=contrast(train,dev,systems)
    summary['predictions']=analyze(train,dev,systems,out)
    if not a.predictions_only:
        pools=dict(ref=load('ref-core-train'),ringeck=load('ringeck-review'),danzig=load('danzig-review'))
        summary['stress']=stress(dev,out)
        summary['challenge']=challenge(train,dev,pools,out)
        summary['inventory']=inventory(train,dev,pools,out)
        summary['alignment']=alignment(train,out)
    dump(out/'summary.json',summary)
    dump(out/'checksums.json',{p.name:digest(p) for p in sorted(out.iterdir())})

if __name__=='__main__':
    main()

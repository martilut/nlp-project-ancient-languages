"""Local aggregate audit. Never expose labels to the GPU job."""
from collections import Counter, defaultdict
from itertools import product
import json
import hashlib
import statistics
import sys
import unicodedata
from pathlib import Path
import numpy as np
from .train import DATA, read, vocab, SEEDS

GOLD='db5f2a5237efb83cabd7628d6ebf46bb4ee8f9e000ff3aad3ad622870f838e19'


def norm(s):
    return unicodedata.normalize('NFC',s).casefold()


def units(words):
    return tuple(map(norm,words))


def profiles(rows):
    counts=defaultdict(Counter)
    global_counts=Counter()
    for _,ws,ts in rows:
        for w,t in zip(ws,ts,strict=True):
            counts[norm(w)][t]+=1
            global_counts[t]+=1
    return {w:x.most_common(1)[0][0] for w,x in counts.items()},global_counts.most_common(1)[0][0]


def windows(rows,n=12):
    return {units(ws[i:i+n]) for _,ws,_ in rows for i in range(len(ws)-n+1)}


def audit():
    train,dev,blind=map(read,('train','dev','blind'))
    known,fallback=profiles(train)
    out={}
    for name,rows,earlier in [('dev',dev,train),('blind',blind,train+dev)]:
        assert not {x[0][0] for x in rows}&{x[0][0] for x in earlier}
        seen={units(w) for _,w,_ in earlier}
        grams=windows(earlier)
        out[name]=dict(sentences=len(rows),tokens=sum(len(w) for _,w,_ in rows),
                       unseen=sum(norm(w) not in known for _,ws,_ in rows for w in ws),
                       same_sentence=sum(units(w) in seen for _,w,_ in rows),
                       shared_12grams=len(windows(rows)&grams))
    out['train']=dict(sentences=len(train),tokens=sum(len(w) for _,w,_ in train),tags=len(vocab(train)[2]))
    out['dev']['majority_correct']=sum(known.get(norm(w),fallback)==t for _,ws,ts in dev for w,t in zip(ws,ts,strict=True))
    return out


def evaluate(folder):
    train,dev,blind=map(read,('train','dev','blind'))
    known,fallback=profiles(train)
    tags=vocab(train)[2]
    assert json.loads((folder/'tags.json').read_text())==tags
    manifest=json.loads((folder/'freeze.json').read_text())
    assert manifest['primary']=='qwen'
    assert set(manifest['models'])=={f'{k}-{s}' for k in ('qwen','char') for s in SEEDS}
    pred={'majority':[[known.get(norm(w),fallback) for w in ws] for _,ws,_ in blind]}
    details={}
    for name,item in manifest['models'].items():
        assert hashlib.sha256((folder/(name+'.pt')).read_bytes()).hexdigest()==item['sha256']
        assert item['epoch']==item['correct'].index(max(item['correct']))+1
        for split,rows in [('dev',dev),('blind',blind)]:
            p=json.loads((folder/f'{name}.{split}.json').read_text())
            assert len(p)==len(rows)
            assert all(len(seq)==len(row[1]) and all(0<=i<len(tags) for i in seq) for seq,row in zip(p,rows))
            if split=='dev':
                assert sum(tags[i]==t for seq,row in zip(p,rows) for i,t in zip(seq,row[2]))==max(item['correct'])
            else:
                pred[name]=[[tags[i] for i in seq] for seq in p]
                details[name]=dict(epoch=item['epoch'],dev_correct=max(item['correct']),seconds=item['seconds'],
                                   checkpoint=item['sha256'],prediction=hashlib.sha256((folder/f'{name}.blind.json').read_bytes()).hexdigest())
    # All selected checkpoints and all blind predictions must pass before reading labels.
    raw=(DATA/'gold.jsonl').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==GOLD
    gold=list(map(json.loads,raw.splitlines()))
    assert len(gold)==len(blind)
    assert all(key==row[0] and len(ts)==len(row[1]) for (key,ts),row in zip(gold,blind))
    docs=sorted({key[0] for key,_ in gold})
    assert len(docs)==3
    docids=np.array([docs.index(key[0]) for key,ts in gold for _ in ts])
    truth=np.array([t for _,ts in gold for t in ts])
    unseen=np.array([norm(w) not in known for _,ws,_ in blind for w in ws])
    lexical=~np.isin(truth,['.',',','"'])
    counts=np.bincount(docids)
    def summary(correct):
        return dict(correct=int(correct.sum()),accuracy=100*correct.mean(),lexical=100*correct[lexical].mean(),
                    unseen=100*correct[unseen].mean(),by_doc=np.bincount(docids,weights=correct).astype(int).tolist())
    scores={name:summary(np.array([t for ts in seqs for t in ts])==truth) for name,seqs in pred.items()}
    systems={}
    for k in ('qwen','char'):
        trials=[scores[f'{k}-{s}'] for s in SEEDS]
        acc=[d['accuracy'] for d in trials]
        systems[k]=dict(mean=statistics.mean(acc),sd=statistics.stdev(acc),by_doc=np.mean([d['by_doc'] for d in trials],0).tolist())
    delta=np.array(systems['qwen']['by_doc'])-systems['char']['by_doc']
    resamples=[100*delta[list(d)].sum()/counts[list(d)].sum() for d in product(range(3),repeat=3)]
    sensitivity=dict(delta=100*delta.sum()/counts.sum(),interval=np.percentile(resamples,[2.5,97.5]).tolist(),
                     leave_one_out=(100*(delta.sum()-delta)/(counts.sum()-counts)).tolist())
    return dict(docs=docs,tokens=counts.tolist(),unseen=int(unseen.sum()),lexical=int(lexical.sum()),
                unseen_labels=int((~np.isin(truth,tags)).sum()),models=details,results=scores,
                summaries=systems,sensitivity=sensitivity,seconds_to_freeze=manifest['seconds_to_freeze'],
                freeze_sha256=hashlib.sha256((folder/'freeze.json').read_bytes()).hexdigest())


if __name__=='__main__':
    result=audit() if len(sys.argv)==1 else evaluate(Path(sys.argv[1]))
    print(json.dumps(result,indent=2,allow_nan=False))

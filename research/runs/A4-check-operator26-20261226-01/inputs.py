"""Authenticated split and archive loading. No held-out metadata required."""
from pathlib import Path
import json,csv,hashlib,sys,re,unicodedata
from collections import Counter
import numpy as np
from sacrebleu.metrics import CHRF
if not __debug__:
    raise RuntimeError('Assertions required')
repo,data,private=map(Path,sys.argv[1:4])
private.mkdir(mode=0o700,parents=True,exist_ok=False)
sys.path.insert(0,str(repo.resolve()))
from evaluation.translation_metrics import read,score
from evaluation.failure_detection import flags,tokens
sha=lambda b:hashlib.sha256(b).hexdigest()
runs=repo/'research/runs'
hashes={}
def check(path,wanted):
    assert sha(path.read_bytes())==wanted,path.name
    hashes[path.name]=wanted
    return path
def rows(name,digest):
    return list(map(json.loads,check(data/f'meyer-{name}.jsonl',digest).read_text().splitlines()))
train=rows('train','9dba1e0e085f51e9d2cd086a930dffa276508e58b11a7b27a1f7b6f2901d9d4d')
dev=rows('dev','f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72')
assert len(dev)==98 and len(train)==484 and len({r['id'] for r in dev+train})==582
refs={r['id']:r for r in dev}
ids=list(refs)
groups=np.array([r['chapter'] for r in dev])
length=np.array([len(tokens(r['de'])) for r in dev])
def strict(s):
    return re.findall(r'[^\W_]+',unicodedata.normalize('NFC',s).casefold())
def grams(words,k):
    return zip(*(words[i:] for i in range(k)))
def overlaps(bank,k):
    index={g for r in bank for g in grams(strict(r['de']),k)}
    return {r['id'] for r in dev if any(g in index for g in grams(strict(r['de']),k))}
o8,o10=(overlaps(train,k) for k in (8,10))
assert len(o8)==9 and len(o10)==1 and o10<o8
metric=CHRF()
def save(name,obj):
    (private/name).write_text(json.dumps(obj,ensure_ascii=True,sort_keys=True,indent=2,allow_nan=False)+'\n')
def finish(**obj):
    save('summary.json',dict(inputs=hashes,**obj))
def legacy():
    path=check(runs/'DEV-02/audit.json','e27a15fe0a4d2ff89b1c0241ceafb2efa04a6cb47b5c852bf4a97507349b48a9')
    a=json.loads(path.read_text())
    assert a['dev']==hashes['meyer-dev.jsonl']
    assert a['reference_flags']=={str(r['id']):f for r in dev if (f:=flags(r['de'],r['en']))}
    union=set()
    for x in a['systems']:
        assert Counter(y for v in x['alerts'].values() for y in v)==x['counts']
        union.update(map(int,x['alerts']))
    assert union<=refs.keys()
    for k,removed in dict(all=set(),unflagged=union,exclude8=o8,exclude10=o10).items():
        info=a['subsets'][k]
        for field,pool in [('removed',removed),('kept',set(ids)-removed)]:
            lengths=[len(tokens(refs[i]['de'])) for i in pool]
            assert info[field]==dict(n=len(pool),median=float(np.median(lengths)) if lengths else None,
                                    words=sum(lengths),chapters=Counter(refs[i]['chapter'] for i in pool))
        assert abs(info['chrf'][0]-info['chrf'][1]-info['paired']['delta_chrF'])<1e-10
    return a
def systems():
    root=Path(sys.argv[4])
    manifests=[runs/'QDUEL-01/artifacts.sha256',runs/'S4-AngrySigma-20261225-01/artifacts.sha256']
    entries={p:h for m in manifests for line in m.read_text().splitlines() if line for h,p in [line.split(maxsplit=1)]}
    registry={r['id']:r for r in json.loads((repo/'docs/experiments.json').read_text())}
    result={}
    for run in ['QDUEL-01','QDUEL-02','QDUEL-03','QDUEL-04','S4-Q42-10','S4-Q42-25','S4-Q42-50','S4-Q42-75']:
        for file in ('base','tuned'):
            name=f'{run}/{file}.csv'
            path=root/name
            assert sha(path.read_bytes())==entries[name],name
            hashes[name]=entries[name]
            records=read(path,refs)
            label=run+('-base' if file=='base' else '')
            metrics=score(dev,records)
            assert all(abs(metrics[k]-registry[label][k])<1e-7 for k in ('chrF','chrFpp','BLEU')),label
            result[label]=records
    return result

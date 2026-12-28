"""Materialize only the selected IPCHG layer. Keep evaluation labels local."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

REV = '63797f2d01ebddf1f40dcf839e997778968305cf'
DEV = ('1399_Leiden.', '1483_Koelhoff_', '1557_moscovia_', '1624_poeterey_')
TEST = ('1360_neuesbuch_', '1533_fierrabras_', '1557_historia_')
OUT = Path('data/local')


def sentences(text, morphology=False):
    for tree in re.split(r'(?m)(?=^\( )', text):
        if not tree.strip():
            continue
        if tree.count('(') != tree.count(')'):
            raise ValueError('Unbalanced tree')
        pairs = []
        ids = []
        for leaf in re.findall(r'\(([^()]*)\)', tree):
            tag, word = leaf.split()
            if tag == 'ID':
                ids.append(word)
            elif not tag.startswith(('CODE','META')) and word != '0' and not word.startswith('*'):
                pos = re.sub(r'-\d+$', '', tag.split('^')[0])
                pairs.append((word,tag.partition("^")[2] or "_") if morphology else (word,pos))
        if not ids and not pairs:
            continue
        if len(ids)>1:
            raise ValueError(f'Bad ID count {len(ids)}')
        if pairs:
            yield pairs


def prepare(root):
    rev = subprocess.check_output(['git','-C',root,'rev-parse','HEAD'],text=True).strip()
    if rev!=REV:
        raise ValueError('Check the corpus revision')
    OUT.mkdir(parents=True,exist_ok=True)
    records = {s:[] for s in ('train','dev','blind','gold')}
    manifest = {}
    for path in sorted((root/'texts-ENHG').glob('*.ver1_0.txt')):
        name = path.name
        if name.startswith('1479_stanselmi_'):
            continue
        split = 'blind' if name.startswith(TEST) else 'dev' if name.startswith(DEV) else 'train'
        raw = path.read_bytes()
        oid = subprocess.check_output(['git','-C',root,'rev-parse','HEAD:'+str(path.relative_to(root))],text=True).strip()
        assert hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==oid
        n = tokens = 0
        for pairs in sentences(raw.decode('utf-8-sig')):
            words,tags = map(list,zip(*pairs))
            key = [name,n]
            if split=='blind':
                records['gold'].append([key,tags])
                tags = None
            records[split].append([key,words,tags])
            n+=1
            tokens+=len(words)
        manifest[name] = dict(split=split,sha256=hashlib.sha256(raw).hexdigest(),sentences=n,tokens=tokens)
    assert len(manifest)==42
    for s,k in [('train',35),('dev',4),('blind',3)]:
        assert sum(m['split']==s for m in manifest.values())==k
    for split,rows in records.items():
        data=''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows).encode()
        (OUT/(split+'.jsonl')).write_bytes(data)
        print(split,len(rows),sum(len(r[1]) for r in rows),hashlib.sha256(data).hexdigest())
    (OUT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')


if __name__=='__main__':
    prepare(Path(sys.argv[1]))

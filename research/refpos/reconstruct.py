"""Exploratory Table 3 counts. This does not recover the authors' folds."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import sys
import unicodedata

from .chlg import trees
from .prepare import TEST, sentences

ROOT = Path('data/proxy')
SEEDS = (7, 42, 123, 314, 2026)
# Conservative subset. Ambiguous forms retain context but receive no loss.
ALIGN = dict(NA='N', NE='NPR', APPR='P', PPER='PRO', KON='CONJ', DDARTA='D',
             AVD='ADV', VVINF='VB', VVPP='VBN', DPOSA='PRO$', PTKNEG='NEG',
             ADJA='ADJ', ADJD='ADJ', ADJN='ADJ', ADJV='ADJ', FM='FW',
             CARDA='NUM', PTKVZ='RP', VVIMP='VBI', PRF='PRO', AVW='WADV')


def norm(words):
    return tuple(unicodedata.normalize('NFC', w).casefold() for w in words)


def write(name, rows):
    raw = ''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in rows).encode()
    (ROOT/(name+'.jsonl')).write_bytes(raw)
    return dict(sha256=hashlib.sha256(raw).hexdigest(), rows=len(rows), tokens=sum(len(r[1]) for r in rows))


def prepare(corpus):
    ROOT.mkdir(parents=True, exist_ok=True)
    records = []
    for prefix, total, keep in zip(TEST, (189,401,576), (189,401,268)):
        p, = (corpus/'texts-ENHG/ver0_7b-0_8').glob(prefix+'*ver0_7b.txt')
        seqs = list(sentences(p.read_text(encoding='utf-8-sig')))
        assert len(seqs)==total
        for i, row in enumerate(seqs[:keep]):
            words, tags = zip(*row)
            records.append(([p.name,i],words,tags))
    target = {norm(w) for _,w,_ in records}
    auxiliary = []
    counts = Counter()
    seen = set()
    files = sorted(Path('data/chlg').glob('CHLG-0.9*.psd.out'))
    assert len(files)==20
    for p in files:
        raw = p.read_text()
        rows = list(trees(raw))
        assert len(rows)==int(raw.splitlines()[-2].split('/')[-1])
        counts['source'] += len(rows)
        for i, row in enumerate(rows):
            row = [(w,t) for w,t in row if t not in ('CODE','!!ED!!')]
            if not any(t in ALIGN for _,t in row):
                counts['no_label'] += 1
                continue
            words, tags = zip(*row)
            key = norm(words)
            if key in target or key in seen:
                counts['target_match' if key in target else 'duplicate'] += 1
                continue
            seen.add(key)
            auxiliary.append(([p.name,i],words,[ALIGN.get(t) for t in tags]))
    assert len(auxiliary)>=9997
    random.Random(42).shuffle(auxiliary)
    auxiliary = auxiliary[:9997]
    counts['aligned'] = sum(t is not None for _,_,ts in auxiliary for t in ts)
    manifest = dict(chlg=write('chlg', auxiliary), audit=counts)
    for seed in SEEDS:
        sample = records.copy()
        random.Random(seed).shuffle(sample)
        train, dev, test = sample[:450], sample[450:661], sample[661:]
        assert len(test)==197
        earlier = {norm(w) for _,w,_ in train+dev}
        manifest[str(seed)] = dict(train=write(f'{seed}-train', train),dev=write(f'{seed}-dev',dev),
            blind=write(f'{seed}-blind', [(k,w,None) for k,w,t in test]),
            gold=write(f'{seed}-gold', [(k,t) for k,w,t in test]),
            exact=sum(norm(w) in earlier for k,w,t in test))
    (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(counts)


if __name__ == '__main__':
    prepare(Path(sys.argv[1]))

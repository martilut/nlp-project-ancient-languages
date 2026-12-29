"""One training-only lexical foil per category and passage, no development input."""
import hashlib
import json
from pathlib import Path
import re
import sys
from collections import Counter

TRAIN_SHA = '9dba1e0e085f51e9d2cd086a930dffa276508e58b11a7b27a1f7b6f2901d9d4d'
# English trigger, alternative, German cue required in the same training passage.
RULES = {
    'direction': [('left','right',r'lin[c]?k\w*'),('right','left',r'recht(?:e|en|er|em|es)')],
    'edge': [('long edge','short edge',r'lang\w*\s+schneid\w*'),('short edge','long edge',r'k[üu]rt?z\w*\s+schneid\w*')],
    'body': [('hand','foot',r'handt?'),('foot','hand',r'fu(?:ss|ß|s)\w*'),('arm','head',r'arm(?:en|s)?'),('head','arm',r'kopff?\w*|haupt\w*')],
    'count': [('two','three',r'zw[ey]?[iy]\w*'),('three','two',r'dr[ey][iy]\w*'),('four','three',r'vier\w*')],
    'negation': [('not ','',r'nicht|nit')],
    'action': [('cut','thrust',r'hauw\w*'),('thrust','cut',r'stich\w*')],
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def foils(row):
    """Use one unambiguous English token boundary, without claiming semantic labels."""
    en = row['en']
    for category, rules in RULES.items():
        choices = []
        for source, dest, required in rules:
            if not re.search(r'\b(?:'+required+r')\b', row['de'], re.I):
                continue
            for m in re.finditer(r'\b'+re.escape(source)+r'\b', en, re.I):
                if category == 'negation' and (not m.start() or re.match(r'(?:only|just|merely)\b', en[m.end():], re.I)):
                    continue
                replacement = dest.capitalize() if en[m.start()].isupper() else dest
                if category == 'body' and re.search(r'\b(?:a|an)\s+$', en[:m.start()], re.I) and source in ('head','arm'):
                    continue
                rank = sha(f"42:{row['id']}:{category}:{m.start()}".encode())
                choices.append((rank, m.start(), m.end(), replacement))
        if choices:
            _, start, end, replacement = min(choices)
            yield category, start, end, replacement


def positions(row, tokenize, target):
    """Return unique (target token offset, true token, foil token) triples."""
    result = {}
    if list(tokenize(row['en'])) != list(target):
        raise ValueError('Unexpected target tokenization. Supply English tokens without EOS.')
    for category, start, end, replacement in foils(row):
        altered = row['en'][:start] + replacement + row['en'][end:]
        other = tokenize(altered)
        for i, (yes, no) in enumerate(zip(target, other)):
            if yes != no:
                result.setdefault((i, yes, no), category)
                break
    return result


def objective(logits, labels, triples, strength):
    """Additional term for a single right-aligned, unpadded QDUEL-01 example."""
    import torch
    if strength not in (0, 2):
        raise ValueError('Use 0 for control or 2 for contrast')
    if not triples:
        return logits.new_zeros((), dtype=torch.float32)
    if logits.shape[:2] != labels.shape or labels.shape[0] != 1:
        raise ValueError('Expected full, single-passage logits')
    start = int((labels[0] == -100).sum().item())
    if not 0 < start < labels.shape[1] or (labels[0, start:] == -100).any():
        raise ValueError('Expected contiguous prompt followed by targets')
    pos, good, bad = torch.tensor(list(triples), device=logits.device).T
    if (pos < 0).any() or (pos + start >= labels.shape[1]-1).any():
        raise ValueError('Invalid target index')
    if not torch.equal(labels[0, start+pos], good) or (good==bad).any():
        raise ValueError('Target alignment error')
    yes = logits[0, start+pos-1, good].float()
    no = logits[0, start+pos-1, bad].float()
    return strength * torch.nn.functional.softplus(1 + no - yes).sum() / (labels.shape[1]-start)


def build(path):
    raw = Path(path).read_bytes()
    if sha(raw) != TRAIN_SHA:
        raise ValueError('Require the locked 484-pair training file')
    rows = [json.loads(line) for line in raw.splitlines()]
    assert len(rows)==len({r['id'] for r in rows})==484
    table = [(r['id'], list(foils(r))) for r in rows]
    print('training passages with foils',sum(bool(f) for _,f in table))
    print('counts',dict(Counter(k for _,f in table for k,*_ in f)))
    print('ordered edit digest',sha(json.dumps(table).encode()))


if __name__ == '__main__':
    build(sys.argv[1])

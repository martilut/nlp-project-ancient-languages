"""Private source checks. Output counts and locators, no passage content."""
from pathlib import Path
import csv
import hashlib
import json
import re
import sys
import pymupdf

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT / 'data'))
from inventory import Cells

JAQUET = '33e26866e617121131940b8f2befd3400f689427d55b6fa3fddbc542d34812a5'
THREE = {'drei','drey','dri','dry','drü','drew','dreÿ'}
PIECE = {'stuck','stück','stucke','stücke'}
WONDER = {'wunder','wundern'}
ACTION = ({'hau','haw'}, {'schnitt','schnit'}, {'stich','stch'})
SOURCES = ((166314,'ringeck','Sigmund ain Ringeck'),(168409,'danzig','Pseudo-Peter von Danzig'))


def require(ok, why):
    if not ok:
        raise ValueError(why)


def three(tokens, nouns, gap):
    return [i for i,t in enumerate(tokens) if t in THREE
            and nouns.intersection(tokens[i+1:i+gap+2])]


def inspect(s):
    s = s.lower()
    tokens = re.findall(r'[^\W\d_]+', s)
    nearby = three(tokens, PIECE | WONDER, 1)
    return dict(exact='uffheben' in s, broad_heb=bool(re.search(r'\b\w*heb\w*',s)),
                incipit=bool(re.search(r'\bhebt sich an\b',s)),
                wind=bool(re.search(r'\bwind\w*',s)),
                three_piece_direct=bool(three(tokens,PIECE,0)),
                three_piece_gap01=bool(three(tokens,PIECE,1)),
                three_wonder_direct=bool(three(tokens,WONDER,0)),
                three_wind_window=any(any(t.startswith('wind') for t in
                    tokens[max(0,i-10):i+11]) for i in nearby),
                three_wind_window20=any(any(t.startswith('wind') for t in
                    tokens[max(0,i-20):i+21]) for i in nearby),
                three_actions=any(all(group.intersection(tokens[i+1:i+21]) for group in ACTION)
                                  for i in nearby))


def count(parsed, selected):
    hits = {k:[] for k in inspect('')}
    for row in selected:
        for key, yes in inspect(parsed[row['de_cell']]).items():
            if yes:
                hits[key].append(int(row['row']))
    return hits


def witness(folder, rev, work, title):
    obj = json.loads((folder / f'{rev}.json').read_text())['parse']
    require((obj['revid'],obj['title']) == (rev,title), 'revision')
    page = obj['text']['*']
    with (ROOT / 'data/candidates.csv').open() as f:
        selected = [r for r in csv.DictReader(f) if r['revision']==str(rev)]
    c = Cells()
    c.feed(page)
    payload = hashlib.sha256()
    for r in selected:
        a,b = r['de_cell'],r['en_cell']
        data = dict(id=a,en_cell=b,de=c.cells[a],en=c.cells[b],url=r['url'],status=r['status'])
        payload.update((json.dumps(data,ensure_ascii=False)+'\n').encode())
    require(f"{payload.hexdigest()}  {work}-review.jsonl" in
            (ROOT/'data/expanded-output.sha256').read_text().splitlines(), 'review input mismatch')
    b = Cells()
    b.feed(re.sub(r'<br\s*/?>',' ', page))
    old, new = count(c.cells,selected), count(b.cells,selected)
    return dict(n=len(selected), hits={k:len(v) for k,v in old.items()},
                changed_row_sets={k:sorted(set(old[k])^set(new[k])) for k in old if old[k]!=new[k]},
                locators={k:v for k,v in old.items() if k!='wind'})


def ordinance(folder):
    file = folder/'jaquet.pdf'
    require(hashlib.sha256(file.read_bytes()).hexdigest() == JAQUET, 'edition mismatch')
    with pymupdf.open(file) as pdf:
        require('Studer' in pdf[12].get_text(),'edition lineage')
        text = ' '.join(pdf[13].get_text().lower().split())
    teaching = text.split('[2 schulrecht]')[1].split('[2 rules')[0]
    penalty = text.split('[6]')[1]
    require('uffheben' in teaching and 'drü stuck vor dem mann' in teaching, 'article 2')
    require('niderlegen' in teaching and 'niderlegt' in penalty, 'polysemy probe')
    return dict(sha256=JAQUET, page=124, list_terms_verified=True, related_form_in_penalty=True,
                explicit_wind_stem=bool(re.search(r'\bwind\w*',teaching)))


if __name__ == '__main__':
    d = Path(sys.argv[1])
    print(json.dumps(dict(ordinance=ordinance(d), witnesses={
        name:witness(d,rev,name,title) for rev,name,title in SOURCES}),indent=2))

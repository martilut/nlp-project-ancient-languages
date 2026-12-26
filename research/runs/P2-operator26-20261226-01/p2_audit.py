"""Private edition checks, public counts only. See report for human decisions."""
import hashlib
import json
from pathlib import Path
import re
import sys

import pymupdf

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT / 'data'))
from meyer_inventory import plain

PDF = 'a46ce2ecdc171d9de57ee0358b509641f173376b24f033592d9b5993f0e5168e'
SCAN = '046b6ee051c59ef16548a19c97800cbfe630e88302c5a7507bd8ece762f5accc'
# Maximal review ranges, inclusive, in the unaltered German whitespace token stream.
CHECKS = {1:(69,158), 2:(131,258), 5:(78,151), 11:(38,94)}
SIG = r'\(([a-c][1-4][rv])\)'


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def verify(path, expected):
    with path.open('rb') as f:
        check(hashlib.file_digest(f, 'sha256').hexdigest() == expected, path.name + ' drift')


def extract(pdf):
    streams = {'de':[], 'en':[]}
    for i in range(28,66):
        page = pdf[i]
        columns = [[],[]]
        for block in page.get_text('dict', flags=0)['blocks']:
            for line in block['lines']:
                t = ''.join(s['text'] for s in line['spans'] if round(s['size'],1) == 11.0
                            and s['bbox'][1] > 80)
                x,y = line['bbox'][:2]
                if t.strip():
                    columns[int(x > page.rect.width/2)].append((round(y), x, t.strip()))
        for key, col in zip(streams, columns, strict=True):
            check(col, 'missing body')
            streams[key].append('\n'.join(x[2] for x in sorted(col)))
    return streams


def splits(s):
    # A German continuation can start inside a word or immediately after a
    # word-final hyphen. Only literal alphabetic neighbors are counted here.
    return [m[1] for m in re.finditer(SIG, s) if m.end() < len(s) and
            s[m.end()].isalpha() and re.search(r'(?:[^\W\d_]|[^\W\d_]-\s*)$', s[:m.start()])]


def luther(path, previous):
    verify(path, PDF)
    with pymupdf.open(path) as pdf:
        check('all rights reserved' in pdf[1].get_text().lower(), 'rights line changed')
        cols = extract(pdf)
    out = {}
    for lang, pages in cols.items():
        s = '\n'.join(pages)
        parts = re.split(SIG, s)
        ids = parts[1::2]
        check(not parts[0].strip() and ids == list(previous) and len(ids) == 19, 'signatures')
        counts = {k:len(v.split()) for k,v in zip(ids,parts[2::2],strict=True)}
        deltas = {k:v - previous[k][lang+'_words'] for k,v in counts.items()}
        out[lang] = dict(signatures=len(ids), independent=sum(counts.values()),
                         dev02=sum(counts.values())-sum(deltas.values()),
                         word_count_changes={k:v for k,v in deltas.items() if v},
                         split_candidates=splits(s),
                         line_hyphens=len(re.findall(r'[^\W\d_]-\n[^\W\d_]', s)))
    return out


def articles(raw, ref):
    pages = []
    for key in ['twelve-de','twelve']:
        verify(raw/key, ref['raw'][key])
        html = (raw/key).read_text()
        pages.append([plain(s) for s in re.findall(r'<p class="dta-p">(.*?)</p>',html,re.S)])
    de, en = pages
    check((len(de),len(en)) == (16,17), 'article order')
    pref = de[-14]
    i = pref.index('Zum ersten ist das')
    cuts = [0,pref.index('Es sein vil'), i, pref.index('Zům andern',i), len(pref)]
    segments = [pref[a:b] for a,b in zip(cuts,cuts[1:])]
    check(''.join(segments)==pref, 'preface')
    result = {}
    for row in ref['rows']:
        if row['work'] != 'twelve':
            continue
        key = row['id']
        a,b = ((de[-13+key],en[-13+key]) if type(key) is int else
               (segments[int(key[-1])-1], en[-17+int(key[-1])]))
        counts = [len(v.split()) for v in (a,b)]
        check(counts == [row['de_words'],row['en_words']], 'article counts')
        result[key] = dict(de_en_words=counts,
                           ellipses=b.count('…'), german_review_span=CHECKS.get(key))
        if key == 4:
            check('inwissenlich' in a and '[unwissenlich]' in b, 'check variant')
    check(len(result)==16,'article count')
    return result


def robinson(path):
    verify(path, SCAN)
    with pymupdf.open(path) as pdf:
        pages = [' '.join(pdf[i-1].get_text().lower().split()) for i in range(133,138)]
    # Only detect locations. Claims about edition differences require the scans.
    probes = ['will and resolution','ordinance of man','two pieces of money',
              'heriot','the peace of christ']
    check(all(k in page for k,page in zip(probes,pages,strict=True)), 'OCR anchors')
    return dict(sha256=SCAN, printed_pages=[95,99], pdf_pages=[133,137], anchors_found=5)


def run(folder):
    ref = json.loads((ROOT / 'research/runs/DEV-02/locators.json').read_text())
    previous = {r['id']:r for r in ref['rows'] if r['work']=='luther'}
    raw = folder / 'expanded-raw'
    return dict(eligible=0, luther=luther(raw/'send.pdf',previous),
                twelve=articles(raw,ref), robinson=robinson(folder/'robinson.pdf'))


if __name__ == '__main__':
    print(json.dumps(run(Path(sys.argv[1])),indent=2))

"""Locate A1 train/dev notes on their original Garber sections."""
from pathlib import Path
import argparse
import csv
import hashlib
import html
import json
import re
import unicodedata as ud
from collections import Counter, defaultdict
from urllib.parse import unquote

HERE = Path(__file__).resolve().parent
LOCK = '22ed83118fd1469adbdb23595755dc64962979452cf1a3ff5f62ba63232f9f5b'
REF = re.compile(r'<ref\b[^>]*>(.*?)</ref>', re.S)


def check(ok, *state):
    if not ok:
        raise ValueError(state)


def compact(s):
    return ''.join(x for x in ud.normalize('NFC', s).casefold() if x.isalnum())


def clean(s):
    s = re.sub(r'\[\[([^]]+)\]\]', lambda m: m[1].split('|')[-1], s)
    s = re.sub(r'{{db\|([^}]*)}}',r'\1',s)
    s = re.sub(r'<[^>]+>', '', s)
    return compact(html.unescape(s))


def get_pages(cache):
    locked = json.loads((HERE/'revisions.json').read_text())
    pages = {}
    for file in sorted(cache.glob('rev*.json')):
        for p in json.loads(file.read_bytes())['query']['pages']:
            rev, = p['revisions']
            name = p['title']
            check(locked[name] == rev['revid'] and name not in pages, 'revision', name)
            pages[name] = rev['slots']['main']['content']
    check(set(pages) == set(locked), 'page set')
    return pages


def anchors(local, links, cache):
    check(hashlib.sha256(links.read_bytes()).hexdigest() == LOCK, 'A1 inventory')
    with links.open(encoding='utf-8') as f:
        ids = [(int(r['id']), r['split'], r['note']) for r in csv.DictReader(f)]
    pairs = {}
    for split in ['train', 'dev']:
        for r in map(json.loads, (local/f'meyer-{split}.jsonl').read_bytes().splitlines()):
            check(r['split'] == split and r['id'] not in pairs, 'split')
            pairs[r['id']] = r
    notes = defaultdict(list)
    for n in map(json.loads, (local/'notes.jsonl').read_bytes().splitlines()):
        notes[n['id']].append(n)
    check([(i, pairs[i]['split'], n['note']) for i, group in notes.items() for n in group] == ids, 'notes')
    pages = get_pages(cache)
    for i, group in notes.items():
        r = pairs[i]
        chapter = unquote(r['chapter']).replace('_', ' ')
        title, = [name for name in pages if name.endswith('Garber ' + chapter + ' 2023')]
        sec, = r['en_labels']
        match = re.search(r'<section begin="' + sec + r'"\s*/>(.*?)<section end="' + sec +
                          r'"\s*/>', pages[title], re.S)
        check(match, 'section', i)
        s = match[1]
        check(clean(REF.sub('', s)) == compact(r['en']), 'row text', i)
        for ref, n in zip(REF.finditer(s), group, strict=True):
            text = re.sub(r'^↑\s*(245\.0 245\.1 245\.2 )?', '', n['text'])
            check(clean(ref[1]) == compact(text), 'note text', i, n['note'])
            offset = len(clean(REF.sub('', s[:ref.start()])))
            yield i, int(n['note'].rsplit('-',1)[1]), offset, r


CODES = set('change figure_change import policy lexical citation variant figure mechanics '
            'rewording conjecture'.split())
FOCUS = {'change', 'figure_change', 'import'}
FIELDS = 'id split note en_token en_start en_stop code de_start de_stop dimension'.split()


def span(s, offset):
    """Anchor a footnote to the preceding word, with punctuation-based context."""
    terms = s.split()
    check(0 <= offset <= len(compact(s)), 'invalid offset')
    seen = 0
    for i, t in enumerate(terms):
        seen += len(compact(t))
        if seen >= offset:
            break
    def boundary(word):
        return bool(re.search(r'[.,;:!?][^\w]*$', word))
    start = end = i
    while start > 0 and not boundary(terms[start-1]):
        start -= 1
    while end < len(terms)-1 and not boundary(terms[end]):
        end += 1
    return (i if offset else -1), start, end + 1


def blank(rows):
    for i, n, j, r in rows:
        pivot, start, end = span(r['en'], j)
        yield dict(zip(FIELDS, [i, r['split'], n, pivot, start, end, '', '', '', ''], strict=True))


def read_sheet(sheet, rows):
    with sheet.open(encoding='utf-8') as f:
        labels = list(csv.DictReader(f))
    keyed = {int(row['note']): row for row in labels}
    check(len(labels) == len(keyed) == len(rows), 'incomplete or duplicate note')
    for expected, (_, number, _, r) in zip(blank(rows), rows, strict=True):
        row = keyed[number]
        check(all(str(expected[k]) == row[k] for k in FIELDS[:6]), 'wrong anchor', number)
        check(row['code'] in CODES, 'code', number)
        if row['code'] in FOCUS:
            check(row['dimension'] and 0 <= int(row['de_start']) < int(row['de_stop'])
                  <= len(r['de'].split()), 'missing source span', number)
    return keyed


def summary(labels):
    out = {}
    for split in ['train', 'dev', 'all']:
        rows = [r for r in labels.values() if split == 'all' or r['split'] == split]
        focus = [r for r in rows if r['code'] in FOCUS]
        out[split] = dict(links=len(rows), passages=len({r['id'] for r in rows}),
                          codes=dict(sorted(Counter(r['code'] for r in rows).items())),
                          flagged=len(focus), flagged_passages=len({r['id'] for r in focus}),
                          dimensions=dict(sorted(Counter(r['dimension'] for r in focus).items())))
    return out


def agreement(a, b):
    check(set(a) == set(b) and a, 'unpaired')
    n = len(a)
    po = sum(a[i]['code'] == b[i]['code'] for i in a)/n
    x, y = [Counter(r['code'] for r in labels.values()) for labels in (a, b)]
    pe = sum(x[k]*y[k] for k in x) / n**2
    shared = [i for i in a if a[i]['code'] in FOCUS and b[i]['code'] in FOCUS]
    return dict(observed=po, kappa=(po-pe)/(1-pe) if pe < 1 else None,
                shared_focus=len(shared),
                identical_span=sum((a[i]['de_start'], a[i]['de_stop']) ==
                                   (b[i]['de_start'], b[i]['de_stop']) for i in shared),
                identical_dimension=sum(a[i]['dimension'] == b[i]['dimension'] for i in shared),
                focus_disagreement=sum((a[i]['code'] in FOCUS) != (b[i]['code'] in FOCUS) for i in a))


def rubric_conflicts(a, b, path):
    with path.open('x', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        detail = FIELDS[6:]
        writer.writerow(['id', 'note'] + [prefix + k for prefix in ('a_', 'b_') for k in detail]
                        + ['adjudication', 'dissent'])
        for i in sorted(a):
            if any(a[i][k] != b[i][k] for k in detail):
                writer.writerow([a[i]['id'], i] + [r[k] for r in (a[i], b[i]) for k in detail]
                                + ['', ''])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('local', type=Path)
    ap.add_argument('links', type=Path)
    ap.add_argument('cache', type=Path)
    ap.add_argument('--blank', type=Path)
    ap.add_argument('--labels', type=Path)
    ap.add_argument('--second', type=Path)
    ap.add_argument('--conflicts', type=Path)
    args = ap.parse_args()
    check(not args.conflicts or args.second, 'supply second labels')
    rows = list(anchors(args.local, args.links, args.cache))
    check(len(rows) == len({n for _, n, _, _ in rows}) == 162, 'coverage')
    if args.blank:
        with args.blank.open('x', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=FIELDS, lineterminator='\n')
            writer.writeheader()
            writer.writerows(blank(rows))
    if args.labels:
        first = read_sheet(args.labels, rows)
        report = summary(first)
        if args.second:
            second = read_sheet(args.second, rows)
            report['agreement'] = agreement(first, second)
            if args.conflicts:
                rubric_conflicts(first, second, args.conflicts)
    else:
        check(not args.second, 'supply first labels')
        report = dict(verified_links=len(list(blank(rows))), passages=len({r[0] for r in rows}))
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()

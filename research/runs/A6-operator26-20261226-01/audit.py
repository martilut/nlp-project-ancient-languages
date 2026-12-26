"""Audit the A1 outside set using hash-locked metadata and two edition sections."""
import argparse
import csv
import hashlib
import html as entities
import json
from pathlib import Path
import re

from lxml import html

LOCKS = {
    'supplement.csv': 'a7a58dd0a2a209cec650702ade4bf48056c703c271431f8b64f00595c08e1664',
    'runs.csv': '4a5e5112e0ae2bd3039ef9c0d23550cc1e39d838775863db20bccabcd6774679',
}
GROUPS = ('dagger', 'staff', 'halberd', 'long staff I', 'long staff II')
SPLITS = ('train', 'dev', 'test')


def check(ok, label):
    if not ok:
        raise ValueError(label)


def load_csv(path):
    check(hashlib.sha256(path.read_bytes()).hexdigest() == LOCKS[path.name], path.name)
    with path.open(encoding='utf-8') as src:
        return list(csv.DictReader(src))


def get_section(cache, name, revision):
    obj = json.loads((cache / name).read_bytes())['parse']
    check(obj['revid'] == revision, name)
    return obj


def text(element):
    raw = html.tostring(element, encoding='unicode', with_tail=False)
    raw = re.sub(r'<small style="font-weight:normal; vertical-align:text-bottom;">.*?</small>'
                 r'|<sup\b[^>]*>.*?</sup>', '', raw, flags=re.S)
    raw = re.sub(r'</p>|<br[^>]*>', ' ', raw)
    return ' '.join(entities.unescape(re.sub('<[^>]*>', '', raw)).split())


def credit(boxes, author, role):
    match = [box for box in boxes if author in box and role in box]
    check(len(match) == 1, author)
    return re.search(r'\| license\s*=\s*(\w+)', match[0])[1]


def verify_edition(cache, supplement, inventory):
    sec = get_section(cache, 'section2.json', 168318)
    licenses = get_section(cache, 'section3.json', 168318)['wikitext']
    guide = get_section(cache, 'policy.json', 140707)['wikitext']
    boxes = licenses.split('{{sourcebox')[1:]
    check(credit(boxes, 'Michael Chidester', '1570 Transcription') == 'attribution', 'German')
    check(credit(boxes, 'Jon Pellett', 'Translation') == 'copyrighted', 'English')
    check('creativecommons.org/licenses/by/4.0/' in guide and 'copyrighted' in guide, 'guide')
    parsed = html.fromstring(sec['text'])
    tables = parsed.xpath('//table[@class="master"]')
    check(len(tables) == 5, 'table count')
    sections = [el.text_content().strip() for el in parsed.xpath('//h4|//h5')]
    check(sections == ['Dagger', 'Polearms', 'Of the Fencing in the Staff', 'Of the Halberd',
                       'Fencing in the Long Staff', 'The Second Part of the Long Staff'], sections)
    raw = [r for r in map(json.loads, supplement.read_bytes().splitlines())
           if r['category'] == 'outside']
    check(len(raw) == len(inventory) == 219, 'A1 outside count')
    out = {}
    figures = 0
    for group, table in zip(GROUPS, tables, strict=True):
        credit_line = ' '.join(' '.join(table.xpath('./tbody/tr/th//text()')).split())
        for tr in table.xpath('./tbody/tr[td]'):
            cells = tr.xpath('./td[.//a[contains(@href,"_1570.pdf/")]]')
            if not cells:
                check(not tr.text_content().strip() and tr.xpath('.//figure'), 'unplaced text')
                figures += 1
                continue
            check(len(cells) == 1, 'source cell')
            de = cells[0]
            is_draft = group == 'staff'
            check(('Jon Pellett' if is_draft else 'No Translation') in credit_line, group)
            pos = len(out)
            row, cached = inventory[pos], raw[pos]
            check(int(row['id']) == cached['id'] and row['credit'] == credit_line, 'alignment')
            check(cached['de'] == text(de) and cached['en'] == text(de.getprevious()), 'cell')
            check(bool(cached['de']) and bool(cached['en']) == is_draft, 'presence')
            check(row['section'] == ('Dagger' if group == 'dagger' else 'Polearms'), 'weapon')
            out[row['id']] = group
    check(len(out) == 219 and figures == 1, 'section coverage')
    return out, figures


def counts(ids, pairs, col, n):
    hits = {g: set() for g in (*SPLITS, 'internal')}
    for r in pairs:
        if r['group_b'] != 'outside' or int(r[col]) < n:
            continue
        a, b, g = r['a'], r['b'], r['group_a']
        if g in SPLITS and b in ids:
            hits[g].add(b)
        if g == 'outside':
            hits['internal'].update(ids.intersection({a, b}))
    hits['any_core'] = set.union(*(hits[g] for g in SPLITS))
    return {k: len(v) for k, v in hits.items()}


def audit(results, supplement, cache):
    inventory = [r for r in load_csv(results/'supplement.csv') if r['category'] == 'outside']
    pairs = load_csv(results/'runs.csv')
    groups, figures = verify_edition(cache, supplement, inventory)
    output = {'section_figures_only': figures, 'sections': {}}
    for key in (*GROUPS, 'polearms', 'all'):
        ids = {i for i, g in groups.items() if key == 'all' or key == g
               or (key == 'polearms' and g != 'dagger')}
        chosen = [r for r in inventory if r['id'] in ids]
        stats = dict(rows=len(ids), draft_rows=sum(int(r['en_words']) > 0 for r in chosen),
                     german_words=sum(int(r['de_words']) for r in chosen),
                     english_words=sum(int(r['en_words']) for r in chosen))
        for mode in ('strict', 'folded'):
            stats[mode] = {str(n): counts(ids, pairs, mode + '_words', n)
                           for n in (6, 8, 10, 12, 16, 20)}
        output['sections'][key] = stats
    return output


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('results', type=Path)
    ap.add_argument('supplement', type=Path)
    ap.add_argument('cache', type=Path)
    print(json.dumps(audit(**vars(ap.parse_args())), indent=2))

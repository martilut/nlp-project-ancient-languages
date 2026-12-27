"""Verify the A1 training-only witness links and group repeated material."""
import argparse
import csv
from collections import Counter, defaultdict
import hashlib
import html as entities
import json
from pathlib import Path
import re
import unicodedata as ud
from urllib.parse import unquote

from lxml import html

HERE = Path(__file__).resolve().parent
LOCK = '83b8a85258f37f306df1c98550210bca682b657cb70798e55977aab66a388dd4'


def check(ok, *state):
    if not ok:
        raise ValueError(state)


def compact(s):
    return ''.join(x for x in ud.normalize('NFC', s).casefold() if x.isalnum())


def words(s):
    return re.findall(r'[^\W_]+', ud.normalize('NFC', s).casefold())


def strip_wiki(s):
    s = re.sub(r'<noinclude>.*?</noinclude>|<ref\b.*?</ref>', '', s, flags=re.S)
    s = re.sub(r'{{dec\|[us]\|([^{}]+)}}', r'\1', s)
    check('{{' not in s, 'unhandled template')
    return compact(entities.unescape(re.sub(r'<[^>]+>', '', s)))


def page_match(source, label, fragment):
    match = re.search(r'\.(\d+)$', label)
    full = strip_wiki(source)
    if not match:
        if fragment == full:
            return 'full'
        return 'part' if fragment in full else 'missing'
    n = match[1]
    sub = re.search(r'<section begin="' + n + r'"\s*/>(.*?)<section end="' + n + r'"\s*/>', source, re.S)
    if sub and fragment == strip_wiki(sub[1]):
        return 'section'
    return 'page_only' if fragment in full else 'missing'


def pieces(cell, drop_sup=False):
    """Split at each visible page label. Preserve textual superscripts by default."""
    clone = html.fromstring(html.tostring(cell, encoding='unicode', with_tail=False))
    for el in clone.xpath('.//sup' if drop_sup else './/sup[.//a[starts-with(@href,"#cite_note-")]]'):
        el.drop_tree()
    locators = []
    check('§' not in clone.text_content(), 'separator collision')
    for el in clone.xpath('.//small[.//a[contains(@href,"Page:")]]'):
        anchor, = el.xpath('.//a[contains(@href,"Page:")]')
        title = unquote(anchor.get('href').split('wiki/')[-1]).replace('_', ' ')
        locators.append((title, anchor.text))
        el.text = '§'
        for child in list(el):
            el.remove(child)
    prefix, *chunks = clone.text_content().split('§')
    check(not compact(prefix) and locators, 'unlabelled text')
    return [(t, l, compact(chunk)) for (t, l), chunk in zip(locators, chunks, strict=True)]


def get_pages(cache):
    locked = json.loads((HERE/'revisions.json').read_text())
    pages = {}
    for file in sorted(cache.glob('*.json')):
        if not file.name.startswith(('rev', 'print')):
            continue
        for p in json.loads(file.read_bytes())['query']['pages']:
            rev, = p['revisions']
            name = p['title']
            check(locked[name] == rev['revid'] and name not in pages, 'revision', name)
            pages[name] = rev['slots']['main']['content']
    check(set(pages) == set(locked), 'page set')
    return pages


def tokens(cell):
    # Keep character-level superscripts. Page anchors, actual citations and inline
    # emphasis should neither contribute tokens nor split a historical spelling.
    clone = html.fromstring(html.tostring(cell, encoding='unicode', with_tail=False))
    for el in clone.xpath('.//small[.//a[contains(@href,"Page:")]]|.//sup[.//a[starts-with(@href,"#cite_note-")]]'):
        el.drop_tree()
    for el in clone.xpath('.//br|.//p|.//div'):
        el.tail = ' ' + (el.tail or '')
    return words(clone.text_content())


def component_groups(texts, k):
    graph = {i: {i} for i in texts}
    by_phrase = defaultdict(set)
    for i, pair in texts.items():
        for seq in pair:
            for start in range(len(seq) - k + 1):
                by_phrase[tuple(seq[start:start + k])].add(i)
    for ids in by_phrase.values():
        for i in ids:
            graph[i].update(ids)
    labels = {}
    for i in sorted(graph):
        if i not in labels:
            todo = [i]
            while todo:
                j = todo.pop()
                if j not in labels:
                    labels[j] = i
                    todo.extend(graph[j])
    return labels


def ranks(texts):
    def grams(seq):
        s = ''.join(seq)
        return {s[i:i+3] for i in range(len(s)-2)}
    pairs = {k: (grams(a), grams(b)) for k, (a, b) in texts.items()}
    for key, (a, b) in pairs.items():
        scores = {j: 2 * len(a & c) / (len(a) + len(c)) for j, (_, c) in pairs.items()}
        other = max((i for i in scores if i != key), key=lambda i: (scores[i], i))
        yield key, scores[key], other, scores[other]


def section_boundaries(source, chunk):
    parts = re.findall(r'<section begin="(\d+)"\s*/>(.*?)<section end="(\d+)"\s*/>', source, re.S)
    return ' '.join(b + '-' + e for b, c, e in parts if strip_wiki(c) == chunk)


def audit(local, links, cache, out=None):
    check(hashlib.sha256(links.read_bytes()).hexdigest() == LOCK, 'A1 inventory')
    with links.open(encoding='utf-8') as src:
        items = list(csv.DictReader(src))
    train = {r['id']: r for r in map(json.loads, (local/'meyer-train.jsonl').read_bytes().splitlines())}
    lund = {r['id']: r for r in map(json.loads, (local/'lund.jsonl').read_bytes().splitlines())}
    check(len(train) == 484 and len(lund) == len(items) == 71, 'inventory')
    check(all(r['split'] == 'train' for r in train.values()), 'only train')
    comp = json.loads((local/'raw/lund.json').read_bytes())['parse']
    check(comp['revid'] == 164492, 'comparison')
    rows = html.fromstring(comp['text']['*']).xpath('//tr[td]')
    pages = get_pages(cache)
    fragments, seen, texts = [], set(), {}
    for entry in items:
        i = int(entry['id'])
        check(i in train and i in lund, 'training link', i)
        check(' '.join(t[1] for t in train[i]['fragments']) == entry['print_locator'], 'print locator')
        a, b = rows[int(entry['table_row']) - 1].xpath('./td')[-2:]
        texts[i] = tokens(a), tokens(b)
        for side, cell, text in [('lund', a, lund[i]['lund_de']), ('print', b, train[i]['de'])]:
            parts = pieces(cell)
            frozen = pieces(cell, drop_sup=True)
            check(' '.join(t[1] for t in parts) == entry[side + '_locator'], i, 'label')
            check(''.join(t[2] for t in frozen) == compact(text), i, 'A1 rendering')
            for (name, label, chunk), (_, _, old) in zip(parts, frozen, strict=True):
                check(chunk and name in pages, i, name)
                seen.add(name)
                folio = re.fullmatch(r'Page:MS A.4º.2 (\d+[rv])\.jpg', name)
                check((side == 'lund') == bool(folio), i, side)
                mismatch = bool(folio and folio[1] != label.split('.')[0])
                status = page_match(pages[name], label, chunk)
                fragments.append(dict(id=i, side=side, page=name, label=label, status=status,
                                      folio_mismatch=mismatch, sup_loss=old != chunk,
                                      boundaries=section_boundaries(pages[name], chunk)))
    check(seen == set(pages), 'page coverage')
    notes = [r for r in map(json.loads, (local/'notes.jsonl').read_bytes().splitlines())
             if r['id'] in texts and re.search(r'\bLund\b', r['text'], flags=re.I)]
    check([(r['id'], r['note']) for r in notes] == [
        (1110, 'cite_note-343'), (1159, 'cite_note-354'), (1186, 'cite_note-363')], 'note set')
    rank_data = list(ranks(texts))
    grouped = {k: component_groups(texts, k) for k in (6, 8, 10, 12)}
    if out:
        out.mkdir(mode=0o700)
        with (out / 'fragments.csv').open('x', encoding='utf-8', newline='') as dest:
            w = csv.DictWriter(dest, fieldnames=list(fragments[0]))
            w.writeheader()
            w.writerows(fragments)
        with (out / 'groups.csv').open('x', encoding='utf-8', newline='') as dest:
            writer = csv.writer(dest)
            writer.writerow(['id', 'dice', 'rival', 'rival_dice'] + [f'g{k}' for k in grouped])
            for i, score, rival, other in rank_data:
                writer.writerow([i, score, rival, other] + [labels[i] for labels in grouped.values()])
    margins = [s - t for i, s, j, t in rank_data]
    return dict(
        paired_rows=len(texts),
        lund_note_mentions=len(notes),
        pages=len(seen),
        fragments={side: dict(Counter(r['status'] for r in fragments if r['side'] == side))
                   for side in ('lund', 'print')},
        exceptions=dict(Counter(r['boundaries'] for r in fragments if r['status'] in {'part', 'page_only'})),
        label_disagreements=sum(r['folio_mismatch'] for r in fragments),
        a1_superscript_loss=sum(r['sup_loss'] for r in fragments),
        unique_top1=sum(m > 0 for m in margins),
        ties_for_top1=sum(m == 0 for m in margins),
        group_size_histograms={k: dict(sorted(Counter(Counter(v.values()).values()).items()))
                               for k, v in grouped.items()},
    )


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('local', type=Path)
    ap.add_argument('links', type=Path)
    ap.add_argument('cache', type=Path)
    ap.add_argument('--out', type=Path)
    print(json.dumps(audit(**vars(ap.parse_args())), indent=2))

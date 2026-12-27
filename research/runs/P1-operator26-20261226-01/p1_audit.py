"""Reproduce the two candidate pools without exporting their text."""
import csv
import hashlib
import html
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'data'))
from inventory import Cells

SOURCES = [(166314, 'Sigmund ain Ringeck', 'ringeck', 'LSAugsburg', 'LSTrosclaira'),
           (168409, 'Pseudo-Peter von Danzig', 'danzig', 'LSKrakow', 'LSWinslow')]
# Editorial windows beginning at the four DEV-02 leads, through the preceding
# row of the next lead or the end of continuous commentary. No automatic labels.
WINDOWS = [(105, 121), (106, 123), (107, 124), (116, 127), (122, 134)]


def require(test, note):
    if not test:
        raise ValueError(note)


def letter_count(s):
    return sum(map(str.isalpha, s))


def markers(fragment):
    table = Cells()
    require('⁂' not in fragment, 'choose another sentinel')
    # Preserve the inventory's actual small-print, citation and whitespace rules.
    table.feed('<td id="LSExample">' + re.sub(r'<br\s*/?>', '⁂', fragment) + '</td>')
    v = table.cells['LSExample']
    return sum(1 for i, c in enumerate(v) if c == '⁂' and i > 0 and i+1 < len(v)
               and v[i-1].isalpha() and v[i+1].isalpha())


def folios(raw):
    labels = re.findall(r'href="[^"]*/wiki/Page:[^"]*">([0-9]+[rv](?:\.\d+)?)</a>', raw)
    require(labels and len(labels) == raw.count('/wiki/Page:'), 'page marker changed')
    return labels


def run(folder):
    with (ROOT / 'data/candidates.csv').open() as f:
        candidates = list(csv.DictReader(f))
    hashes = {name: h for h, name in (line.split() for line in
              (ROOT / 'data/expanded-output.sha256').read_text().splitlines())}
    with (ROOT / 'data/goliath-folios.csv').open() as f:
        check = {(int(k), row['folio']) for row in csv.DictReader(f)
                 for k in row['krakow_section_rows'].split()}
    output = {}
    for j, (rev, title, work, de, en) in enumerate(SOURCES):
        obj = json.loads((folder / f'{rev}.json').read_text())['parse']
        require((obj['revid'], obj['title']) == (rev, title), 'revision or title drift')
        page = obj['text']['*']
        c = Cells()
        c.feed(page)
        cells = c.cells
        raw = dict(re.findall(r'<td [^>]*?id="([^"]*)"[^>]*>(.*?)</td>', page, re.S))
        selected = [r for r in candidates if r['revision'] == str(rev)]
        all_rows = sorted(int(k[len(de):]) for k in cells if k.startswith(de) and k != de+'0')
        found = [i for i in all_rows if min(letter_count(cells[k+str(i)]) for k in (de,en)) >= 50]
        require(found == [int(r['row']) for r in selected], 'selection drift')
        payload = hashlib.sha256()
        sides = set()
        metadata = {}
        for r in selected:
            a, b = r['de_cell'], r['en_cell']
            i = int(r['row'])
            require((a,b) == (de+str(i), en+str(i)), 'unexpected column')
            for k, s in [(a,'de'),(b,'en')]:
                require(letter_count(cells[k]) == int(r[s+'_letters']), 'cell drift')
            row = dict(id=a, en_cell=b, de=cells[a], en=cells[b], url=r['url'], status=r['status'])
            payload.update((json.dumps(row,ensure_ascii=False)+'\n').encode())
            loc = folios(raw[a])
            for label in loc:
                side = label.split('.')[0].zfill(4)
                sides.add(side)
                if j == 1:
                    require((i,side) in check, 'Krakow locator mismatch')
            sup = [html.unescape(x) for x in re.findall(r'<sup>([^<]*)</sup>', raw[a])]
            metadata[i] = dict(folios=loc, break_joins=markers(raw[a]),
                               dropped_sup_segments=sum(bool(letter_count(s)) for s in sup),
                               dropped_sup_letters=sum(map(letter_count, sup)))
        digest = payload.hexdigest()
        require(digest == hashes[work+'-review.jsonl'], 'review pool mismatch')
        windows = {}
        for (x,y), end in zip(WINDOWS, WINDOWS[1:]):
            w = range((x,y)[j], end[j])
            windows[f'{x}-{y}'] = dict(first=w.start, last=w.stop-1,
                excluded=[i for i in w if i not in metadata],
                begin=folios(raw[de+str(w.start)])[0], end=folios(raw[de+str(w.stop-1)])[-1])
        result = dict(revision=rev, frozen_queue_sha256=digest, retained=len(found),
                      sides=len(sides), windows=windows, eligible=0)
        for k in ('break_joins', 'dropped_sup_segments', 'dropped_sup_letters'):
            result[k] = dict(count=sum(v[k] for v in metadata.values()),
                             rows=[i for i,v in metadata.items() if v[k]])
        if j == 1:
            prose = ' '.join(html.unescape(re.sub('<[^>]*>', ' ', page)).split())
            require('Kraków only' in cells['LSRasmusson0'] and 'Flawed' in cells['LSRasmusson0']
                    and 'with occasional references to the Rome' in prose, 'review provenance')
            missing = [i for i in found if letter_count(cells['LSRasmusson'+str(i)]) < 50]
            result['rasmusson'] = dict(at_least_50=len(found)-len(missing), below_50=missing,
                                       provenance_conflict=True)
        output[work] = result
    return output


if __name__ == '__main__':
    print(json.dumps(run(Path(sys.argv[1])), indent=2))

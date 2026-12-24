"""Private review queue and public locator metadata. No training export."""
import hashlib
import json
import re
from collections import Counter

from expand import RAW, OUT, HERE, Cells, plain


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def articles(name):
    html = (RAW/name).read_text()
    return [plain(p) for p in re.findall(r'<p class="dta-p">(.*?)</p>', html, re.S)]


def folios(rows, side):
    text = ' '.join(r[side] for r in rows)
    parts = re.split(r'\(([a-c][1-4][rv])\)', text)
    if parts[0].strip() or len(set(parts[1::2])) != 19 or len(parts) != 39:
        raise ValueError('Check Luther signatures')
    return dict(zip(parts[1::2], parts[2::2], strict=True))


def main():
    hashes = {name: h for line in (HERE/'expanded-output.sha256').read_text().splitlines()
              for h, name in [line.split()]}
    queue = []
    for work in ('ringeck', 'danzig', 'luther', 'twelve'):
        path = OUT/f'{work}-review.jsonl'
        if digest(path) != hashes[path.name]:
            raise ValueError(work)
        rows = list(map(json.loads, path.read_text().splitlines()))
        if work == 'luther':
            de, en = (folios(rows, k) for k in ('de', 'en'))
            if list(de) != list(en):
                raise ValueError('Unpaired signatures')
            rows = [dict(id=k, de=v, en=en[k], status='check_pdf_boundary') for k,v in de.items()]
        if work == 'twelve':
            source, target = articles('twelve-de'), articles('twelve')
            if source[-12:] != [r['de'] for r in rows] or target[-12:] != [r['en'] for r in rows]:
                raise ValueError('Edition drift')
            pre = source[-14]
            cuts = [0, pre.index('Es sein vil'), pre.index('Zum ersten ist das'),
                    pre.index('Zům andern', pre.index('Zum ersten ist das')), len(pre)]
            for i, t in enumerate(target[-16:-12]):
                rows.append(dict(id=f'preface{i+1}', de=pre[cuts[i]:cuts[i+1]], en=t,
                                 status='different_editions'))
        for r in rows:
            queue.append(dict(r, work=work, group='liechtenauer' if work in ('danzig','ringeck') else work, eligible=False))
    for a,b in [(105,121),(106,123),(107,124),(116,127)]:
        pair = [r for r in queue if r['id'] in (f'LSAugsburg{a}', f'LSKrakow{b}')]
        if len(pair) != 2:
            raise ValueError('Missing paired gloss')
        for r in pair:
            r['verse_link'] = f'{a}-{b}'
    path = OUT/'expanded-review-v2.jsonl'
    path.write_text(''.join(json.dumps(r, ensure_ascii=False)+'\n' for r in queue))
    raw = RAW/'Pseudo-Peter_von_Danzig.html'
    if digest(raw) != '7e8d062d471ca29e4742a33572b66f0a8b8d15c9adbd35b8058b710fcc964946':
        raise ValueError('Recheck witness and credits')
    cells = Cells()
    cells.feed(raw.read_text())
    links = {}
    for prefix, total in [('MF',107), ('SS',113)]:
        if 'Rome only' not in cells.cells[prefix+'Cheney0']:
            raise ValueError('Translator drift')
        links[prefix] = [i for i in range(1,total+1) if all(
            sum(c.isalpha() for c in cells.cells[prefix+k+str(i)]) >= 50 for k in ('Rome','Cheney'))]
    print(json.dumps(dict(queue_sha256=digest(path), works=Counter(r['work'] for r in queue),
                          raw={k:digest(RAW/k) for k in ('twelve','twelve-de',raw.name)},
                          rome_locator_only=links, rows=[dict(
                              work=r['work'], id=r['id'], en_cell=r.get('en_cell'),
                              verse=r.get('verse_link'), de_words=len(r['de'].split()),
                              en_words=len(r['en'].split())) for r in queue]), indent=2))


if __name__ == '__main__':
    main()

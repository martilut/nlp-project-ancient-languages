"""Generate a metadata-only inventory from two saved Wiktenauer HTML pages."""
import csv
from html.parser import HTMLParser
from pathlib import Path
import sys

class Cells(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = {}
        self.depth = self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in ('td','th'):
            if self.depth:
                self.depth += 1
            elif (key := dict(attrs).get('id','')).startswith(('LS', 'MFRome', 'MFCheney', 'SSRome', 'SSCheney')):
                self.key = key
                self.depth = 1
                self.words = []
        if self.depth and tag in ('small','sup','script','style'):
            self.skip += 1

    def handle_endtag(self, tag):
        if not self.depth:
            return
        if tag in ('small','sup','script','style'):
            self.skip = max(0,self.skip-1)
        if tag in ('td','th'):
            self.depth -= 1
            if not self.depth:
                assert self.key not in self.cells
                self.cells[self.key] = ' '.join(''.join(self.words).split())
                self.skip = 0

    def handle_data(self, text):
        if self.depth and not self.skip:
            self.words.append(text)

def inventory(folder):
    for name, rev, de, en in [
        ('Sigmund_ain_Ringeck','166314','LSAugsburg','LSTrosclaira'),
        ('Pseudo-Peter_von_Danzig','168409','LSKrakow','LSWinslow')]:
        html = (folder / (name+'.html')).read_text(encoding='utf-8')
        if 'oldid='+rev not in html:
            raise ValueError('Check page revision and column licenses before updating '+name)
        parser = Cells()
        parser.feed(html)
        cells = parser.cells
        ids = sorted(int(k[len(de):]) for k in cells if k.startswith(de) and k != de+'0')
        assert ids and en+'0' in cells
        for i in ids:
            a,b = de+str(i),en+str(i)
            sizes = [sum(c.isalpha() for c in cells[k]) for k in (a,b)]
            if min(sizes) >= 50:
                yield [name,rev,i,a,b,*sizes,'unreviewed_composite_english',
                       'https://www.wiktenauer.com/index.php?oldid='+rev+'#'+a]

if __name__ == '__main__':
    rows = list(inventory(Path(sys.argv[1])))
    out = csv.writer(sys.stdout,lineterminator='\n')
    out.writerow('work revision row de_cell en_cell de_letters en_letters status url'.split())
    out.writerows(rows)

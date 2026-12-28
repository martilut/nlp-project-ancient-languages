"""Parse CorpusSearch results keeping ORTHO and its immediately dominating POS."""
from collections import Counter
import re
from pathlib import Path


def trees(raw):
    for tree in re.findall(r'(?ms)^\( .*?^\s*\(ID [^()]+\)\)', raw):
        stack = []
        sentence = []
        for m in re.finditer(r'\(\s*([^\s()]+)?|\)|[^()\s]+',tree):
            s = m[0]
            if s.startswith('('):
                stack.append(m[1])
            elif s == ')':
                stack.pop()
            elif stack[-1]=='ORTHO' and not s.startswith('*') and s!='0':
                sentence.append((s,stack[-2]))
        if stack:
            raise ValueError('Unbalanced tree')
        yield sentence


if __name__ == '__main__':
    counts = Counter()
    n = 0
    for p in sorted(Path('data/chlg').glob('*.out')):
        raw = p.read_text()
        rows = list(trees(raw))
        if len(rows)!=int(raw.splitlines()[-2].split('/')[0]):
            print(p,len(rows),raw.splitlines()[-2])
        counts.update(t for row in rows for _,t in row)
        n += len(rows)
    print(n, counts.most_common(48))

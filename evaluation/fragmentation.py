"""Source fragmentation using the actual tokenizer in a worker's environment."""
import unicodedata


def words(s):
    w=[]
    for c in s:
        if c.isalpha() or (w and unicodedata.category(c).startswith('M')):
            w.append(c)
        elif w:
            yield ''.join(w)
            w=[]
    if w:
        yield ''.join(w)


def measure(text,encode):
    sizes=[len(encode(' '+w)) for w in words(text)]
    if not sizes:
        raise ValueError('No lexical words')
    return dict(split_pct=100*sum(n>1 for n in sizes)/len(sizes),
                fertility=sum(sizes)/len(sizes))

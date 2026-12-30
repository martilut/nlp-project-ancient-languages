"""Recover caret features only for training rows and check token alignment."""
import json
from pathlib import Path
import sys
from .prepare import sentences, OUT


def main(root):
    cache = {}
    with (OUT/'train.jsonl').open() as src, (OUT/'morph.jsonl').open('w') as dst:
        for line in src:
            (name, i), words, _ = json.loads(line)
            if name not in cache:
                raw = (root/'texts-ENHG'/name).read_text(encoding='utf-8-sig')
                cache[name] = list(sentences(raw, morphology=True))
            tokens, labels = zip(*cache[name][i])
            assert list(tokens) == words
            print(json.dumps(labels), file=dst)


if __name__ == '__main__':
    main(Path(sys.argv[1]))

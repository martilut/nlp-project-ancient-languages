"""Continue Qwen byte BPE on the two sides of the frozen Meyer training split."""
import json
from pathlib import Path
import sys
from tokenizers import Tokenizer
from translation.fit import load

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'course/tokenization'))
from continued import extend


def build(path):
    train,_=load()
    config=json.loads(path.read_text())
    # Reserve existing special IDs before continued.extend appends its merges.
    vocab=config['model']['vocab']
    for entry in config['added_tokens']:
        assert entry['id']==len(vocab)
        vocab[entry['content']]=entry['id']
    base=Tokenizer.from_str(json.dumps(config))
    assert base.get_vocab()==Tokenizer.from_file(str(path)).get_vocab()
    texts=[r[k] for r in train for k in ('de','en')]
    _,tok=next(extend(base,texts,[128]))
    for text in texts:
        assert tok.decode(tok.encode(text).ids)==text
    print(len(vocab),tok.get_vocab_size())
    tok.save('data/local/continued.json')


if __name__=='__main__':
    build(Path(sys.argv[1]))

"""Rebuild views with the dev references removed and verify the actual input tokens."""
from pathlib import Path
import tempfile,json,sys
from transformers import AutoTokenizer
from fit import inputs,attach,encode,example,records,prompt,ORIGINAL
from prepare import OUT,generate,weapon,grams,words,PATTERN

def main(tokenizer):
    train,dev=inputs()
    dev=[{k:r[k] for k in ('id','de','chapter')} for r in dev]
    with tempfile.TemporaryDirectory() as d:
        other=Path(d)/'views'
        generate(other,train,dev)
        assert sorted(p.name for p in other.iterdir())==sorted(p.name for p in OUT.iterdir())
        for p in other.iterdir():
            assert p.read_bytes()==(OUT/p.name).read_bytes()
    originals={r['id']:r for r in train}
    for split,rows in [('train',train),('dev',dev)]:
        views=records(split+'.jsonl')
        for q in rows:
            v=views[q['id']]
            assert set(v)=={'id','de','weapon','glossary','examples','excluded'}
            assert len(v['examples'])<=2 and len(v['glossary'])<=8
            for key in v['examples']:
                m=originals[key]
                assert key!=q['id'] and weapon(m)==weapon(q)
                a,b=words(m['de']),words(q['de'])
                assert not grams(a,8)&grams(b,8)
                ga,gb=grams(a,4),grams(b,4)
                assert len(ga&gb)<.55*min(len(ga),len(gb))
    tok=AutoTokenizer.from_pretrained(tokenizer,local_files_only=True)
    assert tok.is_fast and tok.eos_token_id==151645
    for mode in ('02','03','04'):
        attach(train,dev,mode)
        count=emphasis=longest=0
        for r in train:
            x,y,w=example(tok,r,mode=='04')
            src=encode(tok,r,True,False)[0]
            target=tok(r['en'],add_special_tokens=False)['input_ids']+[tok.eos_token_id]
            assert x==src+target and y==[-100]*len(src)+target
            if mode=='04':
                assert not r['context'] and r['spans']==[list(m.span()) for m in PATTERN.finditer(r['en'])]
                assert w[:len(src)]==[0.]*len(src) and set(w[len(src):])<={1.,1.5} and w[-1]==1.
                emphasis+=w.count(1.5)
            longest=max(longest,len(x))
            count+=len(x)
        longest_dev=max(len(encode(tok,r,True,False)[0]) for r in dev)
        assert max(longest,longest_dev+896)<=32768
        print(json.dumps(dict(mode=mode,total_train_tokens=count,max_train_tokens=longest,max_dev_prompt=longest_dev,weighted_tokens=emphasis)))
    print('PASS: identical without dev English, no self or near-duplicate examples, all target masks and lengths checked.')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('Use regular Python for validation')
    main(sys.argv[1])

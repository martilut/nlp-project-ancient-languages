"""Train only on train/dev. Freeze checkpoint hashes before blind prediction."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import random
import time

import torch
from torch import nn
from torch.nn.utils.rnn import pad_sequence, pack_padded_sequence, pad_packed_sequence
from transformers import AutoModel, AutoTokenizer

DATA = Path('data/local')
OUT = Path('results/pos')
SEEDS = (7,42,123)
DIGEST = dict(train='9a5670e7b7c0bacbc5f1eecbfbddce8dfd59ba60ba48d165b96d66b720388827',
              dev='f04c2231b534f69620c6c0304fc95c5bbea143fa9e0ec3cb75212fe3e1926f6f',
              blind='d988bbc9cd03d08015ddf0068aa701516bb0f8ec37e3a118fd1eee0cb573233b')


def read(split):
    raw=(DATA/(split+'.jsonl')).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIGEST[split]:
        raise ValueError('Split mismatch')
    return list(map(json.loads,raw.splitlines()))


def vocab(rows):
    words=Counter(w.casefold() for _,ws,_ in rows for w in ws)
    chars=sorted({c for _,ws,_ in rows for w in ws for c in w})
    tags=sorted({t for _,_,ts in rows for t in ts})
    return ({w:i+2 for i,w in enumerate(w for w,n in words.items() if n>=2)},
            {c:i+2 for i,c in enumerate(chars)},tags)


def encode(rows, voc):
    words,chars,tags=voc
    labels={t:i for i,t in enumerate(tags)}
    result=[]
    for _,ws,ts in rows:
        matrix=[]
        for i,w in enumerate(ws):
            ids=[chars.get(c,1) for c in w[:24]]
            matrix.append([words.get(w.casefold(),1),labels.get(ts[i],-1) if ts else -1]+ids+[0]*(24-len(ids)))
        result.append(torch.tensor(matrix))
    return result


@torch.no_grad()
def features(rows, tok, model):
    pieces={}
    sequences=[]
    for i,(_,words,_) in enumerate(rows):
        seq,ends=[],[]
        for j,w in enumerate(words):
            piece=(' ' if j else '')+w
            if piece not in pieces:
                pieces[piece]=tok.encode(piece,add_special_tokens=False)
            assert pieces[piece]
            seq.extend(pieces[piece])
            ends.append(len(seq)-1)
        sequences.append((len(seq),i,seq,ends))
    sequences.sort()
    result=[None]*len(rows)
    hidden=[]
    hook=model.layers[23].register_forward_hook(lambda m,inps,y:hidden.append(y[0] if isinstance(y,tuple) else y))
    try:
        for start in range(0,len(rows),24):
            batch=sequences[start:start+24]
            x=pad_sequence([torch.tensor(r[2]) for r in batch],batch_first=True,padding_value=tok.pad_token_id).cuda()
            model(input_ids=x,attention_mask=x.ne(tok.pad_token_id),use_cache=False)
            layer=hidden.pop()
            assert layer.ndim==3 and layer.shape[-1]==2560
            for j,(_,i,_,ends) in enumerate(batch):
                result[i]=nn.functional.layer_norm(layer[j,ends].float(),(2560,)).half()
    finally:
        hook.remove()
    return result


class Tagger(nn.Module):
    def __init__(self,voc,context):
        super().__init__()
        words,chars,tags=voc
        self.word=nn.Embedding(len(words)+2,96,padding_idx=0)
        self.char=nn.Embedding(len(chars)+2,32,padding_idx=0)
        self.cnn=nn.Conv1d(32,64,3,padding=1)
        self.proj=nn.Linear(2560,160) if context else None
        self.drop=nn.Dropout(.3)
        self.lstm=nn.LSTM(320 if context else 160,160,bidirectional=True,batch_first=True)
        self.out=nn.Linear(320,len(tags))

    def forward(self,x,lengths,ctx):
        c=self.char(x[:,:,2:].flatten(0,1)).transpose(1,2)
        c=self.cnn(c).relu().amax(2).view(*x.shape[:2],64)
        z=[self.word(x[:,:,0]),c]
        if self.proj is not None:
            z.append(self.proj(ctx.float()).tanh())
        packed=pack_padded_sequence(self.drop(torch.cat(z,-1)),lengths,batch_first=True,enforce_sorted=False)
        h,_=self.lstm(packed)
        return self.out(self.drop(pad_packed_sequence(h,batch_first=True)[0]))


def batches(samples,features,seed=None):
    order=sorted(range(len(samples)),key=lambda i:len(samples[i]))
    if seed is not None:
        rng=random.Random(seed)
        for start in range(0,len(order),512):
            part=order[start:start+512]
            rng.shuffle(part)
            order[start:start+512]=part
    groups=[order[i:i+96] for i in range(0,len(order),96)]
    if seed is not None:
        rng.shuffle(groups)
    for ids in groups:
        lengths=[len(samples[i]) for i in ids]
        x=pad_sequence([samples[i] for i in ids],batch_first=True).cuda()
        ctx=pad_sequence([features[i] for i in ids],batch_first=True) if features else None
        yield ids,lengths,x,ctx


@torch.no_grad()
def predict(net,samples,ctx):
    net.eval()
    preds=[None]*len(samples)
    for ids,lens,x,f in batches(samples,ctx):
        logits=net(x,lens,f)
        if not torch.isfinite(logits).all():
            raise ValueError('Nonfinite predictions')
        for i,n,row in zip(ids,lens,logits.argmax(-1).cpu().tolist(),strict=True):
            preds[i]=row[:n]
    return preds


def fit(kind,seed,voc,train,dev,ctx):
    start=time.monotonic()
    torch.manual_seed(seed)
    net=Tagger(voc,kind=='qwen').cuda()
    opt=torch.optim.AdamW(net.parameters(),lr=.002)
    history=[]
    best=-1
    path=OUT/f'{kind}-{seed}.pt'
    for epoch in range(12):
        net.train()
        for ids,lens,x,f in batches(train,ctx.get('train'),seed*100+epoch):
            opt.zero_grad(set_to_none=True)
            logits=net(x,lens,f)
            mask=x[:,:,0]!=0
            loss=nn.functional.cross_entropy(logits[mask],x[:,:,1][mask])
            if not torch.isfinite(loss):
                raise ValueError('Nonfinite loss')
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(),5.,error_if_nonfinite=True)
            opt.step()
        pred=predict(net,dev,ctx.get('dev'))
        correct=sum(int((torch.tensor(y)==r[:,1]).sum()) for y,r in zip(pred,dev,strict=True))
        history.append(correct)
        print(kind,seed,epoch+1,correct,flush=True)
        if correct>best:
            best=correct
            torch.save(net.state_dict(),path)
            (OUT/f'{kind}-{seed}.dev.json').write_text(json.dumps(pred))
        if len(history)-history.index(best)>3:
            break
    return dict(correct=history,epoch=history.index(best)+1,seconds=time.monotonic()-start,
                sha256=hashlib.sha256(path.read_bytes()).hexdigest())


def main():
    start=time.monotonic()
    OUT.mkdir(parents=True,exist_ok=False)
    if hashlib.sha256(Path('model/config.json').read_bytes()).hexdigest()!='8ba006f74fecfaaeb392872a60f4a480e7ec9860153d2e1b769ec81f9a147f8a':
        raise ValueError('Expected Qwen3-4B')
    rows={s:read(s) for s in ('train','dev')}
    voc=vocab(rows['train'])
    train,dev=[encode(rows[s],voc) for s in ('train','dev')]
    (OUT/'tags.json').write_text(json.dumps(voc[2]))
    tok=AutoTokenizer.from_pretrained('model')
    model=AutoModel.from_pretrained('model',dtype=torch.bfloat16).cuda().eval()
    ctx={s:features(rows[s],tok,model) for s in ('train','dev')}
    meta=dict(extraction_seconds=time.monotonic()-start,models={})
    for kind in ('qwen','char'):
        for seed in SEEDS:
            meta['models'][f'{kind}-{seed}']=fit(kind,seed,voc,train,dev,ctx if kind=='qwen' else {})
            (OUT/'training.json').write_text(json.dumps(meta,indent=2))
    meta['primary']='qwen'
    meta['seconds_to_freeze']=time.monotonic()-start
    (OUT/'freeze.json').write_text(json.dumps(meta,indent=2))
    print('frozen',hashlib.sha256((OUT/'freeze.json').read_bytes()).hexdigest(),flush=True)
    blind=read('blind')
    assert all(r[2] is None for r in blind)
    samples=encode(blind,voc)
    held=features(blind,tok,model)
    for name,item in meta['models'].items():
        path=OUT/(name+'.pt')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==item['sha256']
        net=Tagger(voc,name.startswith('qwen')).cuda()
        net.load_state_dict(torch.load(path,weights_only=True))
        pred=predict(net,samples,held if name.startswith('qwen') else None)
        (OUT/(name+'.blind.json')).write_text(json.dumps(pred))
    print('done',time.monotonic()-start,torch.cuda.max_memory_allocated(),flush=True)


if __name__=='__main__':
    main()

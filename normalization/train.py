"""Train a character edit model, score dev only, keep model and text local."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
import json
import random
import re
import sys
import time

import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'data'))
from ridges_dev import OUT, distance


def align(x, y):
    """Minimum-edit alignment with inserted letters attached to a source position."""
    dp = [list(range(len(y)+1))]
    for i, a in enumerate(x,1):
        row = [i]
        for j, b in enumerate(y,1):
            row.append(min(dp[-1][j-1]+(a!=b), row[-1]+1, dp[-1][j]+1))
        dp.append(row)
    i,j = len(x),len(y)
    edits = [''] * i
    while i or j:
        if i and j and dp[i][j]==dp[i-1][j-1]+(x[i-1]!=y[j-1]):
            edits[i-1] = y[j-1]+edits[i-1]
            i,j = i-1,j-1
        elif i and dp[i][j]==dp[i-1][j]+1:
            i-=1
        else:
            at = max(0,i-1)
            edits[at] = y[j-1]+edits[at]
            j-=1
    assert ''.join(edits)==y
    return [None if a==b else b for a,b in zip(x,edits)]


def samples(pairs):
    for i,(x,y) in enumerate(pairs):
        left = pairs[i-1][0][-5:] if i else ''
        right = pairs[i+1][0][:5] if i+1<len(pairs) else ''
        yield x,y,left.rjust(5)+'^'+x+'$'+right.ljust(5)


def read(corpus,split):
    assert split in ('train','dev')
    text = (OUT/f'{corpus}-{split}.tsv').read_text()
    return [r for s in re.split(r'\n\s*\n',text.strip())
            for r in samples([l.split('\t') for l in s.splitlines()])]


def network(chars,labels):
    return nn.Sequential(nn.Embedding(len(chars)+1,32,padding_idx=0),
                         Transpose(),nn.Conv1d(32,64,5,padding=2),nn.GELU(),
                         nn.Conv1d(64,64,5,padding=2),nn.GELU(),nn.Dropout(0.1),
                         nn.Conv1d(64,64,5,padding=2),nn.GELU(),
                         nn.Conv1d(64,len(labels),1))


class BiLSTM(nn.Module):
    """Match the CNN edit interface while masking padded suffixes."""
    def __init__(self, chars, labels):
        super().__init__()
        self.embedding = nn.Embedding(len(chars)+1, 32, padding_idx=0)
        self.encoder = nn.LSTM(32, 64, batch_first=True, bidirectional=True)
        self.out = nn.Sequential(nn.Dropout(.1), nn.Linear(128, len(labels)))

    def forward(self, x):
        # Spaces and the terminal marker are training symbols. Unknown characters
        # inside a passage must not shorten the sequence.
        positions = torch.arange(1, x.size(1)+1, device=x.device)
        lengths = ((x != 0)*positions).amax(1).clamp_min(1).cpu()
        seq = nn.utils.rnn.pack_padded_sequence(
            self.embedding(x), lengths, batch_first=True, enforce_sorted=False)
        enc, _ = self.encoder(seq)
        h, _ = nn.utils.rnn.pad_packed_sequence(enc, batch_first=True, total_length=x.size(1))
        return self.out(h).transpose(1, 2)


class Transpose(nn.Module):
    def forward(self,x):
        return x.transpose(1,2)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--corpus',choices=['ridges','anselm'],default='ridges')
    parser.add_argument('--arch',choices=['cnn','bilstm'],default='cnn')
    parser.add_argument('--seed',type=int,default=42)
    parser.add_argument('--run',required=True)
    parser.add_argument('--device',default='auto',help='Any PyTorch device, or auto')
    parser.add_argument('--threads',type=int,help='Optional CPU thread count')
    args=parser.parse_args()
    if args.device=='auto':
        args.device='cuda' if torch.cuda.is_available() else 'cpu'
    if not re.fullmatch('[A-Za-z0-9_-]+',args.run):
        parser.error('Invalid run ID')
    folder=OUT/args.run
    folder.mkdir(exist_ok=False)
    torch.manual_seed(args.seed)
    if args.threads:
        torch.set_num_threads(args.threads)
    start=time.monotonic()
    train,dev=[read(args.corpus,s) for s in ['train','dev']]
    counts=defaultdict(Counter)
    chars={c:i+1 for i,c in enumerate(sorted(set(''.join(t for _,_,t in train))))}
    edits=[]
    for x,y,_ in train:
        counts[x][y]+=1
        edits.append(align(x,y))
    labels=list(dict.fromkeys(v for seq in edits for v in seq))
    codes={c:i for i,c in enumerate(labels)}
    lookup={x:v.most_common(1)[0][0] for x,v in counts.items()}
    model=(BiLSTM if args.arch=="bilstm" else network)(chars,labels).to(args.device)
    opt=torch.optim.AdamW(model.parameters(),lr=.004)
    def encode(texts):
        width=max(map(len,texts))
        return torch.tensor([[chars.get(c,0) for c in t]+[0]*(width-len(t)) for t in texts],device=args.device)
    rng=random.Random(args.seed)
    indices=list(range(len(train)))
    for epoch in range(6):
        rng.shuffle(indices)
        loss_sum=0.
        for start_i in range(0,len(indices),256):
            batch=indices[start_i:start_i+256]
            z=encode([train[i][2] for i in batch])
            target=torch.tensor([[-100]*6+[codes[v] for v in edits[i]]+
                                [-100]*(z.size(1)-6-len(edits[i])) for i in batch],device=args.device)
            opt.zero_grad()
            loss=nn.functional.cross_entropy(model(z),target)
            loss.backward()
            opt.step()
            loss_sum+=loss.item()*len(batch)
        print(epoch+1,loss_sum/len(train),flush=True)
    model.eval()
    torch.save(dict(arch=args.arch,state=model.state_dict(),labels=labels,chars=chars,lookup=lookup),
               folder/'model.pt')

    @torch.no_grad()
    def infer(rows):
        for i in range(0,len(rows),256):
            batch=rows[i:i+256]
            ids=model(encode([t for _,_,t in batch])).argmax(1).tolist()
            for (x,y,_),seq in zip(batch,ids):
                out=''.join(c if labels[k] is None else labels[k] for c,k in zip(x,seq[6:])) or x
                yield x,y,out,lookup.get(x,out)

    pred=list(infer(dev))
    result=dict(arch=args.arch,device=args.device,threads=torch.get_num_threads(),train=len(train),dev=len(dev),seed=args.seed,torch=str(torch.__version__),
                parameters=sum(p.numel() for p in model.parameters()))
    for name,i in [(args.arch,2),('dictionary_'+args.arch,3)]:
        result[name]=dict(accuracy=100*sum(r[i]==r[1] for r in pred)/len(pred),
                          cer=100*sum(distance(r[i],r[1])/len(r[1]) for r in pred)/len(pred))
    (folder/'dev.json').write_text(json.dumps(pred))
    # Mechanical drift probe. The references contain English, never normalization gold.
    terms=Counter()
    changed=Counter()
    with (folder/'meyer-normalized.jsonl').open('w') as f:
        for r in map(json.loads,(OUT/'meyer-dev.jsonl').read_text().splitlines()):
            pieces=re.split(r'(\s+)',r['de'])
            for j,(word,_,_,norm) in enumerate(infer(list(samples([(w,'') for w in pieces[::2]])))):
                key=word.strip('.,/;:!?').casefold()
                if key in {'zornhauw','sterck','winden','ochs','hauw','oberhauw','schwerdt','ort'}:
                    terms[key]+=1
                    changed[key]+=word!=norm
                pieces[j*2]=norm
            print(json.dumps(dict(id=r['id'],de=''.join(pieces))),file=f)
    result.update(seconds=time.monotonic()-start,term_counts=terms,changed=changed)
    print(json.dumps(result,indent=2))
    (folder/'summary.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()

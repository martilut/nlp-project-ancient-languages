"""Five independent Table 3 style partitions. No document-model checkpoints."""
import json
import random
import time

import torch
from torch import nn
from transformers import BertTokenizerFast, get_linear_schedule_with_warmup

from .adapt import Tagger, backbone, digest, groups, labels, predict, tokenize
from .reconstruct import ROOT, SEEDS
from .train import OUT, vocab


def read_part(key, seed=None):
    assert key in ('train','dev','blind','chlg')
    manifest = json.loads((ROOT/'manifest.json').read_text())
    path = ROOT/(f'{seed}-{key}.jsonl' if seed else 'chlg.jsonl')
    spec = manifest[str(seed)][key] if seed else manifest[key]
    assert digest(path)==spec['sha256']
    return list(map(json.loads, path.read_text().splitlines()))


def fit(seed, extra, tok):
    start = time.monotonic()
    torch.manual_seed(42)
    folder = OUT/f'{seed}-{extra}'
    folder.mkdir(parents=True)
    train, dev = read_part('train',seed), read_part('dev',seed)
    tags = vocab(train)[2]
    mapping = {t:i for i,t in enumerate(tags)}
    mapping[None] = -100
    def batches(rows):
        return list(groups(tokenize(rows,tok,True),2048))
    def encode(rows):
        return batches(rows), [[t if t in mapping else None for t in tags] for _,_,tags in rows]
    tr, targets = encode(train)
    dv = batches(dev)
    aux = []
    if extra:
        aux, other = encode(read_part('chlg'))
    net = Tagger(backbone(True),len(tags),0).cuda()
    opt = torch.optim.AdamW([dict(params=net.base.parameters(),lr=3e-5),
            dict(params=[p for k,p in net.named_parameters() if not k.startswith('base.')],lr=.002)],fused=True)
    # One auxiliary pass first, followed by identical target-only schedules.
    phases = ([(1,aux,other)] if extra else []) + [(10,tr,targets)]
    loss_fn = nn.CrossEntropyLoss()
    history = []
    path = folder/'best.pt'
    steps = 0
    for epochs, data, gold in phases:
        if data is tr:
            opt.state.clear()
        for g in opt.param_groups:
            g['lr'] = g.get('initial_lr',g['lr'])
        total = epochs*len(data)
        sched = get_linear_schedule_with_warmup(opt,int(.06*total),total)
        torch.manual_seed(42)
        for epoch in range(epochs):
            net.train()
            order = data.copy()
            random.Random(4200+epoch).shuffle(order)
            for batch in order:
                y = labels(batch,gold,mapping)
                if (y==-100).all():
                    continue
                opt.zero_grad(set_to_none=True)
                output,_ = net(batch,tok.pad_token_id)
                loss_fn(output.transpose(1,2),y).backward()
                nn.utils.clip_grad_norm_(net.parameters(),1.,error_if_nonfinite=True)
                opt.step()
                sched.step()
                steps += 1
            if data is not tr:
                continue
            pred = predict(net,dv,tok.pad_token_id,dev)
            score = sum(tags[p]==t for seq,row in zip(pred,dev,strict=True)
                        for p,t in zip(seq,row[2],strict=True))
            if not history or score>max(history):
                torch.save(net.state_dict(),path)
                (folder/'dev.json').write_text(json.dumps(pred))
            history.append(score)
    meta = dict(name='proxy',seed=seed,joint=extra,correct=history,tags=tags,steps=steps,
                epoch=history.index(max(history))+1,checkpoint=digest(path),seconds=time.monotonic()-start)
    freeze = folder/'freeze.json'
    freeze.write_text(json.dumps(meta))
    print(seed,extra,history,digest(freeze),flush=True)
    net.load_state_dict(torch.load(path,weights_only=True,map_location='cpu'))
    blind = read_part('blind',seed)
    assert all(t is None for _,_,t in blind)
    (folder/'blind.json').write_text(json.dumps(predict(net,batches(blind),tok.pad_token_id,blind)))


if __name__ == '__main__':
    tokenizer = BertTokenizerFast.from_pretrained('model')
    for partition in SEEDS:
        for use_chlg in (0,1):
            fit(partition,use_chlg,tokenizer)

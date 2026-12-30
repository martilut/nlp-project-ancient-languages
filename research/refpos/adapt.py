"""Full GBERT or Qwen LoRA with a bidirectional tagging head."""
import hashlib
import json
from pathlib import Path
import random
import sys
import time

import torch
from torch import nn
from torch.nn.utils.rnn import pad_sequence, pack_padded_sequence, pad_packed_sequence
from transformers import AutoModel, AutoTokenizer, BertConfig, BertModel, BertTokenizerFast
from transformers import get_linear_schedule_with_warmup

from .train import read, DATA, OUT, vocab

MORPH = '1f8c5b0d55ae305a5c7530dc3680668a3adc8155b017d83b9815041cf7d291fd'


def digest(path):
    with path.open('rb') as src:
        return hashlib.file_digest(src, 'sha256').hexdigest()


def tokenize(rows, tok, bert):
    chunks, cache = [], {}
    for i, (_, words, _) in enumerate(rows):
        seq, ends, offset = [], [], 0
        for j, word in enumerate(words):
            piece = word if bert or not seq else ' ' + word
            if piece not in cache:
                cache[piece] = tok.encode(piece, add_special_tokens=False) or [tok.unk_token_id]
            ids = cache[piece]
            if len(seq) + len(ids) > 510:
                assert seq
                chunks.append((i, offset, seq, ends))
                seq, ends, offset = [], [], j
                ids = tok.encode(word, add_special_tokens=False)
            assert ids and len(ids) <= 510
            seq.extend(ids)
            ends.append(len(seq) - 1)
        chunks.append((i, offset, seq, ends))
    if bert:
        chunks = [(i, o, [tok.cls_token_id]+s+[tok.sep_token_id], [p+1 for p in e])
                  for i, o, s, e in chunks]
    return chunks


def groups(chunks, budget):
    batch = []
    for c in sorted(chunks, key=lambda x: len(x[2])):
        if batch and (len(batch) == 48 or (len(batch)+1)*len(c[2]) > budget):
            yield batch
            batch = []
        batch.append(c)
    if batch:
        yield batch


class Tagger(nn.Module):
    def __init__(self, base, n, m):
        super().__init__()
        self.base = base
        self.rnn = nn.LSTM(base.config.hidden_size, 192, batch_first=True, bidirectional=True)
        self.drop = nn.Dropout(.2)
        self.pos = nn.Linear(384, n)
        self.aux = nn.Linear(384, m) if m else None

    def forward(self, batch, pad):
        x = pad_sequence([torch.tensor(c[2]) for c in batch], True, pad).to('cuda')
        lens = [len(c[3]) for c in batch]
        ends = pad_sequence([torch.tensor(c[3]) for c in batch], True).to('cuda')
        with torch.autocast('cuda', dtype=torch.bfloat16):
            h = self.base(input_ids=x, attention_mask=x.ne(pad)).last_hidden_state
        z = h.gather(1, ends.unsqueeze(-1).expand(-1, -1, h.size(-1))).float()
        packed = pack_padded_sequence(self.drop(z), lens, batch_first=True, enforce_sorted=False)
        out = self.drop(pad_packed_sequence(self.rnn(packed)[0], batch_first=True)[0])
        return self.pos(out), self.aux(out) if self.aux is not None else None


@torch.no_grad()
def predict(net, batches, pad, rows):
    net.eval()
    pred = [[None]*len(w) for _, w, _ in rows]
    for batch in batches:
        logits, _ = net(batch, pad)
        for (i, o, _, ends), p in zip(batch, logits.argmax(-1).tolist(), strict=True):
            pred[i][o:o+len(ends)] = p[:len(ends)]
    assert all(None not in p for p in pred)
    return pred


def labels(batch, data, mapping):
    return pad_sequence([torch.tensor([mapping[y] for y in data[i][o:o+len(e)]])
                         for i, o, _, e in batch], True, -100).cuda()


def backbone(bert):
    if bert:
        return BertModel.from_pretrained('model', config=BertConfig.from_pretrained('model'),
                                         add_pooling_layer=False)
    from peft import get_peft_model, LoraConfig
    base = AutoModel.from_pretrained('model', dtype=torch.bfloat16)
    base.config.use_cache = False
    base.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant': False})
    return get_peft_model(base, LoraConfig(r=16, lora_alpha=32, lora_dropout=.05,
                                          target_modules=['q_proj','k_proj','v_proj','o_proj']))


def main(name, seed, joint):
    start = time.monotonic()
    torch.manual_seed(seed)
    bert = name == 'de'
    OUT.mkdir(parents=True, exist_ok=False)
    train, dev = read('train'), read('dev')
    tags = vocab(train)[2]
    targets = [row[2] for row in train]
    tagmap = {t:i for i,t in enumerate(tags)}
    auxmap = {}
    if joint:
        assert digest(DATA/'morph.jsonl') == MORPH
        morph = list(map(json.loads, (DATA/'morph.jsonl').read_text().splitlines()))
        assert all(len(a)==len(b) for a,b in zip(morph, targets, strict=True))
        auxmap = {t:i for i,t in enumerate(sorted({t for row in morph for t in row}))}
    tok = BertTokenizerFast.from_pretrained('model') if bert else AutoTokenizer.from_pretrained('model')
    budget = 2048 if bert else 1536
    def batches(rows):
        return list(groups(tokenize(rows, tok, bert), budget))
    tr, dv = batches(train), batches(dev)
    net = Tagger(backbone(bert), len(tags), len(auxmap)).cuda()
    base, head = [], []
    for k, p in net.named_parameters():
        if p.requires_grad:
            (base if k.startswith('base.') else head).append(p)
    assert base and head
    opt = torch.optim.AdamW([dict(params=base, lr=3e-5 if bert else 1e-4),
                             dict(params=head, lr=.002)], fused=True)
    epochs = 5 if bert else 3
    steps = epochs * len(tr)
    schedule = get_linear_schedule_with_warmup(opt, int(.06*steps), steps)
    history = []
    path = OUT/'best.pt'
    loss_fn = nn.CrossEntropyLoss()
    print('start', name, seed, joint, len(tr), len(dv), len(auxmap), flush=True)
    for epoch in range(epochs):
        net.train()
        order = list(tr)
        random.Random(seed*100+epoch).shuffle(order)
        for j, batch in enumerate(order):
            opt.zero_grad(set_to_none=True)
            logits, aux = net(batch, tok.pad_token_id)
            loss = loss_fn(logits.transpose(1,2), labels(batch, targets, tagmap))
            if joint:
                loss += .2 * loss_fn(aux.transpose(1,2), labels(batch, morph, auxmap))
            loss.backward()
            nn.utils.clip_grad_norm_(base+head, 1., error_if_nonfinite=True)
            opt.step()
            schedule.step()
            if j % 200 == 0:
                print('step', epoch+1, j, loss.item(), time.monotonic()-start, flush=True)
        pred = predict(net, dv, tok.pad_token_id, dev)
        correct = sum(tags[p]==t for seq,row in zip(pred,dev,strict=True)
                      for p,t in zip(seq,row[2],strict=True))
        print('dev', epoch+1, correct, flush=True)
        if not history or correct > max(history):
            torch.save({k:p.detach().cpu() for k,p in net.named_parameters() if p.requires_grad}, path)
            (OUT/'dev.json').write_text(json.dumps(pred))
        history.append(correct)
    meta = dict(name=name, seed=seed, joint=joint, correct=history, tags=tags,
                epoch=history.index(max(history))+1, checkpoint=digest(path),
                seconds=time.monotonic()-start, steps=steps)
    freeze = OUT/'freeze.json'
    freeze.write_text(json.dumps(meta))
    print('frozen', digest(freeze), flush=True)
    state = torch.load(path, weights_only=True, map_location='cpu')
    assert set(state)=={k for k,p in net.named_parameters() if p.requires_grad}
    net.load_state_dict(state, strict=False)
    blind = read('blind')
    assert all(row[2] is None for row in blind)
    pred = predict(net, batches(blind), tok.pad_token_id, blind)
    (OUT/'blind.json').write_text(json.dumps(pred))
    print('done', time.monotonic()-start, torch.cuda.max_memory_allocated(), flush=True)


if __name__ == '__main__':
    main(sys.argv[1], int(sys.argv[2]), bool(int(sys.argv[3])))

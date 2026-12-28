"""Fresh matched ReF adaptation followed by supervised Meyer training."""
import hashlib
import json
import random
import time
from pathlib import Path

import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer

from translation import h7
from translation.run_environment import create_trial
from translation.fit import load, prompt

SEED = 42


def windows(tok):
    raw = Path('data/local/ref-core-train.jsonl').read_bytes()
    if hashlib.sha256(raw).hexdigest() != 'f5d13da643ce94a574a521757e4ad886e0787f0d85acde238413d9d2a92050b9':
        raise ValueError('ReF digest mismatch')
    records = list(map(json.loads, raw.splitlines()))
    assert len(records) == 189 and all(r['id'] != 'F310' for r in records)
    pool = []
    for r in records:
        ids = tok.encode(r['de'], add_special_tokens=False)
        pool.extend(ids[i:i+256] for i in range(0, len(ids)-255, 256))
    data = torch.tensor(random.Random(SEED).sample(pool, 256)).view(64, 4, 256)
    order = torch.rand(data.shape, generator=torch.Generator().manual_seed(SEED)).argsort(2)
    shuffled = data.gather(2, order)
    assert torch.equal(data.sort().values, shuffled.sort().values)
    return data, shuffled


def adapt(model, batches):
    opt = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad), lr=5e-5)
    model.train()
    losses = []
    for batch in batches:
        ids = batch.cuda()
        opt.zero_grad(set_to_none=True)
        loss = model(input_ids=ids, labels=ids, use_cache=False).loss
        if not torch.isfinite(loss):
            raise ValueError('Nonfinite continuation loss')
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
        opt.step()
        losses.append(loss.item())
    assert len(losses) == 64 and all(v['step'].item() == 64 for v in opt.state.values())
    return losses


@torch.inference_mode()
def retention(model, tok):
    model.eval()
    text = Path('README.md').read_text()
    ids = tok.encode(text, add_special_tokens=False)
    x = torch.tensor([ids], device='cuda')
    return model(input_ids=x, labels=x, use_cache=False).loss.item()*(len(ids)-1)/len(text.encode())


def main():
    if hashlib.sha256(Path('model/config.json').read_bytes()).hexdigest() != '8ba006f74fecfaaeb392872a60f4a480e7ec9860153d2e1b769ec81f9a147f8a':
        raise ValueError('Expected pinned Qwen3-4B')
    h7.OUT = Path('results/ref')
    create_trial(h7.OUT)
    train, dev = load()
    random.Random(SEED).shuffle(train)
    pairs = [(prompt(r['de']).removesuffix('\nEnglish:'), r['en']) for r in train]
    tok = AutoTokenizer.from_pretrained('model', padding_side='left')
    intact, shuffled = windows(tok)
    for name, batches in [('meyer', None), ('ref', intact), ('shuffled', shuffled)]:
        start = time.monotonic()
        torch.manual_seed(SEED)
        base = AutoModelForCausalLM.from_pretrained('model', dtype=torch.bfloat16).cuda()
        model = get_peft_model(base, LoraConfig(r=8, lora_alpha=16, target_modules=['q_proj','v_proj'],
                                              task_type='CAUSAL_LM', lora_dropout=0.))
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
        losses = [] if batches is None else adapt(model, batches)
        before = retention(model, tok)
        targets = h7.fit(model, tok, pairs)
        after = retention(model, tok)
        model.save_pretrained(h7.OUT/name)
        train_s = time.monotonic()-start
        metrics, _ = h7.evaluate(model, tok, dev, name)
        metrics.update(seconds=time.monotonic()-start, train_s=train_s, targets=targets,
                       before=before, after=after, extra_steps=len(losses))
        (h7.OUT/(name+'.json')).write_text(json.dumps(metrics, allow_nan=False))
        print(name, metrics['chrF'], metrics['capped'], metrics['seconds'], flush=True)
        del model, base
        torch.cuda.empty_cache()


if __name__ == '__main__':
    main()

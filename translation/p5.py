"""Small, matched ReF continuation pilot. Run from repository root."""
import argparse
from translation.p5_checkpoint import digest_model, identity, restore
import csv
import hashlib
import json
import random
import time
from pathlib import Path

import torch
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, AutoTokenizer
from evaluation.statistical_tests import ChapterSamples
from evaluation.translation_metrics import score
from translation.fit import load, prompt

OUT = Path('private') / 'P5-4B'
SEED = 42
STEPS = 64


def blocks(records, tok):
    # Draw contiguous windows without crossing documents.
    rng = random.Random(SEED)
    chunks = []
    for row in records:
        ids = tok.encode(row['de'], add_special_tokens=False)
        chunks.extend(ids[i:i+256] for i in range(0, len(ids)-255, 256))
    return torch.tensor(rng.sample(chunks, STEPS*4)).view(STEPS, 4, 256)


def fit(model, data, name, model_digest, resume=None):
    opt = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad), lr=5e-5)
    path = OUT / (name+'.pt')
    if path.exists():
        raise FileExistsError(path)
    key = identity(model, data, name, hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                   model_digest, SEED, STEPS, opt)
    start = 0
    if resume is not None and (resume / path.name).is_file():
        start = restore(resume / path.name, key, model, opt, STEPS)
    print(name, 'starting step', start, flush=True)
    model.train()
    for step in range(start, STEPS):
        ids = data[step].cuda()
        opt.zero_grad(set_to_none=True)
        loss = model(input_ids=ids, labels=ids, use_cache=False).loss
        if not torch.isfinite(loss):
            raise ValueError('Nonfinite loss')
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
        opt.step()
        if (step+1) % 16 == 0:
            print(name, step+1, loss.item())
            tmp = path.with_suffix('.tmp')
            torch.save(dict(identity=key, step=step+1, optimizer=opt.state_dict(),
                            adapter={k:p.detach().cpu() for k,p in model.named_parameters()
                                     if p.requires_grad}), tmp)
            tmp.replace(path)


@torch.inference_mode()
def evaluate(model, tok, dev, english, name):
    model.eval()
    nll = [model(input_ids=x, labels=x).loss.item() for x in english.split(4)]
    system = {}
    with (OUT / (name+'.csv')).open('w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['id','prediction','hit_limit'])
        for i in range(0,len(dev),8):
            batch = dev[i:i+8]
            prompts = [tok.apply_chat_template([dict(role='user', content=prompt(r['de']).removesuffix("\nEnglish:"))],
                       tokenize=False, add_generation_prompt=True, enable_thinking=False) for r in batch]
            inputs = tok(prompts, padding=True, add_special_tokens=False, return_tensors='pt').to('cuda')
            outputs = model.generate(**inputs, max_new_tokens=896, do_sample=False,
                                     pad_token_id=tok.pad_token_id)[:,inputs.input_ids.size(1):]
            for row, ids in zip(batch,outputs.tolist()):
                pred = tok.decode(ids,skip_special_tokens=True).strip()
                hit = len(ids)==896 and not set(ids).intersection({tok.eos_token_id,tok.pad_token_id})
                system[row['id']] = dict(prediction=pred, hit_limit=hit)
                writer.writerow([row['id'],pred,hit])
    metrics = score(dev,system)
    metrics.update(english_nll=sum(nll)/len(nll), empty=sum(not s['prediction'] for s in system.values()),
                   capped=sum(s['hit_limit'] for s in system.values()))
    return metrics, [system[r['id']]['prediction'] for r in dev]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--resume-from', type=Path)
    parser.add_argument('--run', default='first')
    args = parser.parse_args()
    if not args.run.isidentifier():
        raise ValueError('Use a new simple run name')
    if args.resume_from is not None and not any((args.resume_from/f'{a}.pt').is_file() for a in ('ref','shuffled')):
        raise ValueError('No P5 checkpoints found')
    global OUT
    OUT = OUT / args.run
    OUT.mkdir(mode=0o700,parents=True,exist_ok=False)
    model_digest = digest_model('model')
    if hashlib.sha256(Path("model/config.json").read_bytes()).hexdigest() != "8ba006f74fecfaaeb392872a60f4a480e7ec9860153d2e1b769ec81f9a147f8a":
        raise ValueError("Expected the pinned Qwen3-4B configuration")
    train, dev = load()
    raw = Path('data/local/ref-core-train.jsonl').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == 'f5d13da643ce94a574a521757e4ad886e0787f0d85acde238413d9d2a92050b9'
    records = list(map(json.loads,raw.splitlines()))
    assert len(records)==189 and all(r['id']!='F310' for r in records)
    tok = AutoTokenizer.from_pretrained('model',padding_side='left')
    data = blocks(records,tok)
    # Negative control preserves each window's exact unigram counts.
    noise = data.gather(2,torch.rand(data.shape,generator=torch.Generator().manual_seed(SEED)).argsort(2))
    ids = tok.encode('\n\n'.join(r['en'] for r in train),add_special_tokens=False)
    english = torch.tensor(ids[:8192], device='cuda').view(32,256)
    samples = ChapterSamples([r['chapter'] for r in dev])
    scores = {}
    result = {}
    for name, corpus in [('base',None),('ref',data),('shuffled',noise)]:
        start = time.monotonic()
        torch.manual_seed(SEED)
        model = AutoModelForCausalLM.from_pretrained('model',dtype=torch.bfloat16).cuda()
        if corpus is not None:
            model = get_peft_model(model,LoraConfig(r=8,lora_alpha=16,target_modules=['q_proj','v_proj'],
                                                    task_type='CAUSAL_LM',lora_dropout=0.))
            fit(model,corpus,name,model_digest,args.resume_from)
        metrics,preds = evaluate(model,tok,dev,english,name)
        metrics['seconds'] = time.monotonic()-start
        result[name] = metrics
        scores[name] = samples.scores(preds,[[r['en'] for r in dev]])
        for previous in list(scores)[:-1]:
            result[name+' minus '+previous] = samples.summarize(scores[name]-scores[previous])
        (OUT/'metrics.json').write_text(json.dumps(result,indent=2,allow_nan=False))
        print(name,metrics)
        del model
        torch.cuda.empty_cache()


if __name__ == '__main__':
    main()

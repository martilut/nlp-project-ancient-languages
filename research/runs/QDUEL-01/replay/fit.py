"""One independent base -> fit -> dev trial. Private artifacts only."""
from prepare import OUT, render, PATTERN
import math
import platform
import re
import sys
from argparse import Namespace
from importlib.metadata import version
import csv
import hashlib
import json
import random
import time
import traceback
from pathlib import Path

from evaluation.translation_metrics import DEV, DIGEST, read, evaluate, compare, matches

TRAIN = DEV.with_name('meyer-train.jsonl')
TRAIN_HASH = '9dba1e0e085f51e9d2cd086a930dffa276508e58b11a7b27a1f7b6f2901d9d4d'
FRACTIONS = (10, 25, 50, 75, 100)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load():
    if sha(TRAIN.read_bytes()) != TRAIN_HASH or sha(DEV.read_bytes()) != DIGEST:
        raise ValueError('Frozen data mismatch')
    return [list(map(json.loads, p.read_text().splitlines())) for p in (TRAIN, DEV)]


def subset(rows, pct, seed):
    ordered = sorted(rows, key=lambda r: sha(f"{seed}:{r['id']}".encode()))
    return ordered[:(len(rows)*pct+50)//100]


def manifest(rows, seed):
    result = {}
    for pct in FRACTIONS:
        ids = [r['id'] for r in subset(rows, pct, seed)]
        result[str(pct)] = dict(n=len(ids), sha256=sha(json.dumps(ids).encode()))
    return result


def prompt(source, context=''):
    return '<|im_start|>user\nTranslate this Early New High German fencing passage into modern English. Return only the translation.\n'+context+'German: '+source+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'


def encode(tok, row, causal, train):
    inputs = tok(prompt(row['de'],row.get('context','')) if causal else row['de'], return_attention_mask=False)['input_ids']
    labels = []
    if train:
        if causal:
            target = tok(row['en'], add_special_tokens=False)['input_ids']+[tok.eos_token_id]
            labels = [-100]*len(inputs)+target
            inputs += target
        else:
            labels = tok(text_target=row['en'])['input_ids']
    return inputs, labels


def records(filename):
    rows = list(map(json.loads,(OUT/filename).read_text().splitlines()))
    index = {r['id']:r for r in rows}
    if len(index)!=len(rows):
        raise ValueError('Duplicate ID')
    return index


def attach(train,dev,mode):
    memory = records('memory.jsonl')
    spans = records('weights.jsonl')
    if set(memory)!=set(spans) or set(memory)!={t['id'] for t in train}:
        raise ValueError('Wrong training memory')
    for split,rows in [('train',train),('dev',dev)]:
        views = records(split+'.jsonl')
        if set(views)!={r['id'] for r in rows}:
            raise ValueError('Mismatched IDs')
        for r in rows:
            i=r['id']
            v=views[i]
            if v['de']!=r['de'] or 'en' in v or set(v['examples']) & {i,*v['excluded']}:
                raise ValueError('Invalid input context')
            r['context']=render(v,mode,memory)
            if split=='train' and mode=='04':
                r['spans']=spans[i]['spans']


def example(tok,row,weighted):
    x,y=encode(tok,row,True,True)
    if not weighted:
        return x,y,None
    target=tok(row['en'],add_special_tokens=False,return_offsets_mapping=True)
    offsets=target['offset_mapping']
    start=len(x)-len(offsets)-1
    if y[start:-1]!=target['input_ids']:
        raise ValueError('Mask misalignment')
    weights=[0.]*start+[1.]*len(offsets)+[1.]
    for j,(a,b) in enumerate(offsets):
        if any(a<end and b>begin for begin,end in row['spans']):
            weights[start+j]=1.5
    return x,y,weights


def update(model,group,device):
    import torch
    from torch.nn import functional as F
    total=sum(sum(w) for x,y,w in group if w is not None)
    value=0.
    for x,y,w in group:
        ids=torch.tensor([x],device=device)
        labels=torch.tensor([y],device=device)
        if w is None:
            loss=model(input_ids=ids,attention_mask=torch.ones_like(ids),labels=labels).loss
        else:
            logits=model(input_ids=ids,attention_mask=torch.ones_like(ids),use_cache=False).logits
            first=next(j for j,t in enumerate(y) if t!=-100)
            ce=F.cross_entropy(logits[0,first-1:-1].float(),labels[0,first:],reduction='none')
            loss=(ce*torch.tensor(w[first:],device=device)).sum()/total
            del logits,ce
        if not torch.isfinite(loss):
            raise ValueError('Nonfinite loss')
        loss.backward()
        value+=loss.item()
        del loss
    return value


def run(args, folder, model, tok, train, dev):
    import torch
    start = time.monotonic()
    device = args.device
    if args.family != 'llm':
        model.to(device)
    causal = not model.config.is_encoder_decoder
    if causal != (args.family == 'llm'):
        raise ValueError('Family and architecture disagree')
    weighted=args.run=='QDUEL-04'
    group_size=4 if weighted else 1
    pairs=[example(tok,r,weighted) for r in train]
    sources = [encode(tok, r, causal, False)[0] for r in dev]
    counts = dict(training_input=sum(len(x) for x,y,w in pairs),
                  supervised=sum(sum(t != -100 for t in y) for x,y,w in pairs),
                  max_sequence=max(len(x) for x,y,w in pairs),
                  dev_prompt=sum(map(len,sources)))
    (folder/'tokens.json').write_text(json.dumps(counts,indent=2))
    limit = getattr(model.config, 'max_position_embeddings', None)
    if limit and (any(max(len(x), len(y)) > limit for x,y,w in pairs) or
                  any(len(x)+(args.tokens if causal else 0) > limit for x in sources)
                  or (not causal and args.tokens+1 > limit)):
        raise ValueError('Context too short. Choose a longer context or register a chunk policy.')
    def tensor(seq):
        return torch.tensor([seq], device=device)

    @torch.no_grad()
    def predict(stage):
        model.eval()
        path = folder/(stage+'.csv')
        with path.open('x', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['id','prediction','hit_limit'])
            for ix,(row, ids) in enumerate(zip(dev, sources, strict=True)):
                x = tensor(ids)
                opts = dict(max_new_tokens=args.tokens, do_sample=False, num_beams=1)
                if args.target:
                    opts['forced_bos_token_id'] = tok.convert_tokens_to_ids(args.target)
                out = model.generate(input_ids=x, attention_mask=torch.ones_like(x), **opts)[0]
                generated = out[len(ids) if causal else 1:]
                if ix % 10 == 0:
                    print(stage,ix,flush=True)
                writer.writerow([row['id'], tok.decode(generated, skip_special_tokens=True),
                                 len(generated) >= args.tokens])
        return read(path, {r['id']:r for r in dev})

    base = predict('base')
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr)
    rng = random.Random(args.seed)
    if causal:
        model.config.use_cache = False
    model.train()
    with (folder/'loss.csv').open('x') as log:
        log.write('epoch,step,loss,lr\n')
        for epoch in range(args.epochs):
            rng.shuffle(pairs)
            groups=[pairs[j:j+group_size] for j in range(0,len(pairs),group_size)]
            for step,group in enumerate(groups):
                if step % 25 == 0:
                    print('train',epoch,step,flush=True)
                lr = rate(step, len(groups), args.lr)
                for params in optimizer.param_groups:
                    params['lr'] = lr
                optimizer.zero_grad(set_to_none=True)
                loss = update(model,group,device)
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
                optimizer.step()
                log.write(f'{epoch},{step},{loss},{lr}\n')
    del optimizer
    model.save_pretrained(folder/'fit')
    tok.save_pretrained(folder/'fit')
    if causal:
        model.config.use_cache = True
    tuned = predict('tuned')
    elapsed = time.monotonic()-start
    def texts(system):
        return [system[r['id']]['prediction'] for r in dev]
    metrics = dict(base=evaluate(dev,base)[0], tuned=evaluate(dev,tuned)[0],
                   paired=compare(texts(base),texts(tuned),[r['en'] for r in dev],[r['chapter'] for r in dev]),
                   seconds=elapsed,
                   peak_cuda_bytes=torch.cuda.max_memory_allocated(device) if str(device).startswith('cuda') else None)
    metrics['sensitivity'] = {}
    for k in (8,10):
        drop = matches(k)
        keep = [r for r in dev if r['id'] not in drop]
        metrics['sensitivity'][str(k)] = compare(
            [base[r['id']]['prediction'] for r in keep], [tuned[r['id']]['prediction'] for r in keep],
            [r['en'] for r in keep], [r['chapter'] for r in keep])
    metrics['vs_F1_unpaired'] = {
        stage:metrics[stage]['chrF'] - ORIGINAL[stage]['chrf'] for stage in ('base','tuned')}
    (folder/'metrics.json').write_text(json.dumps(metrics, indent=2, allow_nan=False))
    print(json.dumps(metrics, indent=2),flush=True)
    with (folder/'SHA256SUMS').open('x') as f:
        for path in sorted(folder.rglob('*')):
            if path.is_file() and path.name != 'SHA256SUMS':
                with path.open('rb') as src:
                    print(hashlib.file_digest(src,'sha256').hexdigest(), path.relative_to(folder), file=f)


ORIGINAL = json.loads(Path(__file__).with_name('f1.json').read_text())
TARGETS = ['q_proj', 'k_proj', 'v_proj', 'o_proj', 'gate_proj', 'up_proj', 'down_proj']


def rate(step, total, peak):
    """24 warmup updates out of 484, cosine decay to 10% at the last update."""
    warm = max(1, round(0.05 * total))
    if step < warm:
        return peak * (step+1) / warm
    progress = (step + 1 - warm) / (total - warm)
    return peak * (0.55 + 0.45 * math.cos(math.pi * progress))


def adapt(model):
    from peft import LoraConfig, get_peft_model
    return get_peft_model(model, LoraConfig(task_type='CAUSAL_LM', r=16, lora_alpha=32,
                                           target_modules=TARGETS, lora_dropout=0.05))


def inputs():
    train, dev = load()
    cfg = ORIGINAL['config']
    ordered = subset(train, 100, 42)
    if (len(train) != 484 or len(dev) != 98 or manifest(train,42)['100'] != cfg['subset']
            or len({r['id'] for r in train+dev}) != 582
            or [len([r for r in dev if r['id'] not in matches(k)]) for k in (8,10)] != [89,97]):
        raise ValueError('Frozen partition mismatch')
    return ordered, dev


def main(name):
    if not re.fullmatch(r'QDUEL-0[234]', name):
        raise ValueError('Choose QDUEL-02, QDUEL-03 or QDUEL-04')
    train, dev = inputs()
    attach(train, dev, name[-2:])
    args = Namespace(**dict(ORIGINAL['config']['args'], run=name))
    folder = DEV.parent/'fits'/name
    folder.mkdir(parents=True,exist_ok=False)
    try:
        import transformers as hf
        import torch
        from peft import prepare_model_for_kbit_training
        if not torch.cuda.is_available():
            raise RuntimeError('No CUDA GPU. Do not train on the CPU.')
        hf.set_seed(args.seed)
        dtype = torch.bfloat16 if torch.cuda.is_bf16_supported(including_emulation=False) else torch.float16
        meta = dict(args=vars(args), train=TRAIN_HASH, dev=DIGEST, subset=manifest(train,42)['100'],
                    torch=torch.__version__, python=platform.python_version(), cuda=torch.version.cuda,
                    gpu=torch.cuda.get_device_name(0), dtype=str(dtype),
                    packages={n:version(n) for n in ('transformers','peft','accelerate','bitsandbytes','sacrebleu','scipy','numpy')},
                    quant='NF4 double', rank=16, alpha=32, dropout=0.05, targets=TARGETS,
                    schedule='5% warmup then cosine to 10%', group_size=4 if name.endswith('04') else 1,
                    loss='term-weighted token mean' if name.endswith('04') else 'passage mean',
                    manifest_sha256=sha(OUT.parent.joinpath('SHA256SUMS').read_bytes()), script=sha(Path(__file__).read_bytes()))
        print(json.dumps(meta,indent=2),flush=True)
        (folder/'config.json').write_text(json.dumps(meta,indent=2))
        opts = dict(revision=args.revision, trust_remote_code=False)
        tok = hf.AutoTokenizer.from_pretrained(args.model, **opts)
        quant = hf.BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',
                                     bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=dtype)
        model = hf.AutoModelForCausalLM.from_pretrained(args.model,device_map={'':0},dtype=dtype,
                     quantization_config=quant,use_safetensors=True,**opts)
        model = prepare_model_for_kbit_training(model,gradient_checkpointing_kwargs={'use_reentrant':False})
        model = adapt(model)
        model.print_trainable_parameters()
        run(args, folder, model, tok, train, dev)
    except Exception:
        (folder/'failure.txt').write_text(traceback.format_exc())
        raise


if __name__ == '__main__':
    main(*sys.argv[1:])

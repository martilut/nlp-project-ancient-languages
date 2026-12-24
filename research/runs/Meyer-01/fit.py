"""One independent base -> fit -> dev trial. Private artifacts only."""
import argparse
import csv
import hashlib
import json
import random
import time
import traceback
from pathlib import Path

from evaluation.translation_metrics import DEV, DIGEST, read, score, compare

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


def prompt(source):
    return '<|im_start|>user\nTranslate this Early New High German fencing passage into modern English. Return only the translation.\nGerman: '+source+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'


def encode(tok, row, causal, train):
    inputs = tok(prompt(row['de']) if causal else row['de'], return_attention_mask=False)['input_ids']
    labels = []
    if train:
        if causal:
            target = tok(row['en'], add_special_tokens=False)['input_ids']+[tok.eos_token_id]
            labels = [-100]*len(inputs)+target
            inputs += target
        else:
            labels = tok(text_target=row['en'])['input_ids']
    return inputs, labels


def run(args, folder, model, tok, train, dev):
    import torch
    start = time.monotonic()
    device = args.device
    if args.family != 'llm':
        model.to(device)
    causal = not model.config.is_encoder_decoder
    if causal != (args.family == 'llm'):
        raise ValueError('Family and architecture disagree')
    pairs = [encode(tok, r, causal, True) for r in train]
    sources = [encode(tok, r, causal, False)[0] for r in dev]
    limit = getattr(model.config, 'max_position_embeddings', None)
    if limit and (any(max(len(x), len(y)) > limit for x,y in pairs) or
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
        log.write('epoch,step,loss\n')
        for epoch in range(args.epochs):
            rng.shuffle(pairs)
            for step,(x,y) in enumerate(pairs):
                if step % 25 == 0:
                    print('train',epoch,step,flush=True)
                optimizer.zero_grad(set_to_none=True)
                loss = model(input_ids=tensor(x), attention_mask=tensor([1]*len(x)), labels=tensor(y)).loss
                if not torch.isfinite(loss):
                    raise ValueError('Nonfinite loss')
                loss.backward()
                torch.nn.utils.clip_grad_norm_(model.parameters(), 1., error_if_nonfinite=True)
                optimizer.step()
                log.write(f'{epoch},{step},{loss.item()}\n')
    del optimizer
    model.save_pretrained(folder/'fit')
    tok.save_pretrained(folder/'fit')
    if causal:
        model.config.use_cache = True
    tuned = predict('tuned')
    def texts(system):
        return [system[r['id']]['prediction'] for r in dev]
    metrics = dict(base=score(dev,base), tuned=score(dev,tuned),
                   paired=compare(texts(base),texts(tuned),[r['en'] for r in dev],[r['chapter'] for r in dev]),
                   seconds=time.monotonic()-start,
                   peak_cuda_bytes=torch.cuda.max_memory_allocated(device) if str(device).startswith('cuda') else None)
    (folder/'metrics.json').write_text(json.dumps(metrics, indent=2))
    with (folder/'SHA256SUMS').open('x') as f:
        for path in sorted(folder.rglob('*')):
            if path.is_file() and path.name != 'SHA256SUMS':
                with path.open('rb') as src:
                    print(hashlib.file_digest(src,'sha256').hexdigest(), path.relative_to(folder), file=f)


def extend_marian(model, size):
    """Load native tables first, then extend the fixed sinusoids identically in both arms."""
    import torch
    for layer in (model.model.encoder, model.model.decoder):
        prior = layer.embed_positions
        extended = type(prior)(size, prior.embedding_dim)
        extended._init_weight()
        extended = extended.to(prior.weight)
        torch.testing.assert_close(extended.weight[:prior.num_embeddings], prior.weight,
                                   atol=1e-5, rtol=1e-5)
        layer.embed_positions = extended
    model.model.encoder.max_source_positions = size
    model.model.decoder.max_target_positions = size
    model.config.max_position_embeddings = size


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--manifest',action='store_true')
    p.add_argument('--family',choices=['llm','bilingual','multilingual'])
    p.add_argument('--model')
    p.add_argument('--revision')
    p.add_argument('--device')
    p.add_argument('--dtype',choices=['auto','float32','bfloat16','float16'],default='auto')
    p.add_argument('--marian-positions', type=int)
    p.add_argument('--source')
    p.add_argument('--target')
    p.add_argument('--run')
    p.add_argument('--lr',type=float)
    p.add_argument('--epochs',type=int)
    p.add_argument('--tokens',type=int)
    p.add_argument('--pct',type=int,choices=FRACTIONS,default=100)
    args = p.parse_args()
    train, dev = load()
    plan = manifest(train,args.seed)
    if args.manifest:
        print(json.dumps(plan,indent=2))
        return
    if not all([args.family,args.model,args.revision,args.device,args.run,args.lr,args.epochs,args.tokens]):
        p.error('Provide family, model, revision, device, run, lr, epochs and tokens')
    if min(args.lr,args.epochs,args.tokens)<=0 or Path(args.run).name != args.run or args.run == '..':
        p.error('Positive budgets and a unique directory name required')
    if bool(args.source) != bool(args.target) or (args.family=='llm' and args.target):
        p.error('Use paired language tags only with tagged translation models')
    folder = DEV.parent/'fits'/args.run
    folder.mkdir(parents=True,exist_ok=False)
    try:
        import transformers as hf
        import torch
        hf.set_seed(args.seed)
        metadata = dict(args=vars(args), train=TRAIN_HASH, dev=DIGEST, subset=plan[str(args.pct)],
                        torch=torch.__version__, transformers=hf.__version__)
        (folder/'config.json').write_text(json.dumps(metadata,indent=2))
        opts = dict(revision=args.revision, trust_remote_code=False)
        lang = dict(src_lang=args.source,tgt_lang=args.target) if args.source else {}
        tok = hf.AutoTokenizer.from_pretrained(args.model, **opts, **lang)
        if lang and any(t not in tok.get_vocab() for t in lang.values()):
            raise ValueError('Unknown language tag')
        cls = hf.AutoModelForCausalLM if args.family=='llm' else hf.AutoModelForSeq2SeqLM
        if args.marian_positions:
            cfg = hf.AutoConfig.from_pretrained(args.model, **opts)
            if cfg.model_type != 'marian' or args.marian_positions < cfg.max_position_embeddings:
                raise ValueError('Only extend sinusoidal positions on Marian')
        if args.family == 'llm':
            from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
            dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
            quant = hf.BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',
                                         bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=dtype)
            model = cls.from_pretrained(args.model,device_map={'':0},dtype=dtype,quantization_config=quant,**opts)
            model = prepare_model_for_kbit_training(model,gradient_checkpointing_kwargs={'use_reentrant':False})
            model = get_peft_model(model,LoraConfig(task_type='CAUSAL_LM',r=8,lora_alpha=16,
                                                   target_modules=['q_proj','v_proj'],lora_dropout=0.05))
            model.print_trainable_parameters()
        else:
            model = cls.from_pretrained(args.model,dtype=args.dtype,**opts)
        if args.marian_positions:
            extend_marian(model, args.marian_positions)
        run(args, folder, model, tok, subset(train,args.pct,args.seed), dev)
    except Exception:
        (folder/'failure.txt').write_text(traceback.format_exc())
        raise


if __name__ == '__main__':
    main()

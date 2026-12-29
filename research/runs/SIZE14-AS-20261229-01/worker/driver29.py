"""One fresh QDUEL-01 fit with batched greedy evaluation."""
import os
import hashlib
import importlib.util
import json
from pathlib import Path
import random
import shutil
import sys
import time

import torch
import transformers as hf
from peft import prepare_model_for_kbit_training

from translation import h7
from translation.run_environment import create_trial


def replay(folder):
    root = Path('research/runs')
    frozen = json.loads((root/'Meyer-01/results.json').read_text())['models']['F1']
    (folder/'f1.json').write_text(json.dumps({k:frozen[k] for k in ('config','base','tuned')}))
    path = folder/'baseline.py'
    shutil.copyfile(root/'QDUEL-01/replay/baseline.py', path)
    spec = importlib.util.spec_from_file_location('baseline', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(seed, size):
    assert seed==42 and size==14 and Path("condition").read_text()=="size"
    if (size, seed) not in [(4,7),(4,42),(4,123),(14,42)]:
        raise ValueError('Unregistered trial')
    expected = {14:'e73c3664ca09b10a673fef0c22e8a6b456201d49bd4713c9691f775720e8857a',4:'8ba006f74fecfaaeb392872a60f4a480e7ec9860153d2e1b769ec81f9a147f8a',8:'f7c4eadfbbf522470667b797a3c89be2524832d2d599797248dc304fff447c30'}
    if hashlib.sha256(Path('model/config.json').read_bytes()).hexdigest() != expected[size]:
        raise ValueError('Model mismatch')
    folder = Path('results') / f'q{size}-{seed}'
    create_trial(folder)
    h7.OUT = folder
    q = replay(folder)
    train, dev = q.load()
    assert len(dev)==98 and all(set(r)=={'id','de'} for r in dev)
    assert torch.cuda.device_count()==1 and 'H100' in torch.cuda.get_device_name()
    assert torch.cuda.is_bf16_supported()
    import platform
    (folder/'device.json').write_text(json.dumps(dict(gpu=torch.cuda.get_device_name(),driver=torch.version.cuda,python=platform.python_version(),seed=seed,quant='nf4 double',reentrant_checkpointing=False)))
    ordered = q.subset(train, 100, 42)
    assert q.manifest(train,42)['100'] == q.ORIGINAL['config']['subset']
    hf.set_seed(seed)
    tok = hf.AutoTokenizer.from_pretrained('model', padding_side='left')
    for row in dev:
        text = h7.chat(tok,h7.prompt(row['de']).removesuffix('\nEnglish:'))
        assert text == q.prompt(row['de'])
    pairs = [q.encode(tok,r,True,True) for r in ordered]
    random.Random(seed).shuffle(pairs)
    assert q.sha(json.dumps(pairs).encode())==json.loads(Path('orders.json').read_text())[str(seed)]
    start = time.monotonic()
    quant = hf.BitsAndBytesConfig(load_in_4bit=True,bnb_4bit_quant_type='nf4',
                                  bnb_4bit_use_double_quant=True,bnb_4bit_compute_dtype=torch.bfloat16)
    model = hf.AutoModelForCausalLM.from_pretrained('model',device_map={'':0},dtype=torch.bfloat16,
                                                    quantization_config=quant,use_safetensors=True)
    model = prepare_model_for_kbit_training(model,gradient_checkpointing_kwargs={'use_reentrant':False})
    model = q.adapt(model)
    assert not any('lora_B' in k and torch.count_nonzero(v) for k,v in model.named_parameters())
    (folder/'params.json').write_text(json.dumps({k:list(x.shape) for k,x in model.named_parameters() if x.requires_grad}))
    assert model.config.num_hidden_layers==40 and model.config.hidden_size==5120
    assert len(json.loads((folder/'params.json').read_text()))==560
    torch.cuda.synchronize()
    base,_ = h7.evaluate(model,tok,dev,'base')
    base['seconds'] = time.monotonic()-start
    (folder/'base.json').write_text(json.dumps(base))
    print(size,seed,'base','complete',flush=True)
    start = time.monotonic()
    model.config.use_cache = False
    model.train()
    optimizer = torch.optim.AdamW(model.parameters(),lr=5e-5)
    assert len(pairs)==484
    for step,(x,y) in enumerate(pairs):
        for group in optimizer.param_groups:
            group['lr'] = q.rate(step,len(pairs),5e-5)
        optimizer.zero_grad(set_to_none=True)
        ids = torch.tensor([x],device='cuda')
        loss = model(input_ids=ids,attention_mask=torch.ones_like(ids),
                     labels=torch.tensor([y],device='cuda')).loss
        if not torch.isfinite(loss):
            raise ValueError('Nonfinite loss')
        loss.backward()
        norm = torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
        optimizer.step()
        with (folder/'steps.jsonl').open('a') as log:
            print(json.dumps([step+1,group['lr'],loss.item(),norm.item(),time.monotonic()-start],allow_nan=False),file=log)
        if (step+1)%121==0:
            print('STEP train updates',step+1,flush=True)
            print(size,seed,'step',step+1,flush=True)
    del optimizer
    model.config.use_cache = True
    model.save_pretrained(folder/'adapter')
    os.sync()
    elapsed = time.monotonic()-start
    tuned,_ = h7.evaluate(model,tok,dev,'tuned')
    tuned.update(seconds=time.monotonic()-start,train_s=elapsed,steps=len(pairs),
                 peak_bytes=torch.cuda.max_memory_allocated())
    (folder/'tuned.json').write_text(json.dumps(tuned,allow_nan=False))
    print(size,seed,'tuned','complete',flush=True)


if __name__ == '__main__':
    main(42,14)

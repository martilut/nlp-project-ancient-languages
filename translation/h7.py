"""H7. Matched auxiliary normalization or spelling copy before raw Meyer tuning."""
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

SEED = 42
OUT = Path('private')


def normalization():
    rows = []
    for name, digest in [('ridges','ea2186b8bb5033a8b8e8485afe90ea4e3d54420ed019a6684706228c092ab985'),
                         ('anselm','52a71eb74c9cfff3aa04ce2b7b4ec8055c67fc9d424bbe313557d6f561b7d740')]:
        raw = Path('data/local', name+'.train').read_bytes()
        assert hashlib.sha256(raw).hexdigest()==digest
        pairs = [s.split('\t') for i,s in enumerate(raw.decode().splitlines(),1)
                 if s.strip() and not (name=='ridges' and i==16413)]
        assert len(pairs)=={'ridges':48987,'anselm':233937}[name]
        rows.extend(random.Random(SEED).sample(pairs,2048))
    random.Random(SEED).shuffle(rows)
    return [(' '.join(x[0] for x in rows[i:i+16]),' '.join(x[1] for x in rows[i:i+16]))
            for i in range(0,len(rows),16)]


def chat(tok, text):
    return tok.apply_chat_template([dict(role='user',content=text)],tokenize=False,
                                   add_generation_prompt=True,enable_thinking=False)


def fit(model, tok, pairs):
    model.train()
    optimizer = torch.optim.AdamW((p for p in model.parameters() if p.requires_grad),lr=1e-4)
    tokens = 0
    for i in range(0,len(pairs),4):
        rows,labels = [],[]
        for source,target in pairs[i:i+4]:
            x = tok.encode(chat(tok,source),add_special_tokens=False)
            y = tok.encode(target,add_special_tokens=False)+[tok.eos_token_id]
            tokens += len(y)
            rows.append(torch.tensor(x+y))
            labels.append(torch.tensor([-100]*len(x)+y))
        optimizer.zero_grad(set_to_none=True)
        total = sum(int(y.ne(-100).sum()) for y in labels)
        for x,y in zip(rows,labels,strict=True):
            ids = x.unsqueeze(0).cuda()
            targets = y.unsqueeze(0).cuda()
            loss = model(input_ids=ids,labels=targets,use_cache=False).loss
            if not torch.isfinite(loss):
                raise ValueError('Nonfinite loss')
            (loss * (int(y.ne(-100).sum()) / total)).backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(),1.,error_if_nonfinite=True)
        optimizer.step()
    return tokens


@torch.inference_mode()
def evaluate(model,tok,dev,name):
    model.eval()
    system = {}
    with (OUT/(name+'.csv')).open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['id','prediction','hit_limit'])
        for i in range(0,len(dev),16):
            rows=dev[i:i+16]
            inputs=tok([chat(tok,prompt(r['de']).removesuffix("\nEnglish:")) for r in rows],padding=True,
                       add_special_tokens=False,return_tensors='pt').to('cuda')
            out=model.generate(**inputs,max_new_tokens=896,do_sample=False,
                               pad_token_id=tok.pad_token_id)[:,inputs.input_ids.size(1):]
            for row,ids in zip(rows,out.tolist(),strict=True):
                pred=tok.decode(ids,skip_special_tokens=True).strip()
                hit=len(ids)==896 and not set(ids).intersection({tok.eos_token_id,tok.pad_token_id})
                system[row['id']]=dict(prediction=pred,hit_limit=hit)
                writer.writerow([row['id'],pred,hit])
    metrics=score(dev,system)
    metrics.update(empty=sum(not p['prediction'] for p in system.values()),
                   capped=sum(p['hit_limit'] for p in system.values()))
    return metrics,[system[r['id']]['prediction'] for r in dev]


def main():
    if hashlib.sha256(Path("model/config.json").read_bytes()).hexdigest() != "8ba006f74fecfaaeb392872a60f4a480e7ec9860153d2e1b769ec81f9a147f8a":
        raise ValueError("Expected the pinned Qwen3-4B configuration")
    OUT.mkdir(exist_ok=True)
    train,dev=load()
    random.Random(SEED).shuffle(train)
    meyer=[(prompt(r['de']).removesuffix("\nEnglish:"),r['en']) for r in train]
    aux=normalization()
    tok=AutoTokenizer.from_pretrained('model',padding_side='left')
    samples=ChapterSamples([r['chapter'] for r in dev])
    scores,result={},{}
    for name in ['meyer','copy','normalize']:
        start=time.monotonic()
        torch.manual_seed(SEED)
        model=AutoModelForCausalLM.from_pretrained('model',dtype=torch.bfloat16).cuda()
        model=get_peft_model(model,LoraConfig(r=8,lora_alpha=16,target_modules=['q_proj','v_proj'],
                                              task_type='CAUSAL_LM',lora_dropout=0.))
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant":False})
        extra=0
        if name!='meyer':
            task='Copy these German words: ' if name=='copy' else 'Normalize these German words: '
            extra=fit(model,tok,[(task+x,x if name=='copy' else y) for x,y in aux])
        supervised=fit(model,tok,meyer)
        model.save_pretrained(OUT/name)
        training=time.monotonic()-start
        metrics,preds=evaluate(model,tok,dev,name)
        metrics.update(seconds=time.monotonic()-start,train_seconds=training,
                       auxiliary_targets=extra,meyer_targets=supervised)
        result[name]=metrics
        scores[name]=samples.scores(preds,[[r['en'] for r in dev]])
        for previous in list(scores)[:-1]:
            result[name+' minus '+previous]=samples.summarize(scores[name]-scores[previous])
        (OUT/'metrics.json').write_text(json.dumps(result,indent=2,allow_nan=False))
        print(name,metrics)
        del model
        torch.cuda.empty_cache()


if __name__=='__main__':
    main()

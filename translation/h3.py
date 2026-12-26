"""Paired native vs continued Qwen3-4B vocabulary with shared new rows."""
import hashlib
import json
import random
import time
from pathlib import Path

import torch
from torch import nn
from torch.nn.utils import parametrize
from tokenizers import Tokenizer
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import get_peft_model, LoraConfig

from translation.h7 import fit, evaluate, OUT, SEED
from translation.fit import load, prompt
from evaluation.statistical_tests import ChapterSamples


class NewRows(nn.Module):
    def __init__(self, original, native, extended):
        super().__init__()
        self.start = len(native)
        self.end = len(extended)
        assert self.start == 151669 and self.end == 151797 and self.end <= original.size(0)
        # Each new byte BPE piece may itself contain incomplete UTF-8 bytes.
        # Recover its decomposition from the original BPE model directly.
        old = native.backend_tokenizer.model
        pieces = [extended.convert_ids_to_tokens(i) for i in range(self.start, self.end)]
        ids = [[p.id for p in old.tokenize(s)] for s in pieces]
        assert all(len(seq)>1 for seq in ids)
        self.rows = nn.Parameter(torch.stack([original[seq].float().mean(0) for seq in ids]))

    def forward(self, weight):
        return torch.cat((weight[:self.start],self.rows.to(weight.dtype),weight[self.end:]))


@torch.inference_mode()
def retention(model,tok):
    model.eval()
    text=Path('README.md').read_text()
    ids=tok.encode(text,add_special_tokens=False)
    x=torch.tensor([ids],device='cuda')
    return model(input_ids=x,labels=x,use_cache=False).loss.item()*(len(ids)-1)/len(text.encode())


def main():
    if hashlib.sha256(Path('model/config.json').read_bytes()).hexdigest()!='8ba006f74fecfaaeb392872a60f4a480e7ec9860153d2e1b769ec81f9a147f8a':
        raise ValueError('Expected Qwen3-4B')
    OUT.mkdir(exist_ok=True)
    train,dev=load()
    random.Random(SEED).shuffle(train)
    pairs=[(prompt(r['de']).removesuffix('\nEnglish:'),r['en']) for r in train]
    native=AutoTokenizer.from_pretrained('model',padding_side='left')
    extended=AutoTokenizer.from_pretrained('model',padding_side='left')
    extended._tokenizer=Tokenizer.from_file('data/local/continued.json')
    assert native.get_vocab().items()<=extended.get_vocab().items()
    samples=ChapterSamples([r['chapter'] for r in dev])
    scores,result={},{}
    for name,tok in [('native',native),('extended',extended)]:
        start=time.monotonic()
        torch.manual_seed(SEED)
        model=AutoModelForCausalLM.from_pretrained('model',dtype=torch.bfloat16).cuda()
        model=get_peft_model(model,LoraConfig(r=8,lora_alpha=16,target_modules=['q_proj','v_proj'],
                                              task_type='CAUSAL_LM',lora_dropout=0.))
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={'use_reentrant':False})
        if name=='extended':
            inp,out=model.get_input_embeddings(),model.get_output_embeddings()
            assert inp.weight is out.weight and not inp.weight.requires_grad
            shared=NewRows(inp.weight,native,extended)
            initial=shared.rows.detach().clone()
            for layer in (inp,out):
                parametrize.register_parametrization(layer,'weight',shared)
        targets=fit(model,tok,pairs)
        if name=='extended':
            assert torch.all((shared.rows-initial).abs().sum(dim=1)>0)
            torch.save(shared.rows.detach().cpu(),OUT/'rows.pt')
            for layer in (inp,out):
                parametrize.remove_parametrizations(layer,'weight',leave_parametrized=False)
            with torch.no_grad():
                inp.weight[shared.start:shared.end].copy_(shared.rows)
            assert inp.weight is out.weight
        model.save_pretrained(OUT/name,save_embedding_layers=False)
        metrics,preds=evaluate(model,tok,dev,name)
        metrics.update(english_nats_per_byte=retention(model,tok),targets=targets,
                       source_tokens=sum(len(tok.encode(r['de'])) for r in dev),
                       seconds=time.monotonic()-start)
        result[name]=metrics
        scores[name]=samples.scores(preds,[[r['en'] for r in dev]])
        if name=='extended':
            result['extended minus native']=samples.summarize(scores[name]-scores['native'])
        (OUT/'metrics.json').write_text(json.dumps(result,indent=2,allow_nan=False))
        print(name,metrics)
        del model
        torch.cuda.empty_cache()


if __name__=='__main__':
    main()

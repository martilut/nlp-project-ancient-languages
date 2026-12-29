import csv,json,torch
from qport import render
@torch.inference_mode()
def evaluate(model,tok,dev,name):
    model.eval()
    system = {}
    with (OUT/(name+'.csv')).open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['id','prediction','hit_limit'])
        for i in range(0,len(dev),16):
            rows=dev[i:i+16]
            inputs=tok([render(tok,r['de']) for r in rows],padding=True,
                       add_special_tokens=False,return_tensors='pt').to('cuda')
            inputs={k:v for k,v in inputs.items() if k in ('input_ids','attention_mask')}
            out=model.generate(**inputs,max_new_tokens=896,do_sample=False,
                               pad_token_id=tok.pad_token_id,temperature=None,top_k=None,top_p=None,use_cache=True)[:,inputs['input_ids'].size(1):]
            for row,ids in zip(rows,out.tolist(),strict=True):
                eos_values=model.generation_config.eos_token_id
                stop=set(eos_values if isinstance(eos_values,list) else [eos_values])
                hit=not stop.intersection(ids)
                reason=tok.convert_tokens_to_ids('</think>') in ids or tok.convert_tokens_to_ids('<think>') in ids
                span=ids[ids.index(tok.convert_tokens_to_ids('</think>'))+1:] if tok.convert_tokens_to_ids('</think>') in ids else ([] if reason else ids)
                pred=tok.decode(span,skip_special_tokens=True).strip()
                if '<think>' in pred or '</think>' in pred:
                    reason=True
                    pred=''

                system[row['id']]=dict(prediction=pred,hit_limit=hit)
                writer.writerow([row['id'],pred,hit])
                end=next((k+1 for k,t in enumerate(ids) if t in stop),len(ids))
                assert end and (end==896 or ids[end-1] in stop)
                assert all(x==tok.pad_token_id for x in ids[end:])
                with (OUT/(name+'.trace')).open('a') as trace:
                    print(json.dumps(dict(id=row['id'],raw=ids,reason=reason,stop=sorted(stop),pad=tok.pad_token_id,
                          eos=ids[end-1] in stop,length=end,cap=end==896,width=inputs['input_ids'].size(1),batch=i//16)),file=trace)
            print('STEP',name,'rows',i+len(rows),flush=True)
    return dict(empty=sum(not p['prediction'] for p in system.values()),capped=sum(p['hit_limit'] for p in system.values())),[system[r['id']]['prediction'] for r in dev]

import csv,json,torch
from translation.fit import prompt
def chat(tok, text):
    return tok.apply_chat_template([dict(role='user',content=text)],tokenize=False,
                                   add_generation_prompt=True,enable_thinking=False)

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
                stops=model.generation_config.eos_token_id
                stop=set(stops if isinstance(stops,list) else [stops])
                end=next((k+1 for k,t in enumerate(ids) if t in stop),len(ids))
                assert end and (end==896 or ids[end-1] in stop)
                assert all(x==tok.pad_token_id for x in ids[end:])
                with (OUT/(name+'.trace')).open('a') as trace:
                    print(json.dumps(dict(id=row['id'],raw=ids,stop=sorted(stop),pad=tok.pad_token_id,
                          eos=ids[end-1] in stop,length=end,cap=end==896,width=inputs.input_ids.size(1),batch=i//16)),file=trace)
            print('STEP',name,'rows',i+len(rows),flush=True)
    return dict(empty=sum(not p['prediction'] for p in system.values()),capped=sum(p['hit_limit'] for p in system.values())),[system[r['id']]['prediction'] for r in dev]

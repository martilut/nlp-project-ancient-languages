import torch,unicodedata,time
PROMPT = ("Translate the following Early New High German fencing passage into modern English. "
          "Preserve technical meanings, participants, sequence and uncertainty. "
          "Return only the translation, without commentary.\n\n")
def words(s):
    # Maximal runs of Unicode letters, including attached combining marks.
    w = []
    for c in s:
        if c.isalpha() or (w and unicodedata.category(c).startswith('M')):
            w.append(c)
        elif w:
            yield ''.join(w)
            w = []
    if w:
        yield ''.join(w)



def chunks(text, tok):
    if len(tok(text, verbose=False).input_ids) <= 460:
        return [text]
    parts = text.split()
    if len(parts) < 2:
        raise ValueError('Single word exceeds NLLB input budget')
    mid = len(parts)//2
    return chunks(' '.join(parts[:mid]), tok) + chunks(' '.join(parts[mid:]), tok)


def inputs(key, tok, text):
    if key == 'nllb':
        return [tok(t, return_tensors='pt') for t in chunks(text, tok)]
    message = [{'role':'user', 'content':PROMPT + text}]
    opts = {'enable_thinking':False} if key.startswith('qwen') else {}
    ids = tok.apply_chat_template(message, tokenize=True, add_generation_prompt=True,
                                  return_dict=True, return_tensors='pt', **opts)
    return [ids]


@torch.inference_mode()
def translate(key, tok, model, text):
    batches = inputs(key, tok, text)
    sizes = [len(tok.encode(' '+w, add_special_tokens=False)) for w in words(text)]
    opts = dict(do_sample=False, num_beams=1, use_cache=True, pad_token_id=tok.pad_token_id)
    if key == 'nllb':
        opts['forced_bos_token_id'] = tok.convert_tokens_to_ids('eng_Latn')
        assert opts['forced_bos_token_id'] != tok.unk_token_id
    else:
        opts.update(temperature=None, top_p=None, top_k=None)
    parts, generated, limited = [], 0, False
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    start = time.perf_counter()
    for batch in batches:
        batch = batch.to('cuda')
        cap = 510 if key == 'nllb' else 1536
        seq = model.generate(**batch, **opts, max_new_tokens=cap)[0]
        new = seq[1:] if key=='nllb' else seq[batch.input_ids.shape[1]:]
        generated += len(new)
        limited |= len(new) >= cap
        parts.append(tok.decode(new, skip_special_tokens=True).strip())
    torch.cuda.synchronize()
    return dict(prediction=' '.join(parts).strip(), chunks=len(parts), hit_limit=limited,
                empty_part=any(not p for p in parts), generated_tokens=generated,
                input_tokens=sum(b.input_ids.shape[1] for b in batches),
                fertility=sum(sizes)/len(sizes), split_pct=100*sum(n>1 for n in sizes)/len(sizes),
                seconds=time.perf_counter()-start, peak_GiB=torch.cuda.max_memory_allocated()/2**30,
                gpu=torch.cuda.get_device_name(0))

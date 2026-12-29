"""One unmerged PEFT model, three active adapters in turn and one shared prefix."""
import torch

def next_token(logits):
    """Average normalized probabilities, preserving one equal vote per adapter."""
    if len(logits) != 3 or len({x.shape for x in logits}) != 1:
        raise ValueError('Three matching logits required')
    average = sum(torch.softmax(x.float(), dim=-1) for x in logits) / 3
    if not torch.isfinite(average).all():
        raise ValueError('Nonfinite predictive distribution')
    return average.argmax(-1)


@torch.inference_mode()
def generate(model, input_ids, attention_mask, adapters, eos_ids, pad, limit=896):
    if len(set(adapters)) != 3 or not eos_ids or limit < 1:
        raise ValueError('Expected three distinct adapters, EOS IDs and a positive limit')
    if model.training or not attention_mask[:, -1].all():
        raise ValueError('Evaluate with left padding')
    ids, mask = input_ids, attention_mask
    caches = [None] * 3
    position = (mask.long().cumsum(-1) - 1).masked_fill(mask == 0, 1)
    stop = torch.tensor(eos_ids, device=ids.device)
    done = torch.zeros(len(ids), dtype=torch.bool, device=ids.device)
    emitted = []
    for _ in range(limit):
        logits = []
        for j, adapter in enumerate(adapters):
            model.set_adapter(adapter)
            out = model(input_ids=ids, attention_mask=mask, position_ids=position,
                        past_key_values=caches[j], use_cache=True, logits_to_keep=1,
                        return_dict=True)
            caches[j] = out.past_key_values
            if caches[j] is None:
                raise RuntimeError('Missing adapter cache')
            logits.append(out.logits[:, -1, :].float())
        if len(set(map(id, caches))) != 3:
            raise RuntimeError('Cache alias')
        token = next_token(logits).masked_fill(done, pad)
        emitted.append(token)
        done |= torch.isin(token, stop)
        if done.all():
            break
        ids = token[:, None]
        position = position[:, -1:] + 1
        mask = torch.cat([mask, torch.ones_like(mask[:, :1])], dim=1)
    return torch.stack(emitted, dim=1)

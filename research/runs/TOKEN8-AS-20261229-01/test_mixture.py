from types import SimpleNamespace
import torch
from mixture import next_token, generate

x = torch.tensor([[2., 0.]])
y = torch.tensor([[0., 10.]])
assert next_token([x, x, y]).item() == 0
assert (x+x+y).argmax().item() == 1
try:
    next_token([x, x, y * float('nan')])
except ValueError:
    pass
else:
    raise AssertionError('NaN accepted')


class Toy:
    training = False
    def set_adapter(self, name):
        self.name = name
    def __call__(self, input_ids, attention_mask, position_ids, past_key_values, **kwargs):
        if past_key_values is None:
            assert position_ids.tolist() == [[1,0,1],[0,1,2]]
            seq = [self.name]
        else:
            assert past_key_values[0] == self.name
            assert position_ids.tolist() == [[2],[3]]
            assert input_ids.tolist() == [[2],[1]]
            assert attention_mask.shape == (2,4)
            seq = past_key_values+[1]
        z = torch.zeros(2,1,3)
        z[0,0,2] = z[1,0,len(seq)] = 9
        return SimpleNamespace(logits=z,past_key_values=seq)
ids = torch.tensor([[0,1,1],[1,1,1]])
assert generate(Toy(),ids,ids.ne(0).long(),('a','b','c'),[2],0).tolist() == [[2,0],[1,2]]
print('Mixture arithmetic, finite checks, cache identity, positions, EOS and padding passed')

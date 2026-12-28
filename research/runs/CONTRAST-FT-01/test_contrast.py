from contrast import foils, positions, objective
import torch

r = dict(id=10, de='lincken rechten nit', en='Keep left and do not cut.')
assert {t[0] for t in foils(r)} == {'direction','negation'}
assert len(positions(r,lambda s:list(map(ord,s)),list(map(ord,r['en']))))==2
assert not list(foils(dict(r,de='Nichts')))
assert not list(foils(dict(r,en='He did not only parry.')))
labels=torch.tensor([[-100,-100,4,5,0]])
x=torch.zeros((1,5,9),requires_grad=True)
pairs=[(0,4,3),(1,5,6)]
assert objective(x,labels,pairs,0).item()==0
z=objective(x,labels,pairs,2)
torch.testing.assert_close(z,torch.nn.functional.softplus(torch.tensor(1.))*4/3)
z.backward()
assert x.grad[0,1,4]<0 and x.grad[0,1,3]>0 and x.grad[0,2,5]<0 and x.grad[0,2,6]>0
assert x.grad.count_nonzero()==4
try: objective(x,labels,[(1,4,3)],2)
except ValueError: pass
else: raise AssertionError('alignment guard failed')
print('Synthetic generation, alignment, objective and gradient checks passed')

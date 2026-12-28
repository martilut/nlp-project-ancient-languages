from gpu import *
import unittest
class Checks(unittest.TestCase):
 def test_limits(self):
  check_time(60,2820)
  for t,p in [(2880,0),(60,2821),(2900,0)]:
   self.assertRaises(TimeoutError,check_time,t,p)
 def test_toy(self):
  import torch
  from transformers import MarianConfig,MarianMTModel
  cfg=MarianConfig(vocab_size=20,decoder_start_token_id=19,pad_token_id=19,eos_token_id=0,d_model=16,encoder_attention_heads=2,decoder_attention_heads=2,encoder_layers=1,decoder_layers=1,encoder_ffn_dim=32,decoder_ffn_dim=32)
  class Tokenizer:
   def decode(self,v,**kw):return str(v)
  def once():
   torch.manual_seed(42)
   m=MarianMTModel(cfg)
   opt=torch.optim.AdamW(m.parameters(),lr=1e-5)
   z=torch.tensor([[3,5,0]])
   m(input_ids=z,attention_mask=torch.ones_like(z),labels=z).loss.backward()
   torch.nn.utils.clip_grad_norm_(m.parameters(),1,error_if_nonfinite=True)
   opt.step()
   a=generate(m,Tokenizer(),[3,5,0],torch,4)
   assert 0<a[1]<=4
   return a
  assert once()==once()
if __name__=='__main__':unittest.main()

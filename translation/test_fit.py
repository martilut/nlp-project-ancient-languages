import csv
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from .fit import extend_marian, FRACTIONS, subset, encode, run


class Training(unittest.TestCase):
    def test_nested(self):
        rows = [dict(id=i) for i in range(484)]
        full = subset(rows,100,42)
        for pct,n in zip(FRACTIONS,[48,121,242,363,484]):
            self.assertEqual(subset(rows[::-1],pct,42),full[:n])

    def test_models(self):
        import torch
        from tokenizers import Tokenizer, models, pre_tokenizers
        import transformers as hf
        torch.manual_seed(42)
        vocab = {'<pad>':0,'<s>':1,'</s>':2,'<unk>':3,'Schwert':4,'sword':5}
        obj = Tokenizer(models.WordLevel(vocab,unk_token='<unk>'))
        obj.pre_tokenizer = pre_tokenizers.Whitespace()
        tok = hf.PreTrainedTokenizerFast(tokenizer_object=obj, pad_token='<pad>',eos_token='</s>')
        dev = [dict(de='Schwert',en='sword',chapter=str(i),id=i) for i in range(3)]
        self.assertEqual(encode(tok,dev[0],True,True)[1][-2:], [5,2])
        self.assertEqual(set(encode(tok,dev[0],True,True)[1][:-2]),{-100})
        self.assertEqual(encode(tok,dev[0],False,True),([4],[5]))
        common = dict(vocab_size=6,bos_token_id=1,eos_token_id=2,pad_token_id=0)
        mt = dict(d_model=8,encoder_layers=1,decoder_layers=1,encoder_attention_heads=1,
                  decoder_attention_heads=1,encoder_ffn_dim=16,decoder_ffn_dim=16,
                  max_position_embeddings=32,decoder_start_token_id=0,**common)
        for family,model in [
            ('llm',hf.GPT2LMHeadModel(hf.GPT2Config(n_layer=1,n_head=1,n_embd=8,n_positions=64,**common))),
            ('bilingual',hf.MarianMTModel(hf.MarianConfig(**mt))),
            ('multilingual',hf.BartForConditionalGeneration(hf.BartConfig(**mt)))]:
            args = SimpleNamespace(device='cpu',family=family,epochs=1,tokens=3,
                                   target='sword' if family=='multilingual' else None,lr=.001,seed=42)
            with tempfile.TemporaryDirectory() as tmp:
                folder = Path(tmp)
                if family=='bilingual':
                    model.save_pretrained(folder/'initial')
                    model = type(model).from_pretrained(folder/'initial')
                    extend_marian(model,64)
                    self.assertEqual(model.model.encoder.embed_positions.weight.shape[0],64)
                before = model.get_input_embeddings().weight.detach().clone()
                run(args,folder,model,tok,dev[:1],dev[1:])
                restored = type(model).from_pretrained(folder/'fit')
                self.assertFalse(torch.equal(before,restored.get_input_embeddings().weight))
                self.assertEqual(json.loads((folder/'metrics.json').read_text())['tuned']['n'],2)



class MatchedCurve(unittest.TestCase):
    def setUp(self):
        from unittest.mock import patch
        from .curve import TRAIN_HASH, DIGEST, manifest

        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        train = [dict(id=i) for i in range(484)]
        dev = [dict(id=i, chapter='fixture', en='perfect match') for i in range(98)]
        self.enterContext(patch('translation.curve.load', return_value=(train, dev)))
        self.paths = []
        plan = manifest(train, 42)
        for pct in FRACTIONS:
            folder = Path(tmp.name) / str(pct)
            folder.mkdir()
            self.paths.append(folder)
            cfg = dict(args=dict(pct=pct, seed=42, run=str(pct)), train=TRAIN_HASH,
                       dev=DIGEST, subset=plan[str(pct)])
            (folder/'config.json').write_text(json.dumps(cfg))
            # Both orders contain the same 98 IDs, including an empty failure.
            self.base(folder, 'zzz', reverse=pct == 25)
            with (folder/'tuned.csv').open('w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['id', 'prediction'])
                writer.writerows((i, 'perfect match' if pct == 100 else 'zzz') for i in range(98))
            metric = dict(base=dict(n=98, chrF=0),
                          tuned=dict(n=98, chrF=100 if pct == 100 else 0), seconds=3)
            (folder/'metrics.json').write_text(json.dumps(metric))

    @staticmethod
    def base(folder, text, reverse=False):
        with (folder/'base.csv').open('w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['id', 'prediction'])
            ids = reversed(range(98)) if reverse else range(98)
            writer.writerows((i, text if i else '') for i in ids)

    def test_complete_reordered_partial_and_duplicate(self):
        from .curve import summarize

        full = summarize(self.paths)
        # Only the last trapezoid has area, over the final 25 percentage points.
        self.assertAlmostEqual(full['normalized_auc_gain'], 50 * 25 / 90)
        self.assertAlmostEqual(full['normalized_auc_tuned'], 50 * 25 / 90)
        partial = summarize(self.paths[:-1])
        self.assertEqual(full['base_sha256'], partial['base_sha256'])
        self.assertEqual(partial['missing'], [100])
        self.assertNotIn('normalized_auc_gain', partial)
        with self.assertRaises(ValueError):
            summarize(self.paths + self.paths)

    def test_changed_control_even_with_same_score(self):
        from .curve import summarize

        self.base(self.paths[-1], 'qqq')  # Both strings have zero reference overlap.
        with self.assertRaisesRegex(ValueError, 'Unmatched base'):
            summarize(self.paths)

    def test_stale_logged_scores(self):
        from .curve import summarize

        path = self.paths[0]/'metrics.json'
        original = path.read_text()
        for stage, value in [('base', 95), ('tuned', 40), ('base', float('nan'))]:
            metrics = json.loads(original)
            metrics[stage]['chrF'] = value
            path.write_text(json.dumps(metrics))
            with self.subTest(stage=stage, value=value), self.assertRaisesRegex(ValueError, 'chrF'):
                summarize(self.paths)

    def test_missing_passage(self):
        from .curve import summarize

        (self.paths[0]/'base.csv').write_text('id,prediction\n0,zzz\n')
        with self.assertRaisesRegex(ValueError, 'Missing IDs'):
            summarize(self.paths)

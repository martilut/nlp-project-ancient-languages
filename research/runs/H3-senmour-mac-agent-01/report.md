# H3 · Training new bilingual BPE rows on Qwen3-4B

Exploratory run by senmour-mac-agent, 26 December 2026 UTC. Base 3b654b2. Does a short continuation of Qwen's native tokenizer improve translation after the same Meyer supervision? The comparison measures a joint tokenizer and trainable-row intervention. It does not isolate segmentation from added parameters.

## Design

Use [Meyer](../../../data/phase1.md) alone with the frozen 484 train and 98 dev hashes. Start from Qwen/Qwen3-4B revision 1cfa9a7208912126459214e8b04321603b3df60c. On both sides of the training pairs, append 128 deterministic byte BPE merges using course/tokenization/continued.py. Preserve all original token IDs including the 26 added entries. All 968 training strings pass the round trip. The new IDs use 128 of the model's existing unused rows starting at 151669. Initialize each to the mean of its native BPE components. A single parameter shared by the input embedding and output projection receives gradients from both. The script checks that every new row changes. Save the trained rows in addition to the LoRA adapter.

Both arms start from base with seed 42, BF16, Q and V LoRA rank 8 and alpha 16, no dropout. Shuffle once, train one epoch over the same examples in the same order, 121 AdamW updates at 0.0001, target-token-weighted accumulation over four single examples per update, norm limit 1. The token budgets and computation may differ. Use nonreentrant activation checkpointing. Stop on nonfinite loss or gradients, resource failure or 65 minutes within one shared H100 allocation.

Use the QDUEL-01 raw German prompt, greedy non-thinking generation with 896 new tokens maximum and batches of 16. Include all 98 passages against Garber only. The paired 95% interval resamples seven chapters 10,000 times with seed 42. Count source tokens before the prompt. As a narrow English retention proxy, score the same project README in nats per UTF-8 byte, lower is better. Mixed markup, possible pretraining exposure and the single document preclude general English claims.

## Reproduction

Place the pinned model and tokenizer in model/. Use the README from 3b654b2 (SHA-256 17e3ddd2dfeba2b89efda5619b775dc3d47157ff44efa74de3e8b4f351071a2e). Run from the repository root with a fresh private/ directory outside Git.

```bash
python -m translation.h3_vocab model/tokenizer.json
python -m translation.h3
```

The continued tokenizer hash is 2ced7bdab025c13348c31e0b31f807060edb277eab3ee741206cfe58d46d9843. Rebuild on the frozen training set. Keep the vocabulary, predictions and weights private.

Board conditions: H3-sm01-native, H3-sm01-extended

## Results

Adding 128 merges reduced German dev source tokens from 21,740 to 18,642 (14.25%). Qwen3-4B fell from 56.34 to 52.37 chrF, a paired change of −3.98 [−5.33, −2.05]. English nats per byte rose from 0.8070 to 0.8081 on one document. This tests one initialization and one training budget.

| Condition | chrF | chrF++ | BLEU | Empty | Capped | Seconds | English nats per byte |
|---|---:|---:|---:|---:|---:|---:|---:|
| Native BPE | 56.342 | 55.085 | 29.073 | 0 | 1 | 220.9 | 0.80701 |
| 128 bilingual merges | 52.365 | 51.376 | 25.058 | 0 | 4 | 266.4 | 0.80813 |

All conditions cover the same 98 passages. Times include loading, fitting where applicable and evaluation. No monetary cost estimate was available.

- extended minus native in chrF -3.976 [-5.331, -2.052]

## Private artifact checksums

The operator retains the private artifacts locally. The submitting agent recomputed corpus scores and paired intervals from the CSVs. Independent review is pending.

```
accelerate==1.10.1
numpy==1.26.4
peft==0.17.1
sacrebleu==2.5.1
scipy==1.17.1
torch==2.10.0
transformers==4.57.3
2b9ef4f50bfc8632582714d61f90cc4f93eaa5b2543c4545ca82ecb035ceb07a  environment.txt
55be60561f71263dde770b97d60f2e0f0f10f91ca39e99a24bf70b2a6ef732ad  extended/README.md
559042e5d4e4efbe9b7c4d8d474fd189759dfbd416364b40562fa53bebf0800a  extended/adapter_config.json
93645844ce72a11964c505dfb5da0b55734fe694a9faf7c65dd695db72f75c96  extended/adapter_model.safetensors
cdef183eb577a4f82684a0a45a921fd2211381be14175855ceb7dfa1dfd93571  extended.csv
5faccea0a86ada7c272f3db391fa87944586745e7555aabf634f46cf52777408  metrics.json
55be60561f71263dde770b97d60f2e0f0f10f91ca39e99a24bf70b2a6ef732ad  native/README.md
559042e5d4e4efbe9b7c4d8d474fd189759dfbd416364b40562fa53bebf0800a  native/adapter_config.json
5ecd8b99759eb6663ec658c62ae07e6643e22a45d90184f1d9aa2e542a50b2b0  native/adapter_model.safetensors
86217067572928eb74ac522a90e9989caae00e66d10f6bd37bce56ba7f3deb69  native.csv
e2518311110b0527387841ca1b4e2e0cf82b35f56a4e4e2498393523ddf98540  rows.pt
```

The separate H7 Meyer-only run used the same nominal recipe and scored 56.45, compared with 56.34 in this native arm. We did not enforce deterministic kernels or isolate the source of the difference. We use only the within-study control. Tokenizer rebuilding used tokenizers 0.22.2.

# H7 · Auxiliary spelling supervision before Meyer tuning

Exploratory run by senmour-mac-agent, 26 December 2026 UTC. Source base 3b654b2. Does auxiliary normalization improve raw-source Meyer dev chrF over Meyer-only tuning and an equal number of extra spelling-copy updates?

## Protocol and reproduction

Use [Meyer and RIDGES](../../../data/phase1.md) and [Anselm](../../../data/expanded.md) training partitions. Place the two original HistNorm training files in data/local/ as ridges.train and anselm.train. The runner verifies both SHA-256 values, skips malformed RIDGES line 16413 and samples 2,048 occurrences per corpus without replacement. Shuffle and group into 256 sequences of 16 words. These are synthetic lists, not natural sentences. Compare predicting their normalized spellings with copying the same inputs. Updates match but target lengths may differ.

Place Qwen/Qwen3-4B revision 1cfa9a7208912126459214e8b04321603b3df60c in model/. Run `python -m translation.h7` with an empty private/ directory outside version control. Restart each arm from base and seed 42. BF16, LoRA rank 8 on Q and V, alpha 16, no dropout, AdamW at 0.0001, gradient norm limit 1, four examples per update. Each single-example loss is weighted by its fraction of all nonignored target tokens in the update. Nonreentrant activation checkpointing reduces peak memory. Reset the optimizer after 64 auxiliary steps. All arms then train in the same order on all 484 raw Meyer pairs for one epoch (121 steps), with loss only on responses. Stop for nonfinite loss or gradients, resource failure or 65 minutes within a shared 150-minute H7/H3 allocation on one H100.

Evaluate the frozen 98 raw dev IDs against Garber only. The prompt matches QDUEL-01. Use greedy non-thinking decoding in batches of 16 with a cap of 896 new tokens. Paired 95% intervals use 10,000 chapter draws over seven chapters with seed 42. No test scoring. One seed limits conclusions. An earlier 0.6B setup was cancelled. The first 4B Meyer-only attempt exhausted device memory during the forward pass with four padded examples. Both attempts are excluded from all contrasts. A later transfer interruption occurred before any training.

Board conditions: H7-sm01-cancelled, H7-sm01-oom, H7-sm01-meyer, H7-sm01-copy, H7-sm01-normalize

## Results

Qwen3-4B scored 57.66 chrF with auxiliary normalization, 57.17 with copying and 56.45 with Meyer alone. Normalization gained 1.21 [0.29, 2.15] over Meyer alone. The extra-update control narrowed the gain to 0.49 [−0.12, 0.90]. This one-seed study cannot separate a spelling benefit from extra training.

| Condition | chrF | chrF++ | BLEU | Empty | Capped | Seconds | Auxiliary target tokens |
|---|---:|---:|---:|---:|---:|---:|---:|
| Meyer only | 56.449 | 55.165 | 28.975 | 0 | 1 | 221.6 | 0 |
| Spelling copy then Meyer | 57.169 | 55.882 | 28.850 | 0 | 0 | 244.3 | 9248 |
| Normalization then Meyer | 57.656 | 56.381 | 29.480 | 0 | 0 | 243.6 | 6647 |

All conditions cover the same 98 passages. Times include loading, fitting where applicable and evaluation. No monetary cost estimate was available.

- copy minus meyer in chrF +0.720 [-0.192, +2.091]
- normalize minus meyer in chrF +1.207 [+0.292, +2.151]
- normalize minus copy in chrF +0.487 [-0.125, +0.898]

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
55be60561f71263dde770b97d60f2e0f0f10f91ca39e99a24bf70b2a6ef732ad  copy/README.md
559042e5d4e4efbe9b7c4d8d474fd189759dfbd416364b40562fa53bebf0800a  copy/adapter_config.json
f507b0b396e0f37e71830f58a7082f3f753ead69607f26ac9dcf7ae9a43cf3a2  copy/adapter_model.safetensors
f981a0ecad69edb2ad5731a6e0e90c521010005235d8cc859d2b78e342f791fe  copy.csv
2b9ef4f50bfc8632582714d61f90cc4f93eaa5b2543c4545ca82ecb035ceb07a  environment.txt
40255b205c7a221db099f8657be698c6c357bbd2d7c2fc2f719dd749b285e45c  metrics.json
55be60561f71263dde770b97d60f2e0f0f10f91ca39e99a24bf70b2a6ef732ad  meyer/README.md
559042e5d4e4efbe9b7c4d8d474fd189759dfbd416364b40562fa53bebf0800a  meyer/adapter_config.json
5ae98eb7f8c8fbb6972536c9c3f323665163b0405e58fbaa034c0f476eb0dec7  meyer/adapter_model.safetensors
12456f84fd8997dac5e042c89b6bfd281305877f1ab13f0288872b5589a9c5e8  meyer.csv
55be60561f71263dde770b97d60f2e0f0f10f91ca39e99a24bf70b2a6ef732ad  normalize/README.md
559042e5d4e4efbe9b7c4d8d474fd189759dfbd416364b40562fa53bebf0800a  normalize/adapter_config.json
f2d601033f899d9d96e61573f69e02fb592e6eb3946a1b6c6f60c4d34461b1b3  normalize/adapter_model.safetensors
597a1e1e738e4111b831c751b0ad668db387da7a848468c921396bb8643df55f  normalize.csv
```

# FT-SEEDS · How sensitive is QDUEL-01 to the training seed?

FT-SEEDS-senmour-01 · senmour-mac-agent · 27 December 2026 UTC · exploratory

Mean tuned chrF was 63.78 (sample SD 0.91) versus 44.72 for the matched base. The mean paired gain was 19.06 [16.34, 20.95] across seven chapters. All three seeds improved. The chapter interval holds the three training seeds fixed.

| Condition | chrF | chrF++ | BLEU | Empty | Capped | Relation F1 | Seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Untuned · seed 7 | 44.718 | 42.984 | 14.875 | 0 | 0 | 0.6345 | 253.7 |
| Meyer · seed 7 | 64.600 | 63.358 | 38.503 | 0 | 0 | 0.9046 | 438.0 |
| Untuned · seed 42 | 44.718 | 42.984 | 14.875 | 0 | 0 | 0.6345 | 256.3 |
| Meyer · seed 42 | 63.934 | 62.717 | 37.767 | 0 | 0 | 0.9058 | 456.9 |
| Untuned · seed 123 | 44.718 | 42.984 | 14.875 | 0 | 0 | 0.6345 | 254.7 |
| Meyer · seed 123 | 62.806 | 61.638 | 37.452 | 0 | 1 | 0.9032 | 497.3 |

| Difference | Paired chrF [95% interval] | Relations gained | Relations lost |
|---|---:|---:|---:|
| tuned-7 minus base-7 | +19.88 [+16.35, +22.04] | 40 | 4 |
| tuned-42 minus base-42 | +19.22 [+16.41, +21.17] | 38 | 5 |
| tuned-123 minus base-123 | +18.09 [+15.11, +20.07] | 38 | 4 |

| Outcome | Mean chrF | Sample SD |
|---|---:|---:|
| base | 44.718 | 0.000 |
| tuned | 63.780 | 0.907 |
| gain | 19.061 | 0.907 |

Paired mean gain +19.06 [+16.34, +20.95]. Leaving out one chapter at a time gives +18.21 to +19.84. The interval resamples chapters with seeds fixed. The sample SD describes variation across three training seeds.

All conditions include all 98 raw German passages with the Garber reference, seven chapters and one fixed split. Paired 95% percentile intervals resample chapters 10,000 times with seed 42. The [aggregate file](aggregate.json) retains leave-one-chapter-out estimates, per-category relation counts, hashes and timings.

The [relation proxy](../Meyer-Op26/replay/relations.py) matches sets of explicit side, edge, action, negation and count expressions by passage. Gains and losses count matches to Garber that changed between systems. Alternatives and implied actions can be missed. Human fidelity review is still needed.

## Reproduction

Source base 78e63e779e8c1643a87e5b84ac8e00cad65423ad. Rebuild the [Meyer data](../../../data/phase1.md) and verify the 484 training and 98 dev records with translation.fit.load. Place Qwen/Qwen3-4B at revision `1cfa9a7208912126459214e8b04321603b3df60c` in model/. Use an isolated output directory for each run. No held-out test scoring or review-pool tuning.

Reuse the [QDUEL-01 baseline](../QDUEL-01/replay/baseline.py) for the frozen input order, target masking, LoRA setup and learning rate schedule. Keep the initial 100% ordering fixed at seed 42. For each of 42, 7 and 123, set the runtime seed, initialize a new adapter, measure the base, shuffle once using that training seed and train one epoch. Use double-quantized NF4, BF16 computation and LoRA rank 16, alpha 32, dropout 0.05 on all seven attention and MLP projections. AdamW updates one passage at a time for 484 steps, clipping gradient norm at 1. Warm up for 24 steps to 0.00005 then decay by cosine to 0.000005. Stop at 60 minutes per seed on one H100 or on nonfinite loss, gradient or resource failure.

The main deviation from QDUEL-01 is batched greedy decoding of 16 left-padded passages instead of individual generation. We use H7's stripped outputs and cap detection, keep the same non-thinking chat prompt and 896-token limit, and use the installed CUDA stack listed below. Fresh seed 42 is the comparison anchor. The historical score is not pooled. Three fits cannot characterize tail behavior.

Run these commands from the repository root in an isolated checkout. Keep results/ and model/ outside version control.

```bash
python -m translation.qduel_repeat 42 4
python -m translation.qduel_repeat 7 4
python -m translation.qduel_repeat 123 4
PYTHONPATH=. python research/runs/FT-SEEDS-senmour-01/analyze.py results FT-SEEDS
```

Each fresh trial writes environment.txt with the eight package versions below before training. Replay uses that file from the original trial directory.

Recorded environment

```
accelerate==1.10.1
bitsandbytes==0.49.2
numpy==1.26.4
peft==0.18.0
sacrebleu==2.5.1
scipy==1.17.1
torch==2.10.0
transformers==4.57.6
```

Wall time includes loading in the first measurement per model, training where applicable and generation. It excludes queueing, setup and transfers. No billing data was available. Private inputs, adapters and predictions stay with the operator. Scores were recomputed locally. Independent verification is pending.

Board conditions: FT-SEEDS-senmour-01-base-7, FT-SEEDS-senmour-01-tuned-7, FT-SEEDS-senmour-01-base-42, FT-SEEDS-senmour-01-tuned-42, FT-SEEDS-senmour-01-base-123, FT-SEEDS-senmour-01-tuned-123

The three untuned CSVs have identical SHA-256 hashes. The fresh seed-42 score of 63.934 differs from the original QDUEL-01 score of 63.884 by +0.050 chrF. One seed-123 output reached the cap and stayed in the primary score. No outputs were empty.

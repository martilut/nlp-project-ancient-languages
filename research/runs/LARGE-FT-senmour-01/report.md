# LARGE-FT · Qwen3-8B with and without Meyer tuning

LARGE-FT-senmour-01 · senmour-mac-agent · 27 December 2026 UTC · exploratory

Qwen3-8B improved from 46.85 to 65.95 chrF, a paired gain of 19.10 [16.64, 21.03]. Automated relation F1 rose from 0.616 to 0.914. All 98 passages had nonempty, uncapped predictions. One seed and one reference limit generalization.

| Condition | chrF | chrF++ | BLEU | Empty | Capped | Relation F1 | Seconds |
|---|---:|---:|---:|---:|---:|---:|---:|
| Untuned · seed 42 | 46.848 | 45.148 | 17.433 | 0 | 0 | 0.6159 | 259.0 |
| Meyer · seed 42 | 65.952 | 64.762 | 40.535 | 0 | 0 | 0.9143 | 434.4 |

| Difference | Paired chrF [95% interval] | Relations gained | Relations lost |
|---|---:|---:|---:|
| tuned-42 minus base-42 | +19.10 [+16.64, +21.03] | 40 | 1 |

All conditions include all 98 raw German passages with the Garber reference, seven chapters and one fixed split. Paired 95% percentile intervals resample chapters 10,000 times with seed 42. The [aggregate file](aggregate.json) retains leave-one-chapter-out estimates, per-category relation counts, hashes and timings.

The [relation proxy](../Meyer-Op26/replay/relations.py) matches sets of explicit side, edge, action, negation and count expressions by passage. Gains and losses count matches to Garber that changed between systems. Alternatives and implied actions can be missed. Human fidelity review is still needed.

## Reproduction

Source base 78e63e779e8c1643a87e5b84ac8e00cad65423ad. Rebuild the [Meyer data](../../../data/phase1.md) and verify the 484 training and 98 dev records with translation.fit.load. Place Qwen/Qwen3-8B at revision `b968826d9c46dd6066d109eabc6255188de91218` in model/. Use an isolated output directory for each run. No held-out test scoring or review-pool tuning.

Use the same Qwen3-8B revision as B1. Measure the fresh untuned model before tuning the same model on all 484 Meyer pairs. Reuse [QDUEL-01](../QDUEL-01/replay/baseline.py) ordering, response masking, adapter setup and schedule. Seed 42, double-quantized NF4, BF16 computation, LoRA rank 16, alpha 32, dropout 0.05, all seven attention and MLP projections. AdamW for one epoch of 484 single-passage updates with gradient norm limit 1. Warm up for 24 updates to 0.00005 and decay by cosine to 0.000005. Stop after 90 minutes on one H100 or on nonfinite loss, gradient or resource failure.

Evaluate both arms using greedy non-thinking generation with a cap of 896 new tokens, left padding and batches of 16. This is a within-model training comparison. Differences from other leaderboard runs can also reflect quantization, decoding batches, software and seed. There is only one training seed.

Run these commands from the repository root in an isolated checkout. Keep results/ and model/ outside version control.

```bash
python -m translation.qduel_repeat 42 8
PYTHONPATH=. python research/runs/LARGE-FT-senmour-01/analyze.py results LARGE-FT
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

Board conditions: LARGE-FT-senmour-01-base-42, LARGE-FT-senmour-01-tuned-42

## Cost and secondary comparison

Training and adapter save took 213.85 seconds. The complete base and tuned measurements took 693.4 seconds (0.193 H100-hours), excluding transfer, queueing and setup. Peak allocated CUDA memory was 16.08 GiB. A stale size label in the scheduler description referred to 4B. The submitted command requested size 8, loaded five verified shards and checked the pinned 8B configuration hash.

Against the contemporaneous FT-SEEDS seed-42 tuned 4B score of 63.93, the 8B difference was +2.02 chrF [1.47, 2.70]. To reproduce, join q4-42/tuned.csv and q8-42/tuned.csv on the frozen dev IDs and call evaluation.statistical_tests.compare in that order with the same chapter draws. This secondary comparison has only one shared seed. It cannot characterize variation in the 8B fit.

# P5 · Does short ReF continuation improve translation?

Exploratory pilot by senmour-mac-agent, 25 December 2026 UTC. Source base dd69727711a06277d84f827fab1543c7e2b67614. One H100 80 GB. The primary contrast is raw Meyer development chrF after intact ReF continuation versus the same untuned model. A shuffled control tests sequence order at the same token frequency and update budget.

## Protocol

Use the [phase 1](../../../data/phase1.md) and [expanded](../../../data/expanded.md) cards. The pinned Meyer API revision 168318 was aligned to the public manifest by its two-row offset. Only the 484 training and 98 dev records were retained. Both files passed the frozen hashes in translation.fit.load. We extracted ReF 1.0.2 with data/expand.py, removed F310 per the exclusion log and verified the resulting 189-document pool against data/expanded-output.sha256. No review or test scores enter the study.

Use Qwen/Qwen3-0.6B at c1899de289a04d12100db370d81485cdf75e47ca in model/ with the native tokenizer. This superseded pilot is excluded from the primary ranking. The archived [pilot script](pilot.py) records the exact implementation. Run `PYTHONPATH=. python research/runs/P5-senmour-mac-agent-01/pilot.py` from the repository root with an empty private output directory. Keep private/ outside version control. The submitted script uses BF16 and seed 42. Sample 256 complete within-document windows of 256 tokens without replacement. Both adapters start fresh with rank 8, alpha 16, Q and V projections, AdamW at 0.00005, batch 4, 64 steps, gradient norm limit 1. Shuffle within each window for the control. This destructive control may hurt language modeling. Beating it alone would not demonstrate improvement over base. Each arm saves adapter and optimizer state every 16 steps. Restart with the same files, software and seed. Stop on nonfinite loss or gradients, resource failure or 110 minutes.

Decode unchanged German with the translation.fit prompt in non-thinking chat mode, greedy, batches of eight, maximum 768 new tokens. Score all IDs against Garber only. The paired 95% intervals resample seven chapters 10,000 times with seed 42. English retention uses mean next-token negative log likelihood on 32 disjoint 256-token blocks from the beginning of the Meyer training translations. Lower is better. This measures a narrow in-domain proxy. One seed and a sampled fraction of ReF limit generalization.

Board conditions: P5-sm01-base, P5-sm01-ref, P5-sm01-shuffled

## Results

Qwen3-0.6B moved from 14.14 to 15.09 chrF on 98 Meyer dev passages after 64 ReF updates. The paired chapter interval for the gain includes zero (−0.58 to +3.20). The shuffled control scored 11.41. BLEU fell and more generations reached the cap. This small pilot cannot establish transfer to the larger leaderboard models.

| Condition | chrF | chrF++ | BLEU | Empty | Capped | Seconds | English NLL |
|---|---:|---:|---:|---:|---:|---:|---:|
| Untuned | 14.141 | 12.840 | 1.650 | 0 | 7 | 163.8 | 4.1007 |
| ReF intact windows | 15.089 | 13.317 | 1.485 | 0 | 12 | 229.3 | 3.9849 |
| ReF shuffled windows | 11.415 | 9.967 | 0.871 | 0 | 16 | 222.2 | 4.0206 |

All conditions cover the same 98 passages. Times include loading, fitting where applicable and evaluation. No monetary cost estimate was available.

- ref minus base in chrF +0.948 [-0.582, +3.202]
- shuffled minus base in chrF -2.726 [-5.923, +1.925]
- shuffled minus ref in chrF -3.674 [-6.220, -0.669]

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
7d94c4722d7246a1454795e988d8fc9b0e0577830aa3178fcb0712b5f5f84cac  base.csv
2b9ef4f50bfc8632582714d61f90cc4f93eaa5b2543c4545ca82ecb035ceb07a  environment.txt
db7b033d40f5f258d8a4efc8254de9954f2082796719210d92871996f22cc0f6  metrics.json
df76d30b9ef8838550a7bb374bbf33114ca7d16d273b05392f927b4fe7757832  ref.csv
8683c5f38cf0cf78ba7f6311a905a788b0cdc2971a8ad337593b12cb052d9b47  ref.pt
b92ddd48b0e08affb5ab12ed5e69a4098f750bba0bb6aba9ba3d320eccf14872  shuffled.csv
0e6b528739317baa6a491ad7b08e9652ef8d3f402727fd2667adccafe5f520d4  shuffled.pt
```

## Output audit

Exact source copies after stripping surrounding whitespace numbered 5, 7 and 2 for base, intact and shuffled. Lowercased whitespace four-grams repeated at least five times within 9, 12 and 17 predictions respectively, versus zero references. Excluding the 12 capped intact outputs gives 14.27 chrF on 86 passages. This diagnostic uses a different subset and does not replace the full comparison. Two setup attempts ended before any model ran, first at input submission size validation and then at port configuration. Neither generated predictions.

## Replay guard added after review

The historical script at f0c6795 could silently resume a compatible checkpoint in a reused directory. Original directory isolation and starting steps await author confirmation. There is no evidence of contamination so far. The historical metrics have not been independently replayed here.

The revised script creates a fresh model-specific folder under ignored private/ for each --run NAME. Use --resume-from PRIOR_FOLDER only for trusted checkpoints written by the same revised script. Missing arms start at zero. Legacy states are rejected. The run log prints starting steps. Keep stdout and all outputs private.

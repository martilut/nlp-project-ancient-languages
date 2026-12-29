# ENSEMBLE-AS-20261228-01 · Selecting one translation by agreement among four Qwen adapters

ENSEMBLE · AngrySigma · 28 December 2026 · exploratory development study · automatic evaluation complete

Choosing the translation that best agreed with the other three raised corpus chrF by **0.581** against plain Qwen3-4B on 98 Meyer passages. The paired 95% chapter interval was **[+0.275, +0.825]**. The selector also scored 0.441 points above QDUEL-03, the best individual recipe in this particular group. Both estimates use a single English reference and four closely related systems.

## How the translations were chosen

We [registered the rule](https://github.com/martilut/nlp-project-ancient-languages/commit/2b8a22a2421eb53774eacb71a1bbd61292bbf45f) before running the selector. The earlier individual scores were already known. The candidate pool consists of the four frozen [QDUEL adapters](../QDUEL-01/comparison.md), each based on Qwen3-4B at `1cfa9a7208912126459214e8b04321603b3df60c`. Each trained on 484 Meyer pairs for one epoch with seed 42. The [recipe configurations](../QDUEL-01/configs.json) document quantization, prompts and training differences. We used the archived greedy outputs with their original 896-token ceiling. No additional inference, fitting or held-out test access occurred.

For each passage we computed sentence chrF in both directions for every pair of translations and averaged the two scores. Each candidate received the mean of its three pairwise scores. We selected the highest mean, breaking exact ties by the lowest run number. Every output remained eligible, including the capped QDUEL-02 output. Empty outputs would also remain eligible. The selector reads the four prediction files and commits to all choices before opening the reference file. It copies a complete English translation without editing it.

## Main result

| System | chrF | chrF++ | BLEU | Capped | Selected out of 98 |
|---|---:|---:|---:|---:|---:|
| 01 · Plain | 63.884 | 62.637 | 37.496 | 0 | 45 |
| 02 · Weapon and glossary | 63.172 | 61.953 | 37.710 | 1 | 44 |
| 03 · Glossary and retrieval | 64.024 | 62.847 | 38.041 | 0 | 9 |
| 04 · Weighted loss and accumulation | 58.983 | 57.758 | 31.515 | 0 | 0 |
| Four-way consensus | **64.465** | **63.259** | **38.414** | **0** | — |

The selector changed 53 translations relative to 01. Two passages had a tie for first. No output was empty. System 04 contributed votes even though none of its translations won. Selection frequency describes agreement with peers and cannot measure individual translation quality.

| Panel | Consensus chrF | Difference vs 01 [95%] | Difference vs 03 [95%] |
|---|---:|---:|---:|
| Full development set, 98 | 64.465 | +0.581 [+0.275, +0.825] | +0.441 [+0.306, +0.595] |
| Excluding eight-word German training overlaps, 89 | 64.227 | +0.727 [+0.318, +1.140] | +0.502 [+0.331, +0.727] |

The primary comparison uses all 98 passages against 01. Omitting each chapter in turn gave gains of +0.465 to +0.686. The 89-passage sensitivity uses the fixed [A1 overlap rule](../../../evaluation/overlap_analysis.py) and the original selections. Intervals use [10,000 paired chapter resamples](../../../evaluation/statistical_tests.py) with replacement over seven chapters, seed 42. Each draw recomputes corpus chrF from chapter totals. These intervals condition on the trained models and translator. Secondary comparisons have no multiplicity correction.

## What happens if a voter is removed?

The same rule was applied once to each three-model subset. All four checks were specified before replay. No subset replaced the primary selector.

| Omitted voter | chrF | Difference vs 01 [95%] |
|---|---:|---:|
| 01 | 64.096 | +0.213 [−0.264, +0.717] |
| 02 | 63.973 | +0.090 [−0.213, +0.428] |
| 03 | 64.084 | +0.200 [−0.005, +0.338] |
| 04 | 64.399 | +0.516 [+0.139, +0.881] |

All four candidates share a base model and training corpus. The earlier QDUEL audit found a deliberate miss omitted by all four in one sequence. Selecting among those translations cannot restore that action. A useful next check is blind review of the changed passages for errors in direction, contact, actor and omissions. No independent reader has adjudicated the selected outputs.

## Reproduce the result

Source revision `4013d813deaa3a7ba75748160f5eda9ab45cb4e4`. The [data card](../../../data/phase1.md) identifies Joachim Meyer 1570, Michael Chidester’s transcription and the single Rebecca L. R. Garber translation from HEMA Bookshelf 2023, CC BY 4.0 for the credited text columns. No independent second translation was used. The same development set has been examined repeatedly.

The Mac replay took about five seconds on an ARM64 CPU with Python 3.12.13, SacreBLEU 2.5.1 and NumPy 2.5.5. No GPU or new API calls were needed to select or score these archived outputs. Deployment on fresh sources would require four generations. The prior [training and generation costs](../QDUEL-01/comparison.md) are separate.

Run the fixture tests from the repository root. For a full replay, obtain the authorized private development file and original predictions from the study custodian. Set `FITS` to the directory containing `QDUEL-01/tuned.csv` through `QDUEL-04/tuned.csv`. The script checks the prediction files against [the original hashes](../QDUEL-01/artifacts.sha256) and rejects a different reference panel. The [original reproduction instructions](../QDUEL-01/REPRODUCE.md) also document training. A fresh training run may produce different hashes and would need a separate replication.

```sh
d=research/runs/ENSEMBLE-AS-20261228-01
(cd "$d" && python3 -m unittest test_replay)
python3 "$d/replay.py" "$MEYER_DEV_JSONL" "$FITS" > "$PRIVATE_DIR/ensemble-replay.json"
cmp "$PRIVATE_DIR/ensemble-replay.json" "$d/aggregates.json"
```

[Aggregate results](aggregates.json) · [Replay](replay.py) · [Checksums](SHA256SUMS). The public aggregate includes ordered selection digests and both panels for every subset. A separate local calculation reproduced 490 selections, both panels and paired intervals against 01 and 03. Original individual scores matched the archived tables. Independent review remains open.

Board conditions: ENSEMBLE-AS-20261228-01, ENSEMBLE-AS-20261228-01-no01, ENSEMBLE-AS-20261228-01-no02, ENSEMBLE-AS-20261228-01-no03, ENSEMBLE-AS-20261228-01-no04

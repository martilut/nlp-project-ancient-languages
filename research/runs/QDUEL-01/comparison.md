# QDUEL-01 to QDUEL-04

**Meyer development results · Qwen3-4B · exploratory**

QDUEL-03 had the highest chrF at **64.02**. Its paired advantage over the simpler QDUEL-01 was **+0.14** (95% chapter bootstrap interval −0.28 to +0.41). 01 remains a simpler baseline. Compared with 01, the glossary and retrieval recipe used 52% more training input tokens and 92% more dev prompt tokens.

| Recipe | Untuned chrF | Tuned chrF | chrF++ | BLEU | Δ chrF vs 01 [95% interval] | Flagged |
|---|---:|---:|---:|---:|---:|---:|
| 01 · Original LoRA | 44.69 | 63.88 | 62.64 | 37.50 | — | 1 |
| 02 · Weapon + glossary | 43.72 | 63.17 | 61.95 | 37.71 | -0.71 [-3.99, +0.56] | 2 |
| 03 · Glossary + retrieval | 46.57 | 64.02 | 62.85 | 38.04 | +0.14 [-0.28, +0.41] | 1 |
| 04 · Weighted loss + accumulation | 44.69 | 58.98 | 57.76 | 31.52 | -4.90 [-5.64, -3.71] | 1 |

All four runs exceeded the published Meyer-01 F1 aggregate of 57.73 chrF. F1 predictions were unavailable for paired analysis. The four recipes used 484 training pairs, one epoch, seed 42, and all 98 Garber dev passages across seven chapters. Each had its own prompt-matched control. Intervals use 10,000 paired chapter resamples.

The main scores retain every output, including a repetition loop that reached the length limit in 02. An exploratory technical review found that all four omitted a deliberate miss in one sequence. The automatic scores measure agreement with one translation. Technical fidelity still needs expert review. These are exploratory dev results. The test set remained sealed during all four runs.

## Comparison design

The first trial asked whether the new LoRA recipe would exceed Meyer-01 F1 on corpus chrF. The follow-ups tested glossary context, training examples and a weighted objective against 01. The follow-ups ran in parallel. Each was limited to one training pass on one GPU within four hours, without retries or model selection. All results are exploratory and await independent review.

| Run | Gain over own control [95% interval] | Tuned chrF after 8-word exclusion (89) | After 10-word exclusion (97) |
|---|---:|---:|---:|
| [QDUEL-01](../QDUEL-01/report.md) | +19.20 [+16.29, +21.11] | 63.50 | 63.80 |
| [QDUEL-02](../QDUEL-02/report.md) | +19.45 [+15.88, +21.58] | 62.82 | 63.09 |
| [QDUEL-03](../QDUEL-03/report.md) | +17.46 [+14.06, +20.38] | 63.73 | 63.91 |
| [QDUEL-04](../QDUEL-04/report.md) | +14.30 [+11.76, +15.98] | 58.77 | 58.90 |

Compared directly with 02, retrieval in 03 gave +0.85 chrF [−0.37, +4.09]. Omitting Dusack chapter 2 changes that estimate to −0.13. The gain over 01 remains uncertain after both overlap exclusions. In 04 the untuned predictions matched 01 on all 98 IDs. Both weighting and update frequency changed during training. The drop of 4.90 points cannot identify which change mattered. The intervals reflect sampling across seven chapters with one seed, without multiplicity adjustment.

## Failures and terminology

- Passage 1217 in 02 hit the 896-token cap after a four-word sequence recurred 139 times. It remained in the primary score. No other tuned passage reached the limit.
- The repetition flag for 1427 in 01–03 also occurs in the reference. Review 1038 in 04 separately. No tuned output triggered the possible-German or copying heuristics. The aggregate JSON files record all control and tuned flag counts.
- An unblinded reading of seven selected passages covered all three weapons. All four outputs omitted the deliberate miss at the start of passage 1457. In 04 the incoming action changed from cut to thrust in 954 and the angle was lost in 1432. This targeted review cannot estimate an error rate. A blinded fencing review and a second independent reference would help distinguish technical fidelity from wording.

## Data and reproduction

Single English reference from [Wiktenauer revision 168318](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318), Joachim Meyer (1570), transcription by Michael Chidester, translation by Rebecca L. R. Garber (HEMA Bookshelf, 2023). See the [data card](../../../data/phase1.md). Project comparison commit `8aecfa85d6a29494b08fda53e306e2f11a8aae63`. Train and dev files were frozen. Only training data supplied glossary counts, examples and supervision. Rebuilding the follow-up views without English dev targets gave identical inputs.

- Train SHA-256 `9dba1e0e085f51e9d2cd086a930dffa276508e58b11a7b27a1f7b6f2901d9d4d`
- Dev SHA-256 `f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72`
- Eligible dev IDs SHA-256 `509a7a064f8cf8f0dd9688298c59c08e3330cce4f5d55077fcf5f69ad2e3fb55`, using sorted integer IDs in compact JSON.
- [Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B) and tokenizer revision `1cfa9a7208912126459214e8b04321603b3df60c`. NF4 double quantization, BF16 computation, LoRA rank 16, alpha 32, dropout 0.05, all seven attention and MLP projections. AdamW with gradient clipping at 1, 5% warmup to 5e-5 and cosine decay to 5e-6. Greedy non-thinking decoding, one beam, no chunking.
- Python 3.12.11, PyTorch 2.14.0+cu130, Transformers 4.57.6, PEFT 0.18.0, bitsandbytes 0.49.2 and SacreBLEU 2.5.1. Full metric signatures are in each aggregate.json.
- [Rebuild the four runs](REPRODUCE.md) from this checkout. The training scripts match the original job hashes. The setup command reconstructs the private inputs and checks them against the recorded hashes. The CPU audit regenerates [all 24 score rows](scores.csv), including the intervals, from prediction CSVs.
- [Public consistency checks](check_public.py) need only Python. The original run team verified the private outputs. Scores remain reported pending independent review.

## Resources

| Run | Train input tokens | Updates | GPU min | Workflow min | Timed fit and prediction min | Peak PyTorch GiB |
|---|---:|---:|---:|---:|---:|---:|
| QDUEL-01 | 210,441 | 484 | 47.17 | 55.97 | 41.15 | 10.40 |
| QDUEL-02 | 228,000 | 484 | 45.42 | 50.93 | 39.90 | 10.52 |
| QDUEL-03 | 319,238 | 484 | 47.86 | 53.48 | 41.80 | 10.96 |
| QDUEL-04 | 210,441 | 121 | 48.78 | 54.72 | 42.90 | 8.53 |

Each run used one H100 80 GB on existing quota. GPU minutes use the operation interval for 01 and job intervals for 02–04, including setup. Registry minutes cover prediction, training and saving. No new paid capacity was added. A monetary billing rate was unavailable. All four finished in one attempt.

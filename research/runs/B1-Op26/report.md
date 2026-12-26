# B1 · Four sizes of the same direct Qwen3 recipe

8B minus 4B was +2.39 [+1.20, +3.68] chrF. Ordered scores for 0.6B, 1.7B, 4B and 8B were 20.52, 34.91, 44.87, 47.26.

Hold the C1 prompt, native tokenizer, SDPA, single-example greedy decoding, 1,536-token ceiling, nonthinking mode and NF4 with FP16 computation fixed. No demonstrations, retrieval or training. The 4B results are shared with C1. The primary contrast is 8B minus 4B. Other size comparisons are descriptive. A larger vocabulary score need not imply better fencing interpretation. Compare the failure flags, cap counts, throughput, overlap sensitivity and per-chapter ranges below. Single runs cannot establish repeatability across kernels or seeds. Token counts are generation-specific, and include model-specific special tokens.

## Development scores

| Condition | chrF | chrF++ | BLEU | Minus 8 | Flag | Cap | Empty | Cue hits / 140 | Cue F1 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| q6-base | 20.52 | 17.71 | 0.92 | 20.47 | 77 | 11 | 0 | 13 | 15.12 |
| q17-base | 34.91 | 32.86 | 7.18 | 34.68 | 23 | 3 | 0 | 50 | 44.44 |
| q4-base | 44.87 | 43.15 | 14.75 | 44.92 | 2 | 0 | 0 | 94 | 64.83 |
| q8-base | 47.26 | 45.47 | 17.41 | 47.38 | 1 | 0 | 0 | 90 | 63.16 |

All systems retained the same 98 Meyer passages and one English reference by Rebecca L. R. Garber. Minus 8 removes nine passages with strict training overlaps. Flag counts passages with any C4 alert against the original source, including repetitions, empty parts and cap hits. Cap counts passages with a part reaching the token limit. The final two columns use the CPU-03 lexical probe on 140 reference tuples. A match can still have the wrong agent or sequence. Absent archived probes appear as dashes. All conclusions are exploratory.

## Paired differences

| Contrast | Δ chrF [95%] | Chapter omission range | W / T / L | Δ minus 8 | Δ chrF++ | Δ BLEU |
|---|---:|---:|---:|---:|---:|---:|
| q8-vs-q4 | +2.39 [+1.20, +3.68] | [+1.77, +2.63] | 73 / 0 / 25 | +2.46 | +2.32 | +2.66 |
| q17-vs-q6 | +14.39 [+12.05, +17.21] | [+13.54, +15.30] | 85 / 2 / 11 | +14.21 | +15.15 | +6.27 |
| q4-vs-q17 | +9.96 [+7.35, +11.83] | [+9.03, +10.43] | 87 / 0 / 11 | +10.24 | +10.29 | +7.56 |
| q6-vs-q4 | -24.35 [-25.80, -22.07] | [-25.31, -23.60] | 0 / 0 / 98 | -24.45 | -25.44 | -13.83 |
| q17-vs-q4 | -9.96 [-11.83, -7.35] | [-10.43, -9.03] | 11 / 0 / 87 | -10.24 | -10.29 | -7.56 |

Each difference uses the same passages and 10,000 paired chapter resamples, seed 42. The chapter range omits each of seven chapters in turn. W / T / L compares sentence chrF with a tolerance of 1e-9. Intervals describe chapter composition at fixed settings. Seven chapters cannot quantify all sources of uncertainty. Multiple exploratory contrasts are unadjusted.

## Side wording and meaning

The 8B output scored higher in sentence chrF on 73 of 98 passages. However, the direct 4B system matched 84/93 reference side expressions and 8B matched 74/93. Edge matches moved from 4/29 to 10/29. The post hoc side check considered all 11 passages where the sets of matched side expressions differed. Twelve matched tuples were exclusive to 4B, two to 8B. Changes in hit count and sentence chrF went in opposite directions on four of these passages.

Two fresh Codex contexts compared both English answers against the original German, without the reference or system labels and in randomized order. On explicit left/right information and attribution, both favored 4B on 4, 8B on 6, tied 0, left 0 unresolved and differed on 1. The two readers share a model. Ties include shared mistakes. The selected subset overrepresents wording differences by design and cannot estimate an error rate on all 98 passages. Verify against independent human readings. The private sampling script takes the data directory, fresh output directory and 4B and 8B CSVs, in that order. Use the common replay modules.

One 8B worker disappeared during staging after 411.52 seconds. The scheduler reassigned the same operation. Both allocations are included. No model selection or additional workflow was involved.

## Cost and reproducibility

| Condition | Job | Train s | Decode s | Input tokens | Generated | Tok/s | Peak GiB |
|---|---|---:|---:|---:|---:|---:|---:|
| q6-base | D06 | 0.0 | 883.8 | 25954 | 32745 | 37.1 | 0.82 |
| q17-base | D17 | 0.0 | 543.9 | 25954 | 20762 | 38.2 | 1.57 |
| q4-base | D4 | 0.0 | 529.5 | 25954 | 15403 | 29.1 | 2.92 |
| q8-base | D8 | 0.0 | 526.2 | 25954 | 15164 | 28.8 | 6.30 |

Each new job used one H100 80 GB. Scheduler minutes including setup and return by job were D06 20.43, D17 14.54, D4 23.38, D8 27.21. These jobs serve multiple reports. Count each job once across the series.  Registry minutes count training and passage generation only. Shared process memory peaks can cover more than one condition. Throughput uses the model's own tokens and excludes setup. CPU scoring is separate.

[Machine-readable results](metrics.json) include SacreBLEU 2.5.1 signatures, full precision, both overlap exclusions, prediction digests, fit digests where applicable, resource records and paired coefficients. See [the common methods and replay code](../Meyer-Op26/report.md) for settings, checks, data attribution and budget. Main 3b654b20ec321212f77495286b72706e420e2a26, 26 December UTC. Train and development only. No independent panel or expert claim. No held-out evaluation.

Board conditions: B1-Op26-q6-base, B1-Op26-q17-base, B1-Op26-q8-base

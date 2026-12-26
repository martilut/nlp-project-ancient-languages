# C1 · Replaying the two direct baselines

Direct Qwen3-4B scored 44.87 chrF and NLLB-600M 33.73. Qwen minus NLLB was +11.15.

Replayed translation/notebooks/01_translation_baselines.ipynb with the same model and tokenizer revisions, input formatting, FP16, SDPA and greedy decoding on H100 instead of T4. Qwen uses NF4 without double quantization, a single nonthinking user turn, no examples and a 1,536-token limit. NLLB recursively halves the whitespace sequence until each chunk fits 460 tokens. Force English at decoding, allow 510 tokens per chunk and join outputs in source order. No translation prompt goes into NLLB.

The earlier aggregates in docs/baselines.json are rounded. The hardware, kernels, dependent packages and alert definitions can affect the comparison. Current C4 flags include repetition. Do not equate older alert counts with the current screen or attribute score changes to hardware alone. This is a recipe replication, with no row-level equivalence claim. The sign of the table contrast below follows its label.

| Model | T4 chrF | H100 chrF | Difference | Original / new flags | Original / new chunked |
|---|---:|---:|---:|---:|---:|
| NLLB-600M | 33.551 | 33.725 | +0.174 | 10 / 33 | 6 / 6 |
| Qwen3-4B | 44.814 | 44.871 | +0.057 | 0 / 2 | 0 / 0 |

## Development scores

| Condition | chrF | chrF++ | BLEU | Minus 8 | Flag | Cap | Empty | Cue hits / 140 | Cue F1 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| nllb-base | 33.73 | 31.69 | 5.62 | 33.54 | 33 | 9 | 0 | 50 | 40.49 |
| q4-base | 44.87 | 43.15 | 14.75 | 44.92 | 2 | 0 | 0 | 94 | 64.83 |

All systems retained the same 98 Meyer passages and one English reference by Rebecca L. R. Garber. Minus 8 removes nine passages with strict training overlaps. Flag counts passages with any C4 alert against the original source, including repetitions, empty parts and cap hits. Cap counts passages with a part reaching the token limit. The final two columns use the CPU-03 lexical probe on 140 reference tuples. A match can still have the wrong agent or sequence. Absent archived probes appear as dashes. All conclusions are exploratory.

## Paired differences

| Contrast | Δ chrF [95%] | Chapter omission range | W / T / L | Δ minus 8 | Δ chrF++ | Δ BLEU |
|---|---:|---:|---:|---:|---:|---:|
| nllb-vs-q4 | -11.15 [-13.54, -8.67] | [-11.90, -9.86] | 8 / 0 / 90 | -11.38 | -11.46 | -9.12 |

Each difference uses the same passages and 10,000 paired chapter resamples, seed 42. The chapter range omits each of seven chapters in turn. W / T / L compares sentence chrF with a tolerance of 1e-9. Intervals describe chapter composition at fixed settings. Seven chapters cannot quantify all sources of uncertainty. Multiple exploratory contrasts are unadjusted.

## Cost and reproducibility

| Condition | Job | Train s | Decode s | Input tokens | Generated | Tok/s | Peak GiB |
|---|---|---:|---:|---:|---:|---:|---:|
| nllb-base | D7 | 0.0 | 121.3 | 20584 | 19898 | 164.0 | 1.23 |
| q4-base | D4 | 0.0 | 529.5 | 25954 | 15403 | 29.1 | 2.92 |

Each new job used one H100 80 GB. Scheduler minutes including setup and return by job were D4 23.38, D7 7.44, M7 2.53, Q4 0.00, R7 8.95. These jobs serve multiple reports. Count each job once across the series. M7 offline installer lacked cloudpickle, stopped before model load. R7 timing import missing before first prediction, stop requested during failure return. Q4 canceled during input staging to fix timing import, GPU skipped. Registry minutes count training and passage generation only. Shared process memory peaks can cover more than one condition. Throughput uses the model's own tokens and excludes setup. CPU scoring is separate.

[Machine-readable results](metrics.json) include SacreBLEU 2.5.1 signatures, full precision, both overlap exclusions, prediction digests, fit digests where applicable, resource records and paired coefficients. See [the common methods and replay code](../Meyer-Op26/report.md) for settings, checks, data attribution and budget. Main 3b654b20ec321212f77495286b72706e420e2a26, 26 December UTC. Train and development only. No independent panel or expert claim. No held-out evaluation.

Board conditions: C1-Op26-nllb-base, C1-Op26-q4-base, C1-Op26-abort-M7, C1-Op26-abort-R7, C1-Op26-abort-Q4

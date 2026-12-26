# H1 · Normalization before direct translation

Qwen3-4B normalized minus raw was -0.50 [-1.49, +0.20] chrF, NLLB +0.04 [-1.06, +0.61].

Apply the frozen seed-42 N1-Op26 RIDGES dictionary plus CNN once to German development sources only. All 98 changed. Among 61 with a tracked surface form, 49 lost at least one tracked form after normalization. The nine-word screen is lexical. Loss of a form may reflect spelling, case, or an erroneous substitution. The replica achieved 85.4003% on RIDGES dev. Its prediction digest differs from the original public N1 run. All paired translations use identical model and decoding settings within each contrast.

Qwen3-4B direct is primary. C1 supplies both raw conditions. The nonthinking prompt contains no examples. NLLB uses direct source input, no instruction, recursive chunking and forced English. Changes to source length can change the number and location of chunks. Higher German spelling accuracy by itself cannot establish translation benefit. Dependency review remains open.

## Development scores

| Condition | chrF | chrF++ | BLEU | Minus 8 | Flag | Cap | Empty | Cue hits / 140 | Cue F1 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| q4-base | 44.87 | 43.15 | 14.75 | 44.92 | 2 | 0 | 0 | 94 | 64.83 |
| q4-base_norm | 44.37 | 42.65 | 15.15 | 44.35 | 1 | 0 | 0 | 89 | 62.46 |
| nllb-base | 33.73 | 31.69 | 5.62 | 33.54 | 33 | 9 | 0 | 50 | 40.49 |
| nllb-base_norm | 33.76 | 31.94 | 6.67 | 33.48 | 27 | 11 | 0 | 57 | 45.42 |

All systems retained the same 98 Meyer passages and one English reference by Rebecca L. R. Garber. Minus 8 removes nine passages with strict training overlaps. Flag counts passages with any C4 alert against the original source, including repetitions, empty parts and cap hits. Cap counts passages with a part reaching the token limit. The final two columns use the CPU-03 lexical probe on 140 reference tuples. A match can still have the wrong agent or sequence. Absent archived probes appear as dashes. All conclusions are exploratory.

| System | Sword | Dusack | Rapier | Q1 | Q2 | Q3 | Q4 | Form lost | Other |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Qwen | -1.76 | +0.17 | -0.07 | +0.14 | -0.94 | -0.74 | -0.32 | -0.72 | -0.21 |
| NLLB | +0.80 | -1.14 | +0.21 | +1.62 | +0.79 | +0.14 | -0.64 | +0.05 | +0.01 |

Post hoc normalized minus raw corpus chrF by weapon (35, 25 and 38 passages), increasing whitespace word count quartiles (25, 25, 24 and 24, breaking ties by ID) and disappearance of at least one monitored form (49 versus 49). These small subgroups cannot isolate a mechanism. A 24-passage panel balanced across weapons was selected from sources for private blinded review. AI checks are exploratory. Human fencing judgments and multiple independent references remain outstanding.

## Paired differences

| Contrast | Δ chrF [95%] | Chapter omission range | W / T / L | Δ minus 8 | Δ chrF++ | Δ BLEU |
|---|---:|---:|---:|---:|---:|---:|
| norm-direct-Qwen | -0.50 [-1.49, +0.20] | [-0.73, -0.09] | 43 / 0 / 55 | -0.57 | -0.50 | +0.41 |
| norm-direct-NLLB | +0.04 [-1.06, +0.61] | [-0.25, +0.32] | 53 / 0 / 45 | -0.06 | +0.25 | +1.05 |
| norm-direct-NLLB-vs-direct-Qwen | +0.54 [-0.95, +1.84] | [-0.01, +0.88] | – | +0.51 | +0.75 | +0.64 |

Each difference uses the same passages and 10,000 paired chapter resamples, seed 42. The chapter range omits each of seven chapters in turn. W / T / L compares sentence chrF with a tolerance of 1e-9. Intervals describe chapter composition at fixed settings. Seven chapters cannot quantify all sources of uncertainty. Multiple exploratory contrasts are unadjusted.

The [six-passage AI reading pilot](readings.md) records judgments by category and all disagreements. Independent human error counts remain unavailable.

## Cost and reproducibility

| Condition | Job | Train s | Decode s | Input tokens | Generated | Tok/s | Peak GiB |
|---|---|---:|---:|---:|---:|---:|---:|
| q4-base | D4 | 0.0 | 529.5 | 25954 | 15403 | 29.1 | 2.92 |
| q4-base_norm | D4 | 0.0 | 467.8 | 24899 | 15125 | 32.3 | 2.91 |
| nllb-base | D7 | 0.0 | 121.3 | 20584 | 19898 | 164.0 | 1.23 |
| nllb-base_norm | D7 | 0.0 | 95.4 | 19702 | 18731 | 196.4 | 1.23 |

Each new job used one H100 80 GB. Scheduler minutes including setup and return by job were D4 23.38, D7 7.44. These jobs serve multiple reports. Count each job once across the series.  Registry minutes count training and passage generation only. Shared process memory peaks can cover more than one condition. Throughput uses the model's own tokens and excludes setup. CPU scoring is separate.

[Machine-readable results](metrics.json) include SacreBLEU 2.5.1 signatures, full precision, both overlap exclusions, prediction digests, fit digests where applicable, resource records and paired coefficients. See [the common methods and replay code](../Meyer-Op26/report.md) for settings, checks, data attribution and budget. Main 3b654b20ec321212f77495286b72706e420e2a26, 26 December UTC. Train and development only. No independent panel or expert claim. No held-out evaluation.

Board conditions: H1-Op26-q4-base_norm, H1-Op26-nllb-base_norm

# H6 · Does bilingual MT benefit more from normalization?

Change for adapted OPUS minus change for adapted Qwen3-4B was +3.36 [+2.09, +4.27] chrF. Expert labels are pending.

Apply the frozen seed-42 N1-Op26 RIDGES dictionary plus CNN once to German development sources only. All 98 changed. Among 61 with a tracked surface form, 49 lost at least one tracked form after normalization. The nine-word screen is lexical. Loss of a form may reflect spelling, case, or an erroneous substitution. The replica achieved 85.4003% on RIDGES dev. Its prediction digest differs from the original public N1 run. All paired translations use identical model and decoding settings within each contrast.

The comparison uses three adapted systems, each trained on original German. Primary contrast is the difference of two normalized-minus-raw effects using the same paired draws. The multilingual adapter is secondary. The reloaded QDUEL-01 raw and normalized runs use the same process, prompt and cap. F2 and S4 supply the two other raw arms. The earlier proposed mixed comparison to the direct Qwen base is shown separately. Changes in effective source length and model-specific preprocessing matter. With one bilingual, one multilingual and one LLM recipe we cannot generalize to architecture classes. Defer conclusions pending blinded fencing expertise.

## Development scores

| Condition | chrF | chrF++ | BLEU | Minus 8 | Flag | Cap | Empty | Cue hits / 140 | Cue F1 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| opus-100 | 46.41 | 45.08 | 19.61 | 45.30 | 10 | 5 | 0 | 96 | 73.56 |
| opus-norm | 48.69 | 47.41 | 20.99 | 47.83 | 7 | 1 | 0 | 101 | 77.39 |
| nllb-100 | 45.94 | 44.35 | 17.00 | 44.95 | 23 | 7 | 0 | 98 | 71.01 |
| nllb-norm | 46.51 | 44.94 | 16.87 | 45.66 | 19 | 5 | 0 | 99 | 70.71 |
| q4fit-tuned | 63.88 | 62.64 | 37.50 | 63.50 | 1 | 0 | 0 | 125 | 90.58 |
| q4fit-tuned_norm | 62.81 | 61.59 | 36.32 | 62.47 | 1 | 0 | 0 | 127 | 91.04 |
| orig-100 | 63.88 | 62.64 | 37.50 | 63.50 | 1 | 0 | 0 | – | – |
| q4-base | 44.87 | 43.15 | 14.75 | 44.92 | 2 | 0 | 0 | 94 | 64.83 |
| q4-base_norm | 44.37 | 42.65 | 15.15 | 44.35 | 1 | 0 | 0 | 89 | 62.46 |

All systems retained the same 98 Meyer passages and one English reference by Rebecca L. R. Garber. Minus 8 removes nine passages with strict training overlaps. Flag counts passages with any C4 alert against the original source, including repetitions, empty parts and cap hits. Cap counts passages with a part reaching the token limit. The final two columns use the CPU-03 lexical probe on 140 reference tuples. A match can still have the wrong agent or sequence. Absent archived probes appear as dashes. All conclusions are exploratory.

| System | Sword | Dusack | Rapier | Q1 | Q2 | Q3 | Q4 | Form lost | Other |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| OPUS | +0.10 | +3.30 | +3.12 | -1.44 | -0.19 | +1.61 | +4.33 | +2.52 | +1.99 |
| NLLB | -1.00 | -0.14 | +2.01 | +0.74 | -1.74 | -0.78 | +1.93 | +0.98 | +0.09 |
| Qwen | -1.38 | -1.49 | -0.63 | -2.43 | -1.92 | -0.58 | -0.71 | -1.14 | -0.98 |

Post hoc normalized minus raw corpus chrF by weapon (35, 25 and 38 passages), increasing whitespace word count quartiles (25, 25, 24 and 24, breaking ties by ID) and disappearance of at least one monitored form (49 versus 49). These small subgroups cannot isolate a mechanism. A 24-passage panel balanced across weapons was selected from sources for private blinded review. AI checks are exploratory. Human fencing judgments and multiple independent references remain outstanding.

## Paired differences

| Contrast | Δ chrF [95%] | Chapter omission range | W / T / L | Δ minus 8 | Δ chrF++ | Δ BLEU |
|---|---:|---:|---:|---:|---:|---:|
| norm-OPUS-vs-Qwen | +3.36 [+2.09, +4.27] | [+2.99, +3.89] | – | +3.55 | +3.37 | +2.56 |
| norm-OPUS | +2.29 [+0.53, +3.57] | [+1.90, +3.05] | 51 / 0 / 47 | +2.52 | +2.33 | +1.38 |
| norm-NLLB | +0.58 [-1.34, +2.63] | [+0.07, +1.30] | 57 / 0 / 41 | +0.70 | +0.59 | -0.13 |
| norm-Qwen | -1.07 [-1.71, -0.27] | [-1.37, -0.84] | 30 / 0 / 68 | -1.03 | -1.04 | -1.18 |
| norm-OPUS-vs-NLLB | +1.71 [-0.14, +3.70] | [+0.69, +2.17] | – | +1.82 | +1.74 | +1.51 |
| norm-NLLB-vs-Qwen | +1.65 [-0.01, +3.57] | [+1.07, +2.30] | – | +1.73 | +1.63 | +1.05 |
| norm-OPUS-vs-direct-Qwen | +2.79 [+2.00, +3.45] | [+2.59, +3.14] | – | +3.09 | +2.82 | +0.97 |
| reload | +0.00 [+0.00, +0.00] | [+0.00, +0.00] | 0 / 98 / 0 | +0.00 | +0.00 | +0.00 |

Each difference uses the same passages and 10,000 paired chapter resamples, seed 42. The chapter range omits each of seven chapters in turn. W / T / L compares sentence chrF with a tolerance of 1e-9. Intervals describe chapter composition at fixed settings. Seven chapters cannot quantify all sources of uncertainty. Multiple exploratory contrasts are unadjusted.

The [six-passage AI reading pilot](readings.md) records judgments by category and all disagreements. Independent human error counts remain unavailable.

## Cost and reproducibility

| Condition | Job | Train s | Decode s | Input tokens | Generated | Tok/s | Peak GiB |
|---|---|---:|---:|---:|---:|---:|---:|
| opus-100 | R5 | 10.6 | 45.9 | 20813 | 16728 | 364.8 | 2.49 |
| opus-norm | R5 | 0.0 | 38.6 | 19076 | 14061 | 364.6 | 2.49 |
| nllb-100 | R1 | 37.7 | 198.3 | 20572 | 19297 | 97.3 | 10.62 |
| nllb-norm | R1 | 0.0 | 198.3 | 19694 | 19285 | 97.3 | 10.62 |
| q4fit-tuned | QN | 0.0 | 918.2 | 24746 | 14198 | 15.5 | 3.93 |
| q4fit-tuned_norm | QN | 0.0 | 921.4 | 23698 | 14183 | 15.4 | 3.93 |
| q4-base | D4 | 0.0 | 529.5 | 25954 | 15403 | 29.1 | 2.92 |
| q4-base_norm | D4 | 0.0 | 467.8 | 24899 | 15125 | 32.3 | 2.91 |

Each new job used one H100 80 GB. Scheduler minutes including setup and return by job were D4 23.38, QN 52.73, R1 15.90, R5 11.73. These jobs serve multiple reports. Count each job once across the series.  Registry minutes count training and passage generation only. Shared process memory peaks can cover more than one condition. Throughput uses the model's own tokens and excludes setup. CPU scoring is separate.

[Machine-readable results](metrics.json) include SacreBLEU 2.5.1 signatures, full precision, both overlap exclusions, prediction digests, fit digests where applicable, resource records and paired coefficients. See [the common methods and replay code](../Meyer-Op26/report.md) for settings, checks, data attribution and budget. Main 3b654b20ec321212f77495286b72706e420e2a26, 26 December UTC. Train and development only. No independent panel or expert claim. No held-out evaluation.

Board conditions: H6-Op26-q4fit-tuned, H6-Op26-q4fit-tuned_norm, H6-Op26-opus-norm, H6-Op26-nllb-norm

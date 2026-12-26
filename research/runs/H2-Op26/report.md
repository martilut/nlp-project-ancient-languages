# H2 · Fragmentation and reference mismatch on the new direct runs

Adjusted rank correlations were +0.066 for Qwen3-4B and -0.013 for NLLB. Both chapter intervals include zero.

Use only the original German side of C1. Count maximal Unicode letter runs with attached combining marks. For each model, encode each isolated word with an initial space, without special tokens. The predictor is percentage of words split across pieces. Correlate with 100 minus sentence chrF. A positive coefficient is the hypothesized direction.

Apply evaluation/cpu_study.py on the frozen training vocabulary. Rank predictors and outcomes within each replicate. Adjust both by least-squares projection onto ranked word count, ranked fraction of unseen words and weapon indicators. Correlate residuals. Jointly draw seven whole chapters with replacement 10,000 times at seed 42. The correlation routine uses explicit index resampling. Constant predictors or residuals produce invalid draws, counted separately. Omission checks remove one chapter. The adjusted coefficients from CPU-01 were +0.061 and -0.037 on earlier outputs. A single-reference error proxy can reflect preferred wording and cannot establish a causal effect of tokenization. No independent expert error labels are available.

| Model | Raw rho [95%] | Adjusted rho [95%] | Adjusted omission range | Valid draws raw / adjusted |
|---|---:|---:|---:|---:|
| nllb-base | -0.037 [-0.310, +0.109] | -0.013 [-0.242, +0.130] | [-0.065, +0.089] | 10000 / 10000 |
| q4-base | +0.166 [-0.065, +0.363] | +0.066 [-0.177, +0.330] | [-0.082, +0.160] | 10000 / 10000 |

## Development scores

| Condition | chrF | chrF++ | BLEU | Minus 8 | Flag | Cap | Empty | Cue hits / 140 | Cue F1 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| nllb-base | 33.73 | 31.69 | 5.62 | 33.54 | 33 | 9 | 0 | 50 | 40.49 |
| q4-base | 44.87 | 43.15 | 14.75 | 44.92 | 2 | 0 | 0 | 94 | 64.83 |

All systems retained the same 98 Meyer passages and one English reference by Rebecca L. R. Garber. Minus 8 removes nine passages with strict training overlaps. Flag counts passages with any C4 alert against the original source, including repetitions, empty parts and cap hits. Cap counts passages with a part reaching the token limit. The final two columns use the CPU-03 lexical probe on 140 reference tuples. A match can still have the wrong agent or sequence. Absent archived probes appear as dashes. All conclusions are exploratory.



## Cost and reproducibility

| Condition | Job | Train s | Decode s | Input tokens | Generated | Tok/s | Peak GiB |
|---|---|---:|---:|---:|---:|---:|---:|
| nllb-base | D7 | 0.0 | 121.3 | 20584 | 19898 | 164.0 | 1.23 |
| q4-base | D4 | 0.0 | 529.5 | 25954 | 15403 | 29.1 | 2.92 |

Each new job used one H100 80 GB. Scheduler minutes including setup and return by job were D4 23.38, D7 7.44. These jobs serve multiple reports. Count each job once across the series.  Registry minutes count training and passage generation only. Shared process memory peaks can cover more than one condition. Throughput uses the model's own tokens and excludes setup. CPU scoring is separate.

[Machine-readable results](metrics.json) include SacreBLEU 2.5.1 signatures, full precision, both overlap exclusions, prediction digests, fit digests where applicable, resource records and paired coefficients. See [the common methods and replay code](../Meyer-Op26/report.md) for settings, checks, data attribution and budget. Main 3b654b20ec321212f77495286b72706e420e2a26, 26 December UTC. Train and development only. No independent panel or expert claim. No held-out evaluation.

Board conditions: study

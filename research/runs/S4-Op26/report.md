# S4 · Matched data budgets across three translation recipes

Qwen led absolute area at 58.31 chrF. Gain areas were OPUS 14.58, Qwen 13.63 and NLLB 11.56. Qwen minus OPUS gain area was -0.96 [-3.44, +1.02].

The two questions have different answers. Qwen started much higher and stayed ahead at every tested size. At just 48 pairs OPUS gained 6.51 points and Qwen gained 2.24. At 484 the gains were 19.03 and 19.20. The paired interval leaves the difference in area of gains between these two recipes unresolved. NLLB's average gain was smaller than either at this seed. Seven chapters and uncorrected multiple comparisons counsel caution.

The original Qwen3-4B archives are labeled orig. We verified their hashes, rebuilt their scores and reused the matching QDUEL-01 control. The new OPUS endpoint and control share the same implementation as its four partial fits. The original F3 private predictions were unavailable. Its published score was 47.92, compared with 46.41 here. The F2 packet supplies NLLB control and endpoint. Only new observations are registered.

All fits start from their own base. Nested subsets take the SHA-256 ordered prefixes of 42 followed by a colon and decimal passage ID, sizes 48, 121, 242, 363 and 484. Shuffle each prefix with seed 42. See [subset checksums](subsets.json). Integrate by trapezoids over nominal 10, 25, 50, 75 and 100 percent, divide by 90, exclude zero. Uplift subtracts each base within each resample. Paired contrasts subtract the second area from the first. These data budgets equalize examples. Parameter count, update type, precision, pretraining exposure, prompt, source tokens and runtime differ.

![Absolute scores and gains by fraction](curve.svg)

| Model | Absolute area [95%] | Gain area [95%] | 50% share of full gain |
|---|---:|---:|---:|
| Qwen3-4B | +58.31 [+56.24, +59.66] | +13.63 [+11.39, +15.14] | 76.6% |
| NLLB | +43.14 [+41.04, +45.12] | +11.56 [+10.07, +12.79] | 84.7% |
| OPUS | +41.95 [+38.42, +44.79] | +14.58 [+10.62, +17.91] | 75.2% |

## Development scores

| Condition | chrF | chrF++ | BLEU | Minus 8 | Flag | Cap | Empty | Cue hits / 140 | Cue F1 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| orig-control | 44.69 | 42.93 | 14.83 | 44.68 | 4 | 0 | 0 | – | – |
| orig-10 | 46.92 | 45.56 | 18.71 | 46.70 | 2 | 1 | 0 | – | – |
| orig-25 | 53.29 | 52.08 | 25.24 | 53.03 | 1 | 1 | 0 | – | – |
| orig-50 | 59.40 | 58.13 | 31.94 | 59.15 | 0 | 0 | 0 | – | – |
| orig-75 | 61.88 | 60.67 | 35.27 | 61.47 | 1 | 0 | 0 | – | – |
| orig-100 | 63.88 | 62.64 | 37.50 | 63.50 | 1 | 0 | 0 | – | – |
| nllb-control | 31.58 | 29.53 | 4.44 | 31.26 | 33 | 12 | 0 | 47 | 38.68 |
| nllb-10 | 35.67 | 34.00 | 8.31 | 35.13 | 19 | 6 | 0 | 57 | 49.78 |
| nllb-25 | 40.30 | 38.71 | 11.97 | 40.56 | 19 | 4 | 0 | 66 | 51.76 |
| nllb-50 | 43.74 | 42.15 | 15.06 | 43.03 | 16 | 3 | 0 | 78 | 61.90 |
| nllb-75 | 45.66 | 44.13 | 16.81 | 44.79 | 20 | 4 | 0 | 93 | 67.88 |
| nllb-100 | 45.94 | 44.35 | 17.00 | 44.95 | 23 | 7 | 0 | 98 | 71.01 |
| opus-control | 27.37 | 25.53 | 3.69 | 26.89 | 16 | 11 | 0 | 31 | 30.24 |
| opus-10 | 33.88 | 32.37 | 8.62 | 33.13 | 12 | 5 | 0 | 46 | 40.35 |
| opus-25 | 38.63 | 37.46 | 12.67 | 37.65 | 6 | 1 | 0 | 65 | 53.72 |
| opus-50 | 41.68 | 40.47 | 15.81 | 40.64 | 9 | 2 | 0 | 86 | 65.90 |
| opus-75 | 45.08 | 43.75 | 18.70 | 43.99 | 8 | 4 | 0 | 95 | 72.52 |
| opus-100 | 46.41 | 45.08 | 19.61 | 45.30 | 10 | 5 | 0 | 96 | 73.56 |

All systems retained the same 98 Meyer passages and one English reference by Rebecca L. R. Garber. Minus 8 removes nine passages with strict training overlaps. Flag counts passages with any C4 alert against the original source, including repetitions, empty parts and cap hits. Cap counts passages with a part reaching the token limit. The final two columns use the CPU-03 lexical probe on 140 reference tuples. A match can still have the wrong agent or sequence. Absent archived probes appear as dashes. All conclusions are exploratory.

## Paired differences

| Contrast | Δ chrF [95%] | Chapter omission range | W / T / L | Δ minus 8 | Δ chrF++ | Δ BLEU |
|---|---:|---:|---:|---:|---:|---:|
| orig-vs-opus-area | +16.36 [+12.70, +20.21] | [+14.93, +17.74] | – | +17.08 | +16.40 | +15.20 |
| orig-vs-opus-uplift | -0.96 [-3.44, +1.02] | [-1.42, +0.07] | – | -0.71 | -1.01 | +4.06 |
| orig-vs-nllb-area | +15.17 [+11.87, +17.96] | [+13.77, +16.48] | – | +15.42 | +15.51 | +16.48 |
| orig-vs-nllb-uplift | +2.07 [+0.25, +3.05] | [+1.52, +2.41] | – | +2.01 | +2.11 | +6.10 |
| nllb-vs-opus-area | +1.19 [+0.15, +2.68] | [+0.82, +1.64] | – | +1.65 | +0.89 | -1.28 |
| nllb-vs-opus-uplift | -3.02 [-5.28, -0.14] | [-3.68, -1.99] | – | -2.72 | -3.12 | -2.03 |
| orig-gain10 | +2.24 [+0.47, +3.16] | [+1.67, +2.59] | 68 / 0 / 30 | +2.02 | +2.63 | +3.89 |
| orig-gain25 | +8.60 [+6.61, +10.60] | [+7.89, +9.19] | 90 / 0 / 8 | +8.35 | +9.15 | +10.42 |
| orig-gain50 | +14.71 [+11.97, +16.31] | [+14.02, +15.59] | 95 / 0 / 3 | +14.47 | +15.20 | +17.12 |
| orig-gain75 | +17.19 [+14.17, +19.10] | [+16.35, +18.06] | 97 / 0 / 1 | +16.80 | +17.74 | +20.45 |
| orig-gain100 | +19.20 [+16.29, +21.11] | [+18.42, +20.03] | 96 / 0 / 2 | +18.82 | +19.70 | +22.67 |
| nllb-gain10 | +4.08 [+3.12, +5.45] | [+3.90, +4.60] | 78 / 0 / 20 | +3.87 | +4.47 | +3.87 |
| nllb-gain25 | +8.71 [+6.61, +10.51] | [+7.88, +9.67] | 94 / 0 / 4 | +9.29 | +9.18 | +7.53 |
| nllb-gain50 | +12.16 [+9.86, +13.75] | [+11.66, +12.91] | 98 / 0 / 0 | +11.77 | +12.61 | +10.62 |
| nllb-gain75 | +14.08 [+12.32, +16.21] | [+13.40, +14.72] | 97 / 0 / 1 | +13.53 | +14.60 | +12.37 |
| nllb-gain100 | +14.35 [+11.76, +16.25] | [+13.44, +14.94] | 97 / 0 / 1 | +13.69 | +14.82 | +12.56 |
| opus-gain10 | +6.51 [+4.43, +7.75] | [+6.05, +7.09] | 88 / 0 / 10 | +6.24 | +6.84 | +4.94 |
| opus-gain25 | +11.26 [+7.52, +15.12] | [+9.56, +12.20] | 96 / 0 / 2 | +10.76 | +11.92 | +8.99 |
| opus-gain50 | +14.31 [+9.22, +18.12] | [+12.73, +16.01] | 96 / 0 / 2 | +13.75 | +14.94 | +12.13 |
| opus-gain75 | +17.71 [+13.28, +21.42] | [+16.03, +18.75] | 96 / 0 / 2 | +17.10 | +18.22 | +15.01 |
| opus-gain100 | +19.03 [+15.36, +21.68] | [+17.83, +19.94] | 97 / 0 / 1 | +18.42 | +19.55 | +15.92 |
| orig-vs-opus-100 | +17.48 [+13.08, +21.66] | [+15.66, +19.25] | 95 / 0 / 3 | +18.20 | +17.56 | +17.89 |
| orig-vs-nllb-100 | +17.95 [+13.57, +22.05] | [+16.15, +19.49] | 92 / 0 / 6 | +18.55 | +18.28 | +20.50 |
| nllb-vs-opus-100 | -0.47 [-1.90, +0.99] | [-0.95, +0.01] | 42 / 0 / 56 | -0.35 | -0.73 | -2.61 |

Each difference uses the same passages and 10,000 paired chapter resamples, seed 42. The chapter range omits each of seven chapters in turn. W / T / L compares sentence chrF with a tolerance of 1e-9. Intervals describe chapter composition at fixed settings. Seven chapters cannot quantify all sources of uncertainty. Multiple exploratory contrasts are unadjusted.

Archived Qwen costs were 186.29 GPU minutes for the four partial fits plus 47.17 for QDUEL-01, counted separately from this run. See [archived curve](../S4-AngrySigma-20261225-01/report.md).

## Censoring sensitivity

An independent character-count implementation reproduced all 18 scores and 42 contrasts to 1e-8. Enumerating all 823,543 ordered seven-chapter draws gives a Qwen minus OPUS uplift interval of [−3.467, +1.043] and NLLB minus OPUS of [−5.339, −0.071]. The latter upper bound is near zero. Integrating over actual example counts changes absolute areas by less than 0.008.

The NLLB minus OPUS absolute area difference was +1.186 on all 98 passages. It was −0.112 on the 84 with no control hitting the cap and −1.240 on the 77 with no cap in any arm. The corresponding gain-area differences were −3.025, −0.227 and −1.453. Qwen still led in absolute score area on both subsets. These post hoc subsets select on model outputs. They illustrate fragility and cannot correct for failed generations. All 98 remain primary. See [the cap check](sensitivity.py). Use the shared scoring environment. Pass the data directory, QDUEL-01 directory, S4 fits parent and four job directories (R1, M2, M3, R5) as seven positional arguments.

## Cost and reproducibility

| Condition | Job | Train s | Decode s | Input tokens | Generated | Tok/s | Peak GiB |
|---|---|---:|---:|---:|---:|---:|---:|
| nllb-control | R1 | 0.0 | 240.7 | 20572 | 23627 | 98.2 | 10.62 |
| nllb-10 | M2 | 4.3 | 198.2 | 20572 | 19138 | 96.6 | 5.17 |
| nllb-25 | M2 | 9.7 | 185.3 | 20572 | 17910 | 96.6 | 6.05 |
| nllb-50 | M3 | 19.6 | 171.5 | 20572 | 16345 | 95.3 | 7.32 |
| nllb-75 | M3 | 29.1 | 188.0 | 20572 | 17680 | 94.0 | 7.32 |
| nllb-100 | R1 | 37.7 | 198.3 | 20572 | 19297 | 97.3 | 10.62 |
| opus-control | R5 | 0.0 | 59.5 | 20813 | 21805 | 366.6 | 2.49 |
| opus-10 | R5 | 1.0 | 44.6 | 20813 | 16169 | 362.9 | 1.46 |
| opus-25 | R5 | 2.6 | 38.5 | 20813 | 13907 | 361.5 | 1.57 |
| opus-50 | R5 | 5.1 | 39.3 | 20813 | 14316 | 363.9 | 1.85 |
| opus-75 | R5 | 7.7 | 43.2 | 20813 | 15592 | 360.6 | 1.85 |
| opus-100 | R5 | 10.6 | 45.9 | 20813 | 16728 | 364.8 | 2.49 |

Each new job used one H100 80 GB. Scheduler minutes including setup and return by job were M2 10.06, M3 10.26, M5 2.52, R1 15.90, R5 11.73. These jobs serve multiple reports. Count each job once across the series. M5 offline installer lacked cloudpickle, stopped before model load. Registry minutes count training and passage generation only. Shared process memory peaks can cover more than one condition. Throughput uses the model's own tokens and excludes setup. CPU scoring is separate.

[Machine-readable results](metrics.json) include SacreBLEU 2.5.1 signatures, full precision, both overlap exclusions, prediction digests, fit digests where applicable, resource records and paired coefficients. See [the common methods and replay code](../Meyer-Op26/report.md) for settings, checks, data attribution and budget. Main 3b654b20ec321212f77495286b72706e420e2a26, 26 December UTC. Train and development only. No independent panel or expert claim. No held-out evaluation.

Board conditions: S4-Op26-opus-control, S4-Op26-opus-100, S4-Op26-opus-10, S4-Op26-opus-25, S4-Op26-opus-50, S4-Op26-opus-75, S4-Op26-nllb-10, S4-Op26-nllb-25, S4-Op26-nllb-50, S4-Op26-nllb-75, S4-Op26-abort-M5

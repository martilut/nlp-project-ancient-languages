# F2 · Multilingual MT with low-rank adaptation

NLLB-600M rose from 31.58 to 45.94 chrF, a paired change of +14.35 [+11.76, +16.25]. Seven tuned passages reached the generation cap.

The primary comparison uses a fresh control and a single pass through 484 training pairs. The 8,650,752 trainable parameters are low-rank adapters on the four attention and two feed-forward projections. Rank 16, scale parameter 32, dropout 0.05, AdamW at 0.0001, gradient norm limit 1, seed 42. FP32, one example per update. German and English use deu_Latn and eng_Latn. Both arms extend sinusoidal positions and generate greedily up to 896 tokens. C1 uses a different precision, cap and chunking protocol and cannot replace this control.

Of 98 passages, 97 improved in sentence chrF. Repetition alerts fell from 33 to 23. Long or repeated generations and one editor's rendering of technical language still require review. The gain is for this recipe on this volume.

## Development scores

| Condition | chrF | chrF++ | BLEU | Minus 8 | Flag | Cap | Empty | Cue hits / 140 | Cue F1 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| nllb-control | 31.58 | 29.53 | 4.44 | 31.26 | 33 | 12 | 0 | 47 | 38.68 |
| nllb-100 | 45.94 | 44.35 | 17.00 | 44.95 | 23 | 7 | 0 | 98 | 71.01 |

All systems retained the same 98 Meyer passages and one English reference by Rebecca L. R. Garber. Minus 8 removes nine passages with strict training overlaps. Flag counts passages with any C4 alert against the original source, including repetitions, empty parts and cap hits. Cap counts passages with a part reaching the token limit. The final two columns use the CPU-03 lexical probe on 140 reference tuples. A match can still have the wrong agent or sequence. Absent archived probes appear as dashes. All conclusions are exploratory.

## Paired differences

| Contrast | Δ chrF [95%] | Chapter omission range | W / T / L | Δ minus 8 | Δ chrF++ | Δ BLEU |
|---|---:|---:|---:|---:|---:|---:|
| nllb-gain100 | +14.35 [+11.76, +16.25] | [+13.44, +14.94] | 97 / 0 / 1 | +13.69 | +14.82 | +12.56 |

Each difference uses the same passages and 10,000 paired chapter resamples, seed 42. The chapter range omits each of seven chapters in turn. W / T / L compares sentence chrF with a tolerance of 1e-9. Intervals describe chapter composition at fixed settings. Seven chapters cannot quantify all sources of uncertainty. Multiple exploratory contrasts are unadjusted.

## Cost and reproducibility

| Condition | Job | Train s | Decode s | Input tokens | Generated | Tok/s | Peak GiB |
|---|---|---:|---:|---:|---:|---:|---:|
| nllb-control | R1 | 0.0 | 240.7 | 20572 | 23627 | 98.2 | 10.62 |
| nllb-100 | R1 | 37.7 | 198.3 | 20572 | 19297 | 97.3 | 10.62 |

Each new job used one H100 80 GB. Scheduler minutes including setup and return by job were M1 3.27, R1 15.90. These jobs serve multiple reports. Count each job once across the series. M1 offline installer lacked cloudpickle, stopped before model load. Registry minutes count training and passage generation only. Shared process memory peaks can cover more than one condition. Throughput uses the model's own tokens and excludes setup. CPU scoring is separate.

[Machine-readable results](metrics.json) include SacreBLEU 2.5.1 signatures, full precision, both overlap exclusions, prediction digests, fit digests where applicable, resource records and paired coefficients. See [the common methods and replay code](../Meyer-Op26/report.md) for settings, checks, data attribution and budget. Main 3b654b20ec321212f77495286b72706e420e2a26, 26 December UTC. Train and development only. No independent panel or expert claim. No held-out evaluation.

Board conditions: F2-Op26-nllb-control, F2-Op26-nllb-100, F2-Op26-abort-M1

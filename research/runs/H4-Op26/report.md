# H4 · Synthetic correspondence versus matched Meyer replay

Synthetic letters scored 48.48 chrF, matched replay 48.97 and Meyer alone 46.41. Letters minus replay was -0.49 [-1.39, +0.52].

There is no clear advantage of synthetic correspondence over spending the same number of updates on in-domain replay. Both extra phases improved on Meyer alone. Replay also matched eleven more technical reference tuples than the letters arm. These lexical cues cannot distinguish synonymy from an action error.

We matched 121 distinct synthetic Bullinger training pairs to 121 distinct Meyer training pairs by minimum total absolute source and target length differences in OPUS tokens. Letters supplied 41,278 source and 28,281 target tokens. Replay supplied 40,670 and 29,269. Same number of steps, different token exposure. The optimizer and random state were reset before the same 484-pair Meyer pass, with 108,891 source and 82,077 target tokens in every arm. One pass per stage, full OPUS, seed 42. Synthetic English entered training only. Selection favors length-compatible letters and cannot separate domain, translation style, text quality and exposure.

[Source audit](H4-audit.md) checks selection, provenance and phrase overlap. The replay arm is a genuine control for extra updates. It also exposes in-domain examples twice.

## Development scores

| Condition | chrF | chrF++ | BLEU | Minus 8 | Flag | Cap | Empty | Cue hits / 140 | Cue F1 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| opus-100 | 46.41 | 45.08 | 19.61 | 45.30 | 10 | 5 | 0 | 96 | 73.56 |
| opus-letters | 48.48 | 47.23 | 21.16 | 47.53 | 7 | 1 | 0 | 97 | 74.05 |
| opus-replay | 48.97 | 47.65 | 22.64 | 47.96 | 7 | 3 | 0 | 108 | 82.76 |

All systems retained the same 98 Meyer passages and one English reference by Rebecca L. R. Garber. Minus 8 removes nine passages with strict training overlaps. Flag counts passages with any C4 alert against the original source, including repetitions, empty parts and cap hits. Cap counts passages with a part reaching the token limit. The final two columns use the CPU-03 lexical probe on 140 reference tuples. A match can still have the wrong agent or sequence. Absent archived probes appear as dashes. All conclusions are exploratory.

## Paired differences

| Contrast | Δ chrF [95%] | Chapter omission range | W / T / L | Δ minus 8 | Δ chrF++ | Δ BLEU |
|---|---:|---:|---:|---:|---:|---:|
| letters-replay | -0.49 [-1.39, +0.52] | [-0.87, -0.16] | 34 / 3 / 61 | -0.43 | -0.42 | -1.48 |
| letters-100 | +2.08 [+0.88, +2.80] | [+1.77, +2.52] | 61 / 4 / 33 | +2.23 | +2.15 | +1.55 |
| replay-100 | +2.56 [+1.13, +3.76] | [+2.01, +2.87] | 67 / 3 / 28 | +2.66 | +2.57 | +3.03 |

Each difference uses the same passages and 10,000 paired chapter resamples, seed 42. The chapter range omits each of seven chapters in turn. W / T / L compares sentence chrF with a tolerance of 1e-9. Intervals describe chapter composition at fixed settings. Seven chapters cannot quantify all sources of uncertainty. Multiple exploratory contrasts are unadjusted.

## Cost and reproducibility

| Condition | Job | Train s | Decode s | Input tokens | Generated | Tok/s | Peak GiB |
|---|---|---:|---:|---:|---:|---:|---:|
| opus-100 | R5 | 10.6 | 45.9 | 20813 | 16728 | 364.8 | 2.49 |
| opus-letters | M6 | 13.9 | 39.7 | 20813 | 14320 | 360.3 | 2.49 |
| opus-replay | M6 | 13.4 | 41.9 | 20813 | 14862 | 355.0 | 2.49 |

Each new job used one H100 80 GB. Scheduler minutes including setup and return by job were M6 7.79, R5 11.73. These jobs serve multiple reports. Count each job once across the series.  Registry minutes count training and passage generation only. Shared process memory peaks can cover more than one condition. Throughput uses the model's own tokens and excludes setup. CPU scoring is separate.

[Machine-readable results](metrics.json) include SacreBLEU 2.5.1 signatures, full precision, both overlap exclusions, prediction digests, fit digests where applicable, resource records and paired coefficients. See [the common methods and replay code](../Meyer-Op26/report.md) for settings, checks, data attribution and budget. Main 3b654b20ec321212f77495286b72706e420e2a26, 26 December UTC. Train and development only. No independent panel or expert claim. No held-out evaluation.

Board conditions: H4-Op26-opus-letters, H4-Op26-opus-replay

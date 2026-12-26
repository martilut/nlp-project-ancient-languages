# S2 · Seed, instruction and reproduction sensitivity

OPUS-MT de-en mean 47.21, sample SD 0.78, range 46.41–47.96. NLLB-200 distilled 600M mean 46.53, sample SD 0.52, range 45.94–46.85. The Qwen prompt change was +0.11 [-0.09, +0.38].

Start each fit from the original base, changing order and the random state used for adaptation at seeds 42, 7 and 123. All contain the full 484 pairs. Three seeds characterize spread and do not support estimating tail risk. Each seed contrast is that seed minus seed 42. All fits are retained. The difference between recipes at the seed-42 endpoint is smaller than the OPUS seed range. The 10–100% curves in S4 describe size sensitivity at a single seed and should remain distinct from across-seed replication.

Reload QDUEL-01 and change the instruction to C1 wording at the same 896-token cap, model, NF4 double quantization, BF16 computation and chat template. Prompt contrast is the variant minus the original after reloading. Raw prediction texts matched all 98 archived outputs exactly. No new Qwen fit was performed. Training order, checkpoint and decoding must be kept separate when comparing the original F1 aggregate.

C4 excludes nine strict training-overlap IDs at eight words and one at ten in sensitivity analyses. This tests contiguous overlap. Nothing here rules out pretraining contamination. Cue matches give a separate diagnostic. For NLLB seed 123 had slightly higher chrF than 7 but recovered five fewer reference tuples. A high score can reward familiar phrasing without resolving the roles of the fencers.

## Development scores

| Condition | chrF | chrF++ | BLEU | Minus 8 | Flag | Cap | Empty | Cue hits / 140 | Cue F1 % |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| opus-100 | 46.41 | 45.08 | 19.61 | 45.30 | 10 | 5 | 0 | 96 | 73.56 |
| opus-s7 | 47.26 | 46.08 | 21.23 | 46.04 | 5 | 2 | 0 | 97 | 73.76 |
| opus-s123 | 47.96 | 46.51 | 21.04 | 46.93 | 8 | 1 | 0 | 100 | 76.05 |
| nllb-100 | 45.94 | 44.35 | 17.00 | 44.95 | 23 | 7 | 0 | 98 | 71.01 |
| nllb-s7 | 46.82 | 45.28 | 19.30 | 45.74 | 17 | 4 | 0 | 106 | 75.44 |
| nllb-s123 | 46.85 | 45.26 | 19.15 | 46.06 | 19 | 4 | 0 | 101 | 72.14 |
| orig-100 | 63.88 | 62.64 | 37.50 | 63.50 | 1 | 0 | 0 | – | – |
| q4fit-tuned | 63.88 | 62.64 | 37.50 | 63.50 | 1 | 0 | 0 | 125 | 90.58 |
| q4fit-alternate | 63.99 | 62.77 | 37.89 | 63.60 | 1 | 0 | 0 | 126 | 91.64 |

All systems retained the same 98 Meyer passages and one English reference by Rebecca L. R. Garber. Minus 8 removes nine passages with strict training overlaps. Flag counts passages with any C4 alert against the original source, including repetitions, empty parts and cap hits. Cap counts passages with a part reaching the token limit. The final two columns use the CPU-03 lexical probe on 140 reference tuples. A match can still have the wrong agent or sequence. Absent archived probes appear as dashes. All conclusions are exploratory.

## Paired differences

| Contrast | Δ chrF [95%] | Chapter omission range | W / T / L | Δ minus 8 | Δ chrF++ | Δ BLEU |
|---|---:|---:|---:|---:|---:|---:|
| opus-seed7 | +0.86 [+0.12, +1.67] | [+0.56, +1.14] | 56 / 1 / 41 | +0.74 | +1.00 | +1.62 |
| opus-seed123 | +1.55 [+0.40, +2.63] | [+1.15, +2.03] | 56 / 1 / 41 | +1.62 | +1.43 | +1.43 |
| nllb-seed7 | +0.88 [-1.69, +3.13] | [-0.04, +1.58] | 59 / 0 / 39 | +0.79 | +0.92 | +2.31 |
| nllb-seed123 | +0.91 [-0.98, +3.57] | [+0.20, +1.85] | 52 / 0 / 46 | +1.10 | +0.91 | +2.15 |
| reload | +0.00 [+0.00, +0.00] | [+0.00, +0.00] | 0 / 98 / 0 | +0.00 | +0.00 | +0.00 |
| prompt | +0.11 [-0.09, +0.38] | [+0.05, +0.21] | 52 / 3 / 43 | +0.10 | +0.14 | +0.40 |

Each difference uses the same passages and 10,000 paired chapter resamples, seed 42. The chapter range omits each of seven chapters in turn. W / T / L compares sentence chrF with a tolerance of 1e-9. Intervals describe chapter composition at fixed settings. Seven chapters cannot quantify all sources of uncertainty. Multiple exploratory contrasts are unadjusted.

## Cost and reproducibility

| Condition | Job | Train s | Decode s | Input tokens | Generated | Tok/s | Peak GiB |
|---|---|---:|---:|---:|---:|---:|---:|
| opus-100 | R5 | 10.6 | 45.9 | 20813 | 16728 | 364.8 | 2.49 |
| opus-s7 | M6 | 10.6 | 39.2 | 20813 | 14057 | 358.2 | 2.49 |
| opus-s123 | M6 | 10.9 | 41.8 | 20813 | 14926 | 356.9 | 2.49 |
| nllb-100 | R1 | 37.7 | 198.3 | 20572 | 19297 | 97.3 | 10.62 |
| nllb-s7 | M4 | 41.5 | 192.8 | 20572 | 17504 | 90.8 | 10.63 |
| nllb-s123 | M4 | 41.3 | 195.9 | 20572 | 17652 | 90.1 | 10.62 |
| q4fit-tuned | QN | 0.0 | 918.2 | 24746 | 14198 | 15.5 | 3.93 |
| q4fit-alternate | QN | 0.0 | 914.2 | 25954 | 14201 | 15.5 | 3.93 |

Each new job used one H100 80 GB. Scheduler minutes including setup and return by job were M4 12.01, M6 7.79, QN 52.73, R1 15.90, R5 11.73. These jobs serve multiple reports. Count each job once across the series.  Registry minutes count training and passage generation only. Shared process memory peaks can cover more than one condition. Throughput uses the model's own tokens and excludes setup. CPU scoring is separate.

[Machine-readable results](metrics.json) include SacreBLEU 2.5.1 signatures, full precision, both overlap exclusions, prediction digests, fit digests where applicable, resource records and paired coefficients. See [the common methods and replay code](../Meyer-Op26/report.md) for settings, checks, data attribution and budget. Main 3b654b20ec321212f77495286b72706e420e2a26, 26 December UTC. Train and development only. No independent panel or expert claim. No held-out evaluation.

Board conditions: S2-Op26-nllb-s7, S2-Op26-nllb-s123, S2-Op26-opus-s7, S2-Op26-opus-s123, S2-Op26-q4fit-alternate

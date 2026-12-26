# A4-check-operator26-20261226-01 · Strict source reuse after matching chapter and length

A4 · independent consistency review and exploratory extension · operator26 · 26 December UTC

## Review of DEV-02

**The source exclusions and reported subset composition reproduce.** Matching NFC casefolded contiguous alphanumeric words within a single training row gives nine development rows with at least eight shared words and one with at least ten. The eight-word cases come from four of seven chapters. All kept and removed counts, chapter compositions, total and median words and reported score subtractions agree with the [original audit](../DEV-02/audit.json). Its private Qwen and NLLB predictions were unavailable. The original uncertainty estimates and prediction scores therefore remain independently unverified.

## New diagnostic

Report corpus chrF of tuned minus its own matched control on the complete sample, after removing full-bank matches and after removing actual seed-42 training-bank matches. Keep failures. All four QDUEL runs used 484 training rows. S4 used 48, 121, 242 or 363, with 1, 2, 4 and 6 exposed IDs respectively. The full-bank definition discards additional rows in smaller S4 runs. Ordered subset hashes matched the published manifest.

| Condition | All 98 | Without full-bank eight-word matches | Without own eight-word matches | Difference in gains on matched groups |
|---|---:|---:|---:|---:|
| QDUEL-01 | 19.20 | 18.82 | 18.82 | 4.52 |
| QDUEL-02 | 19.45 | 19.27 | 19.27 | 4.54 |
| QDUEL-03 | 17.46 | 17.33 | 17.33 | 3.20 |
| QDUEL-04 | 14.30 | 14.09 | 14.09 | 2.28 |
| S4 10% | 2.24 | 2.02 | 2.21 | 0.76 |
| S4 25% | 8.60 | 8.35 | 8.58 | 0.91 |
| S4 50% | 14.71 | 14.47 | 14.51 | 2.38 |
| S4 75% | 17.19 | 16.80 | 16.82 | 3.98 |

The last column compares the **same nine full-bank matches** with nine unique nonmatches from the same chapters in every run. Only the full-data runs have all nine matches in their own training bank. Before consulting scores, minimize total absolute source length gap within chapters using one-to-one assignment. Exhaustive enumeration yielded one optimal set of controls. Median source lengths were 112 and 104, with paired gaps from 0 to 17 words and median gap 3. The QDUEL-01 corpus gain was +23.70 on the nine exposed rows and +19.18 on controls. The contrast ranges from +1.29 to +9.40 under one contributing chapter omission. S4 10%, 25% and 50% contrasts can change sign.

This post hoc check uses exact runs of eight words, unlike the broader median trigram split. Nine exposed rows give little independent evidence. Chapter matching does not remove difficulty, terminology, prompt or pretraining effects. Consistent gains on the remaining 89 rows weigh against a complete explanation by strict phrase reuse. They cannot rule out other overlap.

**Next study.** Predeclare passage families, evaluate matched exclusions on a separate development collection and keep a fixed denominator for comparisons across training sizes.

## Reproduction and limits

Base 3b654b20ec321212f77495286b72706e420e2a26 · 26 December 2026 UTC. [Aggregate results and input digests](summary.json). The [data card](../../../data/phase1.md) covers Joachim Meyer, German transcription by Michael Chidester and English by Rebecca L. R. Garber, Wiktenauer 168318. No held-out rows, generation, weights, paid services or GPUs were used. Findings are exploratory. Human review is pending.

Use Python 3.12.3, NumPy 2.3.5, SciPy 1.16.3 and SacreBLEU 2.5.1. From this report directory, set REPO to the pinned checkout and DATA to a private directory with meyer-train.jsonl and meyer-dev.jsonl. OUT is a new directory outside the repository. ARCHIVES is a private directory with QDUEL-01 through QDUEL-04 and S4-Q42-10, -25, -50 and -75 subdirectories, each holding original base.csv and tuned.csv. All 16 digests, 98-ID joins and registry chrF, chrF++ and BLEU scores were checked. QDUEL-01, -04 and the four S4 runs share identical base output. These runs are dependent. Input conditions differ, particularly in QDUEL-03 with retrieval. Keep all generated row-level files private. The final replay took 19.18 seconds on one CPU with peak RSS 144,568 KiB.

```sh
umask 077
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
sha256sum -c SHA256SUMS
python3 -B A4.py "$REPO" "$DATA" "$OUT" "$ARCHIVES"
cmp "$OUT/summary.json" summary.json
```

Board conditions: study

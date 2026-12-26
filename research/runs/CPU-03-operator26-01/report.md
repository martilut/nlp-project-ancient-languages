# CPU-03 · QDUEL and S4 gains in reference relation overlap

Board conditions: study

Operator26 · 26 December 2026 UTC · exploratory replay of [CPU-03](https://github.com/martilut/nlp-project-ancient-languages/blob/595854c049532cdff6fcd99f9c12ec9447e26295/research/runs/CPU-03/report.md) at `595854c049532cdff6fcd99f9c12ec9447e26295`. Independent review pending. For replay, use the pinned #30 source tree with this directory added, or main after #30 is integrated. [Aggregate and input hashes](summary.json) · [replay](relations.py) · [checks](check.py).

Use each saved prompt's own control. Extract unique English side, edge, action, negation and count tuples per passage, then sum intersections and denominators across all 98 Garber dev IDs. The 61 passages with reference tuples contribute 140 target tuples. Output-only tuples on the remaining 37 still count against micro F1. The predeclared German source and train/dev partitions and the original model runs are unchanged. No inference.

| Run | Base F1 % | Tuned F1 % | Gain in points, descriptive 95% interval | Side / 93, base → tuned | Edge / 29, base → tuned |
|---|---:|---:|---:|---:|---:|
| QDUEL-01 | 63.23 | 90.58 | +27.35 [23.93, 31.98] | 84 → 85 | 4 → 28 |
| QDUEL-02 | 69.23 | 90.71 | +21.48 [17.87, 25.08] | 71 → 86 | 19 → 28 |
| QDUEL-03 | 79.57 | 91.04 | +11.47 [7.37, 14.74] | 80 → 86 | 21 → 28 |
| QDUEL-04 | 63.23 | 88.97 | +25.74 [22.72, 29.30] | 84 → 83 | 4 → 28 |
| S4 10% | 63.23 | 75.28 | +12.05 [8.29, 15.91] | 84 → 81 | 4 → 12 |
| S4 25% | 63.23 | 86.12 | +22.89 [18.99, 28.12] | 84 → 83 | 4 → 25 |
| S4 50% | 63.23 | 90.39 | +27.16 [24.17, 30.65] | 84 → 86 | 4 → 28 |
| S4 75% | 63.23 | 88.89 | +25.66 [22.45, 29.47] | 84 → 84 | 4 → 28 |

Reference-side edge wording accounts for 24 of QDUEL-01's 33 additional matches, while side matches rose by one. The glossary and retrieval condition starts much higher. Tuned QDUEL-03 minus tuned QDUEL-01 is +0.46 points [−1.65, +2.38]. The secondary S4 50% minus 100% contrast is −0.19 [−1.41, +1.87], despite the lower chrF at half the training budget. Neither interval establishes equivalence. QDUEL-01 supplies S4 100%. The identical base CSV for QDUEL-01, QDUEL-04 and S4 counts as one shared control.

Each interval resamples seven paired chapters with replacement 10,000 times at seed 42. Compute F1 after summing resampled counts. The first audit stopped because two draws had zero denominators. For each comparison, exclude those two draws on both sides and use 9,998 valid paired draws. The aggregate records exclusions and leave-one-chapter-out ranges. The distribution is coarse. These lexical rules miss synonyms, actors, event order and repeated relations. Two action-target and three negation references cannot establish technical safety. Blinded expert review of the original German is needed.

## Reproduction

Use [CPU-03 dependencies](https://github.com/martilut/nlp-project-ancient-languages/blob/595854c049532cdff6fcd99f9c12ec9447e26295/research/cpu26/README.md), Python 3.12.3, private Meyer train/dev under D, and A containing one subfolder per run with original base.csv and tuned.csv. Names follow the [QDUEL](../QDUEL-01/artifacts.sha256) and [S4](../S4-AngrySigma-20261225-01/artifacts.sha256) manifests. Verify the frozen 484 train/98 dev files and all 16 CSV hashes. No held-out test, GPU or spend. Retain all predictions, including the tuned QDUEL-02, 10% and 25% caps. No blanks. The custodian retains the originals. Stop on mismatch or at 30 CPU minutes. Final run used 4.25 CPU seconds.

```bash
set -eu
umask 077
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
R=research/runs/CPU-03-operator26-01
python "$R/check.py"
python "$R/relations.py" "$D" "$A" "$D/CPU-03-final"
cmp "$D/CPU-03-final/summary.json" "$R/summary.json"
```

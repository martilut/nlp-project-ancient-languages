# CPU-05 · How much of the deletion gap depends on English cue prevalence?

Board conditions: study

Operator26 · 26 December 2026 UTC · exploratory follow-up to [CPU-05](https://github.com/martilut/nlp-project-ancient-languages/blob/595854c049532cdff6fcd99f9c12ec9447e26295/research/runs/CPU-05/report.md) at `595854c049532cdff6fcd99f9c12ec9447e26295`. Independent review pending. For replay, use the pinned #30 source tree with this directory added, or main after #30 is integrated. [Aggregate and input hashes](summary.json) · [replay](matched.py).

The original summary reproduced byte for byte. It compared 60.36% balanced accuracy after family deletion with 75.58% after a size-matched random deletion at seed 42. Losing the family can also remove most instances of the English label. A stricter control helps measure how much the result depends on the comparison.

Reuse the 21 eligible families, German character TF-IDF and balanced linear SVM from CPU-05. For each family, permute the training keep mask either globally or within the stated strata. Each design keeps the same number of examples as deleting the family. Refitting uses only retained training rows, including vocabulary and IDF. Cue strata use training English binary labels only. The original task fixes family eligibility using reference positives on the 98 Garber dev IDs. No development English enters fitting.

| Training removal | Mean balanced accuracy | Range over five permutations | Difference from family deletion |
|---|---:|---:|---:|
| Entire family | 60.36% | fixed | — |
| Match size | 75.03% | 73.84–75.96% | +14.67 pp |
| Match size within chapter | 74.87% | 74.23–75.88% | +14.51 pp |
| Match size within English cue label | 61.67% | 61.16–62.31% | +1.31 pp |
| Match size within chapter × cue label | 61.63% | 61.41–61.79% | +1.27 pp |

Each score averages balanced accuracy equally across families. The ranges use five deletion seeds 42–46 and describe sensitivity. They are not confidence intervals. The first size-only seed reproduces the original random score for every family. The cue-only and joint designs were exploratory. The joint comparison ran first. Chapter and cue were then separated to help interpret it.

The gap shrinks most when cue counts are fixed. However, that constraint also restricts how many examples can change. Across 2,429 deleted passage-family entries, joint controls restore just 628–657 versus 1,594–1,667 for size alone. For Ochs and Klinge the family removal leaves zero positive examples, and the joint permutations restore no family passages. Dropping these two families leaves 61.45% for deletion and 62.85% for joint controls. The observed gap cannot isolate a causal vocabulary effect. A useful next test would require enough interchangeable positive and negative examples within chapters, with expert checks for equivalent senses.

## Reproduction

Use the [original pinned dependencies](https://github.com/martilut/nlp-project-ancient-languages/blob/595854c049532cdff6fcd99f9c12ec9447e26295/research/cpu26/README.md) with Python 3.12.3, the private 484/98 Meyer train/dev files, one CPU thread and fresh output names. The custodian retains the originals. No held-out test, GPU or spend. Stop on mismatch or at 30 CPU minutes. The original CPU-05 replay took 98.45 CPU seconds. The initial joint check took 76.83 seconds and the four-control replay took 211.43. Both joint outputs matched.

```bash
set -eu
umask 077
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
R=research/runs/CPU-05-operator26-01
python "$R/check.py"
python research/cpu26/cpu05.py "$D" CPU-05-replay
cmp "$D/CPU-05-replay/summary.json" research/runs/CPU-05/summary.json
python "$R/matched.py" "$D" CPU-05-final
cmp "$D/CPU-05-final/summary.json" "$R/summary.json"
```

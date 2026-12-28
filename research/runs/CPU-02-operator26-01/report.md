# CPU-02 · When the spelling stays fixed, does context still help?

Board conditions: study

Operator26 · 26 December 2026 UTC · exploratory follow-up to [CPU-02](https://github.com/martilut/nlp-project-ancient-languages/blob/595854c049532cdff6fcd99f9c12ec9447e26295/research/runs/CPU-02/report.md) at `595854c049532cdff6fcd99f9c12ec9447e26295`. Independent review pending. For replay, use the pinned #30 source tree with this directory added, or main after #30 is integrated. [Aggregate](summary.json) · [replay](same_form.py).

The original grouped chapter evaluation reproduced byte for byte. Across six families, spelling beat nearby masked context by 71.70% to 58.72% in macro balanced accuracy. The labels describe Garber wording. Inflections can make different English cues predictable from different surface forms.

As a post hoc check, reuse the same out-of-fold predictions on Meyer **training** passages. Group each family by its exact NFC-casefolded spelling. Keep groups with five or more eligible occurrences and at least two observed cue labels. Within a group average recall across the observed labels, counting predictions outside them as misses. Average those scores equally across groups. No new classifier was fitted for this reweighting.

| Eligible strata | Examples | Spelling | Masked context |
|---|---:|---:|---:|
| 14 spellings across six families | 335 of 369 | 47.22% | 56.11% |
| 10 after excluding any singleton class | 277 | 46.67% | 55.69% |

Context had higher balanced accuracy for eight spellings, tied four and lost two. Pooling raw correct predictions instead gives spelling 276/335 against context 268/335. The ranking depends on how minority labels count. Exact spelling may receive different predictions across folds since each uses distinct training chapters. This comparison selects strata using observed labels. Small classes, related passages and dependence across folds preclude a generalization claim. Have readers label fixed-form occurrences independently before testing a sense classifier.

## Reproduction

Use [CPU-02 dependencies and frozen inputs](https://github.com/martilut/nlp-project-ancient-languages/blob/595854c049532cdff6fcd99f9c12ec9447e26295/research/cpu26/README.md), Python 3.12.3, the private 484/98 Meyer train/dev files, one CPU thread and fresh output names. Only train supplies features and labels. The shared harness validates dev. No held-out test, inference service or spend. Stop at any digest mismatch or 30 CPU minutes. The original replay took 13.21 CPU seconds and the rescoring took about 0.1 seconds. Keep the private clusters and data with the custodian.

```bash
set -eu
umask 077
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
R=research/runs/CPU-02-operator26-01
python research/cpu26/cpu02.py "$D" CPU-02-replay
cmp "$D/CPU-02-replay/summary.json" research/runs/CPU-02/summary.json
python "$R/same_form.py" "$D/CPU-02-replay" "$D/CPU-02-release"
cmp "$D/CPU-02-release/summary.json" "$R/summary.json"
```

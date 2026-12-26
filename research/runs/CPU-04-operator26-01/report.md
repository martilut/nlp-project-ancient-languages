# CPU-04 · Which retrieval methods cover unseen surface forms?

Board conditions: study

Operator26 · 26 December 2026 UTC · exploratory sensitivity analysis of [CPU-04](https://github.com/martilut/nlp-project-ancient-languages/blob/595854c049532cdff6fcd99f9c12ec9447e26295/research/runs/CPU-04/report.md) at `595854c049532cdff6fcd99f9c12ec9447e26295`. Independent review pending. For replay, use the pinned #30 source tree with this directory added, or main after #30 is integrated. [Counts and hashes](summary.json) · [replay](unseen.py).

The primary retrieval target is a passage containing the same spelling family. An exact training form satisfies this criterion immediately. Partition the 426 original queries by whether the first family occurrence in the dev passage had that exact NFC-casefolded form anywhere in 484 German training passages. Only 11 queries, from 11 passages across eight families, lacked an exact match.

| Method | Seen hits / 415 | Unseen hits / 11 | Total hits / 426 |
|---|---:|---:|---:|
| Exact form | 415 | 0 | 415 |
| BM25 | 408 | 9 | 417 |
| Word TF-IDF | 405 | 8 | 413 |
| Character TF-IDF | 396 | 11 | 407 |
| RIDGES normalized | 403 | 10 | 413 |
| Masked word | 373 | 8 | 381 |
| Hybrid | 411 | 9 | 420 |

The hybrid's five extra hits over exact match comprise nine new hits and four losses. Character retrieval found two additional unseen queries relative to hybrid but covered fewer overall. Eleven cases provide little support for ranking methods. The first-occurrence rule can include another spelling of the family in the window. Same-family hit@5 alone cannot show that a candidate supports the same interpretation. Have blinded readers compare source evidence for these cases before changing a retrieval policy.

## Reproduction

Use [CPU-04 dependencies and private inputs](https://github.com/martilut/nlp-project-ancient-languages/blob/595854c049532cdff6fcd99f9c12ec9447e26295/research/cpu26/README.md) with Python 3.12.3. Reuse an original private retrieval file or regenerate it, then use a fresh output name. The audit ran just the Meyer and RIDGES sections with frozen checksums. The separate historical comparison pools and N1/N2 transfer estimates were outside this check. All published Meyer retrieval fields and the dev transfer fields matched. German sources only for ranking. Keep raw material private and credit the RIDGES project and Bollmann as in the [data card](../../../data/phase1.md). No held-out test, GPU or spend. Stop on mismatch or at 30 CPU minutes. The restricted retrieval replay took 3.14 CPU seconds and the count audit took 0.54.

```bash
set -eu
umask 077
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
R=research/runs/CPU-04-operator26-01
python research/cpu26/cpu04.py "$D" CPU-04-replay
python "$R/unseen.py" "$D" CPU-04-final "$D/CPU-04-replay"
cmp "$D/CPU-04-final/summary.json" "$R/summary.json"
```

# B4-check-operator26-20261226-01 · Does BM25 beat controls for length and weapon?

B4 · independent reproduction and exploratory extension · operator26 · 26 December UTC

## Review of CPU-01

**The retrieval portion reproduces.** The four published rankings for all 98 queries against 484 German training passages matched the [original private ranking digest](../CPU-01/SHA256SUMS) byte for byte. All top-one, mean top-three, eight-word exclusion and chapter interval fields matched [CPU-01](../CPU-01/metrics.json) within 1e-10. An independent implementation of BM25 also reproduced every ordered top three. Four original retrieval unit tests passed.

The proxy scores each retrieved training English against the development English reference with sentence chrF. It measures resemblance to a single translation. It cannot establish relevance to the fencing action or improvement in generated translations.

## New diagnostic

Preserve unique German query words, k1 of 1.5, training-only document frequencies and stable source-order ties. Vary document length normalization, use the nearest training source length alone, and compare the standard winner against the mean of the 20 other training passages from its weapon closest to its German length. Rank all candidates before accessing the English proxy. The twenty alternatives are deterministic and the median absolute length gap from the winner is 15 words. Standard BM25 retrieved the query weapon in 72 of 98 cases.

| Method | Mean top-one proxy | Without nine overlaps | Difference vs standard BM25, chapter 95% interval |
|---|---:|---:|---:|
| Standard BM25, b = 0.75 | 37.62 | 37.04 | — |
| No length adjustment, b = 0 | 26.62 | 26.47 | −11.00 [−13.86, −8.21] |
| Full adjustment, b = 1 | 37.92 | 37.24 | +0.30 [−0.87, +1.02] |
| Closest source length | 31.73 | 31.46 | −5.89 [−8.10, −4.03] |
| Mean of 20 matched alternatives | 33.79 | 33.39 | −3.83 [−6.00, −2.55] |

Paired percentiles use 10,000 draws of seven whole chapters, seed 42. The no-adjustment ranking changes 76 winners. Full adjustment changes 28 and its small advantage changes sign under omission of a chapter. The twenty-alternative contrast favors standard BM25 under every chapter omission. The controls match length approximately and contrast one selected winner against the average neighboring alternative. This unsupervised control does not isolate a causal effect. No parameter was promoted.

**Next study.** Compare blinded technical relevance at a fixed context budget using standard BM25 and an independently defined alternative. Score supporting evidence and contradictions before introducing translation outcomes.

## Reproduction and limits

Base 3b654b20ec321212f77495286b72706e420e2a26 · 26 December 2026 UTC. [Aggregate results and input digests](summary.json). The [data card](../../../data/phase1.md) covers Joachim Meyer, German transcription by Michael Chidester and English by Rebecca L. R. Garber, Wiktenauer 168318. No held-out rows, generation, weights, paid services or GPUs were used. Findings are exploratory. Human review is pending.

Use Python 3.12.3, NumPy 2.3.5, SciPy 1.16.3 and SacreBLEU 2.5.1. From this report directory, set REPO to the pinned checkout and DATA to a private directory with meyer-train.jsonl and meyer-dev.jsonl. OUT is a new directory outside the repository. No model archives are needed. The replay writes private retrieval IDs before evaluating the reference proxy. Keep all generated row-level files private. The final replay took 19.77 seconds on one CPU with peak RSS 216,468 KiB.

```sh
umask 077
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
sha256sum -c SHA256SUMS
python3 -B B4.py "$REPO" "$DATA" "$OUT"
cmp "$OUT/summary.json" summary.json
```

Board conditions: study

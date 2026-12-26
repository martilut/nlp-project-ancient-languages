# E1-check-operator26-20261226-01 · Which failure flags recur across archived outputs?

E1 · independent consistency review and exploratory extension · operator26 · 26 December UTC

## Review of DEV-02

**The alert arithmetic and selection effects reproduce. The original prediction-level judgments remain open.** The [published audit](../DEV-02/audit.json) lists 2 Qwen and 35 NLLB alerts with one shared row. Their union removes 36 of 98 passages and leaves source medians of 170.5 words removed versus 81.5 retained. The human reference triggers repetition on the shared row. The original CSVs were unavailable for recomputing model-side flags or quality estimates. The project’s direct Qwen control and the QDUEL base are distinct artifacts.

## New diagnostic

Apply the original source length, four-gram repetition, copy and possible German rules and recorded generation limits to eight archived development pairs. Add the DEV-02 half-reference-length rule, which changes no archived alert count. All 16 standard alert totals agree with the registry. The 8 tuned runs have nine alerts across six IDs. Five IDs trigger in a single run each, while one triggers in four. All six belong to the older 36-ID union. This is a retrospective intersection in the same passages, with long rows overrepresented.

| Condition | Base alerts | Tuned alerts | New IDs after tuning | Tuned maximum four-gram count |
|---|---:|---:|---:|---:|
| QDUEL-01 | 4 | 1 | 0 | 4 |
| QDUEL-02 | 16 | 2 | 0 | 139 |
| QDUEL-03 | 8 | 1 | 0 | 4 |
| QDUEL-04 | 4 | 1 | 1 | 4 |
| S4 10% | 4 | 2 | 1 | 116 |
| S4 25% | 4 | 1 | 1 | 445 |
| S4 50% | 4 | 0 | 0 | 3 |
| S4 75% | 4 | 1 | 0 | 4 |

The four tuned alerts on the shared row repeat the same four-gram as the reference. Three distinct tuned rows reach the cap, exceed twice source length and repeat a four-gram at least 116 times. Threshold sensitivity is substantial. Requiring five repetitions leaves the three capped events. Requiring three instead gives 44 tuned repetition alerts across 784 run-passage combinations. The default of four gives eight such alerts. The remaining tuned alert combines source copying with a possible language mismatch. The same row can switch reasons after tuning. Shared reference wording does not certify a correct translation.

**Next study.** Have a blinded reader distinguish source-supported recurrence from looping, review under-translation separately, and sample unflagged controls matched on source length and chapter. Hold decoding policy constant before comparing rates.

## Reproduction and limits

Base 3b654b20ec321212f77495286b72706e420e2a26 · 26 December 2026 UTC. [Aggregate results and input digests](summary.json). The [data card](../../../data/phase1.md) covers Joachim Meyer, German transcription by Michael Chidester and English by Rebecca L. R. Garber, Wiktenauer 168318. No held-out rows, generation, weights, paid services or GPUs were used. Findings are exploratory. Human review is pending.

Use Python 3.12.3, NumPy 2.3.5, SciPy 1.16.3 and SacreBLEU 2.5.1. From this report directory, set REPO to the pinned checkout and DATA to a private directory with meyer-train.jsonl and meyer-dev.jsonl. OUT is a new directory outside the repository. ARCHIVES is a private directory with QDUEL-01 through QDUEL-04 and S4-Q42-10, -25, -50 and -75 subdirectories, each holding original base.csv and tuned.csv. All 16 digests, 98-ID joins and registry chrF, chrF++ and BLEU scores were checked. QDUEL-01, -04 and the four S4 runs share identical base output. These runs are dependent. Input conditions differ, particularly in QDUEL-03 with retrieval. Keep all generated row-level files private. The final replay took 12.32 seconds on one CPU with peak RSS 140,620 KiB.

```sh
umask 077
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
sha256sum -c SHA256SUMS
python3 -B E1.py "$REPO" "$DATA" "$OUT" "$ARCHIVES"
cmp "$OUT/summary.json" summary.json
```

Board conditions: study

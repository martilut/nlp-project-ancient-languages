# B2-check-operator26-20261226-01 · How much shared wording occurs outside the paired training set?

B2 · independent consistency review and exploratory extension · operator26 · 26 December UTC

## Review of the original evidence

**The public counts are internally consistent. The private B2 outputs and the source-edit judgments remain unverified.** Reconstructing the 12 pilot and 86 additional source rows from frozen development German reproduced the [B2 source digest](../B2-AngrySigma-20261223-01/frozen.sha256). All 56 [aggregate rows](../B2-AngrySigma-20261223-01/aggregate.csv) agree with expected sample sizes and the listed limit events. The four registry records match the full-set scores to reported precision. The [source checks](../B2-AngrySigma-20261223-01/source-checks.csv) contain 24 distinct eligible IDs, balanced across weapons, with 9 side, 9 target and 6 detail cases. All 24 are marked successful. None covers an initially empty GLM response.

The [original study](../B2-AngrySigma-20261223-01/report.md) distinguishes seven reconstructed empty responses from three still empty after selective retries. Its verification routine rebuilds the seven first-pass outputs from an operator log. Original usage for those rows is unknown. A larger cap and another sampling attempt changed together. Neither the 17.01-point primary advantage nor the paired chapter intervals were independently rescored here.

## New diagnostic

For each development output, find its longest contiguous match with its own Garber reference using NFC, casefolding and alphanumeric words. Among matches at least eight words long, check whether any shared eight-word window appears in one English training row. Control and tuned output use the same paired training bank for this diagnostic. The controls did not receive supervised tuning in these runs. Each S4 bank uses its exact seed-42 subset, with ordered ID digests checked.

| Tuned condition | Control ≥8 | Tuned ≥8 | Any also in training | All shared windows outside training | Longest tuned |
|---|---:|---:|---:|---:|---:|
| QDUEL-01 | 19 | 79 | 26 | 53 | 32 |
| QDUEL-02 | 17 | 79 | 27 | 52 | 32 |
| QDUEL-03 | 29 | 73 | 27 | 46 | 32 |
| QDUEL-04 | 19 | 63 | 14 | 49 | 24 |
| S4 10% | 19 | 36 | 1 | 35 | 14 |
| S4 25% | 19 | 51 | 4 | 47 | 15 |
| S4 50% | 19 | 67 | 12 | 55 | 29 |
| S4 75% | 19 | 73 | 21 | 52 | 29 |

Each column counts passages out of 98 except the last, which counts words. No output matched a complete normalized reference. Removing the nine German training-overlap rows still leaves 70 of 89 QDUEL-01 translations with a shared eight-word phrase. A phrase absent from the supervised bank can arise from fluent recombination, recurring conventions, other exposure or retrieval. This statistic cannot distinguish them. It differs from counting all repeated five-word windows against a training bank.

**Next study.** Ask a separate reader to score the archived 24 pairs while blinded to the original judgments. Require the exact slot and referent and retain disagreements. Test a fixed cap on a separately authorized sample before attributing failures to reasoning budget.

## Reproduction and limits

Base 3b654b20ec321212f77495286b72706e420e2a26 · 26 December 2026 UTC. [Aggregate results and input digests](summary.json). The [data card](../../../data/phase1.md) covers Joachim Meyer, German transcription by Michael Chidester and English by Rebecca L. R. Garber, Wiktenauer 168318. No held-out rows, generation, weights, paid services or GPUs were used. Findings are exploratory. Human review is pending.

Use Python 3.12.3, NumPy 2.3.5, SciPy 1.16.3 and SacreBLEU 2.5.1. From this report directory, set REPO to the pinned checkout and DATA to a private directory with meyer-train.jsonl and meyer-dev.jsonl. OUT is a new directory outside the repository. ARCHIVES is a private directory with QDUEL-01 through QDUEL-04 and S4-Q42-10, -25, -50 and -75 subdirectories, each holding original base.csv and tuned.csv. All 16 digests, 98-ID joins and registry chrF, chrF++ and BLEU scores were checked. QDUEL-01, -04 and the four S4 runs share identical base output. These runs are dependent. Input conditions differ, particularly in QDUEL-03 with retrieval. Keep all generated row-level files private. The final replay took 11.94 seconds on one CPU with peak RSS 174,036 KiB.

```sh
umask 077
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
sha256sum -c SHA256SUMS
python3 -B B2.py "$REPO" "$DATA" "$OUT" "$ARCHIVES"
cmp "$OUT/summary.json" summary.json
```

Board conditions: study

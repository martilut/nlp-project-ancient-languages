# S1 · Adapted Qwen3-4B versus the served GLM baseline

S1-AngrySigma-20261225-01 · AngrySigma · 25 December 2026 UTC · exploratory, pending review · dd69727

**The ranking reversed after adaptation.** Compared with the B2 GLM 5.3 Flash first pass, QDUEL-01 went from 7.41 chrF behind to 11.79 ahead on the same 98 Garber passages. The systems differ in deployment, prompt and decoding. GLM's exact parameter count and checkpoint revision were unavailable. This comparison cannot isolate model size. It also cannot resolve historical accuracy or possible pretraining overlap.

I chose QDUEL-01 for its raw-source prompt and absence of retrieval. The full-set aggregate scores were known before this analysis. No new model selection, training or inference. Primary comparison uses every first attempt. Secondary comparisons diagnose missing outputs and phrase reuse.

| Comparison | n | Qwen minus GLM chrF | 95% chapter interval |
|---|---:|---:|---:|
| Untuned vs first pass | 98 | −7.41 | −9.94 to −5.79 |
| Tuned vs first pass | 98 | +11.79 | +8.35 to +13.73 |
| Tuned vs nonempty first pass | 91 | +8.84 | +6.67 to +10.26 |
| Tuned vs selective retries | 98 | +10.11 | +7.37 to +11.71 |
| Tuned vs first pass after strict eight-word exclusion | 89 | +11.73 | +8.15 to +13.73 |
| Tuned vs first pass after strict ten-word exclusion | 97 | +11.84 | +8.37 to +13.73 |

The shared scorer resampled seven chapters jointly 10,000 times at seed 42. The [full results](paired.json) include leave-one-chapter comparisons, BLEU, chrF++, counts and flag types. On sentence chrF, tuned Qwen won 82 passages and lost 16. Even on the 91 nonempty first answers it won 75. Conditioning on successful generation changes the population.

## Matched development results

| System | Nonempty | chrF | chrF++ | BLEU | Flagged |
|---|---:|---:|---:|---:|---:|
| Qwen3-4B before tuning | 98 | 44.69 | 42.93 | 14.83 | 4 |
| Qwen3-4B after tuning | 98 | 63.88 | 62.64 | 37.50 | 1 |
| GLM 5.3 Flash first attempt | 91 | 52.09 | 50.52 | 23.26 | 7 |
| GLM selective retries | 95 | 53.77 | 52.15 | 24.14 | 3 |

The Qwen comparison holds the raw prompt and decoding fixed. The 484-pair, one-epoch seed-42 adapter improved chrF by 19.20 relative to its own control. GLM used a different prompt and a reasoning budget. Independent draws over model seeds were unavailable. For a cleaner scale contrast, compare an untuned larger Qwen with the same prompt and decoding.

## Failure and cost interpretation

GLM exhausted its cap with seven empty first answers. The first-pass comparison reconstructs those seven empty strings from the original run record because the returned file contained selective retries. Four were recovered in the retry condition. Qwen's sole tuned repetition flag also occurs in the human reference. The earlier unblinded [technical review](../QDUEL-01/comparison.md) identified a missed action at 1457. Automatic flags cannot adjudicate fencing semantics. No independent paired expert assessment was performed.

[QDUEL-01](../QDUEL-01/comparison.md) used 47.17 GPU minutes including setup on one H100 for both predictions and one training epoch. It peaked at 10.40 GiB of allocated PyTorch memory. [B2](../B2-AngrySigma-20261223-01/report.md) reported 325.87 seconds of first-attempt client wall time over both batches on an eight-H100 service with concurrent reasoning requests. The latter does not measure dedicated GPU usage. No comparable inference-only cost or speed ratio is available. This rescoring consumed no GPU time or external calls.

## Reproduce

Use Python 3.12 and the [shared evaluation dependencies](../../../evaluation/README.md). Input digests are recorded in [QDUEL](../QDUEL-01/artifacts.sha256) and [B2](../B2-AngrySigma-20261223-01/artifacts.md). Supply the [frozen development file](../../../data/phase1.md), the original QDUEL-01 fit directory and the B2 prediction directory. The script checks published input digests before scoring. Only aggregate statistics are published. The 118 held-out passages were excluded.

```bash
out=$(mktemp)
python research/runs/S1-AngrySigma-20261225-01/compare.py "$DEV" "$QDUEL01" "$B2" > "$out"
diff -u research/runs/S1-AngrySigma-20261225-01/paired.json "$out"
```

Board conditions: study

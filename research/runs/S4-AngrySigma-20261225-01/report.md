# S4 · How much Meyer training data does Qwen3-4B need?

S4-AngrySigma-20261225-01 · AngrySigma · 25 December 2026 UTC · exploratory development · Qwen arm complete, independent review pending · base dd69727

**242 pairs recovered 76.6% of the gain from 484 pairs.** At half the data, tuned Qwen scored 59.40 chrF against 44.69 for its untuned control. The last 121 pairs still added 2.00 points [1.34, 2.60]. This experiment covers one model family at one seed. S4 remains open for comparable bilingual and multilingual curves.

![Gain over the matched untuned control at five training fractions](curve.svg)

| Train | Pairs | chrF | Gain [95% interval] | Share of full gain | chrF++ | BLEU | Flagged |
|---|---:|---:|---:|---:|---:|---:|---:|
| Control | 0 | 44.69 | — | — | 42.93 | 14.83 | 4 |
| 10% | 48 | 46.92 | +2.24 [0.47, 3.16] | 11.7% | 45.56 | 18.71 | 2 |
| 25% | 121 | 53.29 | +8.60 [6.61, 10.60] | 44.8% | 52.08 | 25.24 | 1 |
| 50% | 242 | 59.40 | +14.71 [11.97, 16.31] | 76.6% | 58.13 | 31.94 | 0 |
| 75% | 363 | 61.88 | +17.19 [14.17, 19.10] | 89.6% | 60.67 | 35.27 | 1 |
| 100% · [QDUEL-01](../QDUEL-01/report.md) | 484 | 63.88 | +19.20 [16.29, 21.11] | 100% | 62.64 | 37.50 | 1 |

The normalized area over **10–100%** was **+13.63 chrF gain** [11.39, 15.14], or 58.31 absolute chrF [56.24, 59.66]. Apply the trapezoid rule over nominal percentages and divide by 90. The 0% control is outside the integration range. Gain recovery divides each unrounded gain by the unrounded full-data gain.

### Marginal returns

The first step from 48 to 121 pairs added 6.36 chrF [4.16, 9.28]. The next three increments each added 121 pairs. They yielded **+6.11** [4.30, 7.95], **+2.48** [1.64, 3.02] and **+2.00** [1.34, 2.60]. These exploratory intervals compare adjacent checkpoints on the same passages. They do not establish an optimum or prove that returns will continue to decrease.

### Design and limitations

- [Plan](PLAN.md) and [nested IDs by count and digest](subsets.json). For each fraction take a prefix sorted by SHA-256 of the UTF-8 string `42:<decimal ID>` over the frozen 484 training pairs. Round counts half up. Start each trial independently from [Qwen/Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B/tree/1cfa9a7208912126459214e8b04321603b3df60c) and its tokenizer at the linked revision.
- One epoch, one passage per AdamW update, clipping at 1. NF4 double quantization with BF16 compute. LoRA rank 16, alpha 32, dropout 0.05 on all seven attention and MLP projections. Same learning-rate function as QDUEL-01 with 5% warmup (2, 6, 12, 18, 24 steps) to 5e-5 then cosine decay to 5e-6. More examples also mean more optimizer steps.
- Greedy non-thinking decoding, raw German, 896 new tokens, no examples or retrieval. All 98 untuned ID/prediction pairs matched QDUEL-01 exactly at each size. The four repeated control rows are secondary registry entries. The reference 100% trial and its control were already registered. Keep every generated output including capped generations at 10% and 25%. A repetition alert also appears at 75% and 100%. Flags are screening heuristics. At 10%, the language and copying screens each triggered once.
- [Meyer data card and credits](../../../data/phase1.md). One human reference by Rebecca L. R. Garber for 98 dev passages across seven chapters. No test access, model selection or additional seeds. Resample whole chapters jointly across all outputs 10,000 times at seed 42. Recompute corpus chrF and integrate separately within each draw. Intervals describe chapter variation conditional on this split and seed. They do not cover training variability, multiplicity or accuracy of the fencing interpretation.

### Resources and evidence

| Pairs | Input tokens | Supervised tokens | Timed run, min | Allocated GPU min | Peak PyTorch GiB |
|---|---:|---:|---:|---:|---:|
| 48 | 19,998 | 7,566 | 37.20 | 43.36 | 5.88 |
| 121 | 49,506 | 18,732 | 39.73 | 46.79 | 6.63 |
| 242 | 101,294 | 38,514 | 40.10 | 47.56 | 7.58 |
| 363 | 153,181 | 58,272 | 40.91 | 48.59 | 7.58 |

The four new jobs used **186.29 of 360 authorized GPU minutes** on one H100 80 GB per job. Each was capped at 90 minutes. [Allocation durations](gpu_seconds.json) include setup. The runner timer covers both sets of predictions, training and saving. The same 98 passages are decoded twice even with 48 pairs, so runtime changed much less than data volume. No new spend, failed attempts or retries. Temporary scheduler read timeouts at 50% resolved before final accounting. No additional GPU cost for the reused endpoint.

[Full precision estimates, chapter omissions and metrics](curve.json) · [new file digests](artifacts.sha256) · [endpoint digests](../QDUEL-01/artifacts.sha256) · [reproduction](REPRODUCE.md)

Board conditions: S4-Q42-10, S4-Q42-10-base, S4-Q42-25, S4-Q42-25-base, S4-Q42-50, S4-Q42-50-base, S4-Q42-75, S4-Q42-75-base

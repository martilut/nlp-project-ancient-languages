# H4-REPLAY-Op28 · Three seeds for the extra-update control

REPLAY · AngrySigma/AngrySigma · 28 December 2026 UTC · exploratory · six fits complete · reader review open

**Length-matched Meyer replay scored higher than the synthetic letters at each seed.** Letters minus matched replay was -0.49 [-1.39, +0.52] at seed 42, -1.34 [-2.14, -0.81] at seed 7 and -0.70 [-1.94, +1.61] at seed 123. Control choice matters. Unmatched replay won the comparison against matched replay at seed 123. Three optimizer seeds share the same 98 passages, training pool and development reference.

## What the extra phase measures

[H4](../H4-Op26/report.md) supplied the retained seed 42 full, synthetic-letter and replay outputs. The paired seed 7 and 123 Meyer-only runs are [S2](../S2-Op26/report.md). Historical prediction digests, fit digests and scores were checked before the six fresh fits. The primary contrast is synthetic correspondence minus length-matched Meyer replay at each seed. No seed 42 random run was in the frozen plan.

We validated the 559 synthetic training pairs, reconstructed the 121-pair Hungarian assignment with dummy columns and reproduced the IDs, cardinalities and digest of each preselected random replay set. AdamW sees one pair per update at 1e-5 with unit norm clipping in full FP32. Each condition starts again from identical Helsinki-NLP stock. One shuffled pass over 121 then one pass over all 484 Meyer pairs. Recreate AdamW and reset the training seed at each boundary. No checkpoint reuse. The archived token lengths rejoin all 605 steps, and the six new fits have 3,630 finite loss and norm records. Main-phase order matches across all three arms per seed. All 98 greedy outputs per arm use a cap of 896 tokens and count toward single-reference scoring.

## Scores and uncertainty

| Condition | chrF | chrF++ | BLEU | Capped | Empty | Repeat 8 | Short | Low support rows | Flagged clauses |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| opus-letters | 48.48 | 47.23 | 21.16 | 1 | 0 | 11 | 0 | 10 | 16 |
| opus-replay | 48.97 | 47.65 | 22.64 | 3 | 0 | 7 | 0 | 7 | 14 |
| opus-100 | 46.41 | 45.08 | 19.61 | 5 | 0 | 14 | 0 | 13 | 25 |
| letters7 | 48.15 | 47.01 | 21.05 | 0 | 0 | 5 | 1 | 8 | 17 |
| replay7 | 49.49 | 48.28 | 22.59 | 1 | 0 | 5 | 0 | 8 | 10 |
| random7 | 48.27 | 47.23 | 22.13 | 1 | 0 | 7 | 1 | 10 | 13 |
| opus-s7 | 47.26 | 46.08 | 21.23 | 2 | 0 | 7 | 2 | 9 | 20 |
| letters123 | 48.44 | 46.98 | 21.48 | 2 | 0 | 14 | 0 | 7 | 19 |
| replay123 | 49.14 | 47.72 | 22.75 | 4 | 0 | 12 | 0 | 11 | 22 |
| random123 | 49.48 | 48.08 | 22.89 | 2 | 0 | 14 | 0 | 11 | 17 |
| opus-s123 | 47.96 | 46.51 | 21.04 | 1 | 0 | 12 | 0 | 12 | 26 |

| Contrast | Δ chrF | 95% chapter interval | Leave-one range |
|---|---:|---:|---:|
| opus-letters minus opus-replay | -0.49 | [-1.39, +0.52] | [-0.87, -0.16] |
| letters7 minus replay7 | -1.34 | [-2.14, -0.81] | [-1.62, -1.17] |
| letters123 minus replay123 | -0.70 | [-1.94, +1.61] | [-1.68, -0.14] |

The following table covers the extra-update controls, both no-extra baselines and the chapter-paired intervals including all ancillary contrasts.

| Contrast | Δ chrF | 95% chapter interval | Leave-one range |
|---|---:|---:|---:|
| opus-letters minus opus-100 | +2.08 | [+0.88, +2.80] | [+1.77, +2.52] |
| opus-replay minus opus-100 | +2.56 | [+1.13, +3.76] | [+2.01, +2.87] |
| letters7 minus random7 | -0.12 | [-1.38, +1.63] | [-0.93, +0.40] |
| letters7 minus opus-s7 | +0.89 | [-0.71, +2.55] | [-0.06, +1.21] |
| replay7 minus random7 | +1.23 | [+0.21, +3.11] | [+0.40, +1.70] |
| replay7 minus opus-s7 | +2.23 | [+1.13, +3.46] | [+1.56, +2.53] |
| random7 minus opus-s7 | +1.01 | [-1.74, +2.95] | [+0.14, +2.14] |
| letters123 minus random123 | -1.04 | [-3.34, +1.38] | [-2.03, +0.05] |
| letters123 minus opus-s123 | +0.48 | [+0.33, +0.65] | [+0.41, +0.51] |
| replay123 minus random123 | -0.34 | [-2.00, +0.89] | [-1.02, +0.41] |
| replay123 minus opus-s123 | +1.18 | [-1.21, +2.47] | [+0.65, +2.19] |
| random123 minus opus-s123 | +1.52 | [-0.97, +3.90] | [+0.42, +2.54] |

A supplementary mean across these three fixed seed differences was -0.84 [-1.29, -0.22]. Source Minus 8 leaves 89 rows and gives -1.09 [-1.34, -0.81]. The same chapter draws are used across seeds. Resampling chapters cannot estimate the population variance of training seeds. Individual reference-match uncertainty spans zero for seeds 42 and 123. Selection, pretraining, synthetic quality and overlap all affect interpretation.

| Comparison without eight-word train overlap | Δ chrF | 95% interval | Chapter deletion range |
|---|---:|---:|---:|
| opus-letters minus opus-replay | -0.43 | [-1.42, +0.58] | [-0.82, -0.08] |
| letters7 minus replay7 | -1.35 | [-2.22, -0.73] | [-1.67, -1.16] |
| letters123 minus replay123 | -1.48 | [-1.95, -0.60] | [-1.68, -1.20] |

## Exposure and balance

| Auxiliary phase | Source tokens | Target tokens | Median source | Median target | Shared with matched | German dev rows sharing 8 | English dev rows sharing 8 |
|---|---:|---:|---:|---:|---:|---:|---:|
| replay | 40670 | 29269 | 313.0 | 236.0 | 121 | 7 | 46 |
| letters | 41278 | 28281 | 326.0 | 222.0 | 0 | 0 | 0 |
| random7 | 26977 | 20439 | 179.0 | 136.0 | 25 | 3 | 32 |
| random123 | 31467 | 23794 | 212.0 | 155.0 | 35 | 2 | 29 |

The matched rows repeat Meyer training passages. The two fixed random sets share 34 rows with each other. Matching uses the sum of absolute source and target OPUS token differences between corresponding pairs. Median absolute gaps were 3 and 5, with maxima 38 and 41 subwords. Source and target margins still differ. The aggregate overlap counts use casefolded contiguous eight-word spans. The frozen selection used only authorized training examples. The synthetic rows contributed zero whole-row matches on either side of development. Extra updates, domain, review quality and overlap are confounded. Length and update matching leave different opportunities for contextual reuse. See [training balance](balance.json).

| Auxiliary phase | Rows | Source tokens | Target tokens | Total updates | Fit seconds | Generation seconds |
|---|---:|---:|---:|---:|---:|---:|
| letters7 | 121 | 41278 | 28281 | 605 | 13.26 | 35.74 |
| replay7 | 121 | 40670 | 29269 | 605 | 13.22 | 36.48 |
| random7 | 121 | 26977 | 20439 | 605 | 13.43 | 36.64 |
| letters123 | 121 | 41278 | 28281 | 605 | 13.23 | 42.33 |
| replay123 | 121 | 40670 | 29269 | 605 | 13.13 | 43.42 |
| random123 | 121 | 31467 | 23794 | 605 | 13.24 | 43.88 |

## Technical screens and remaining review

| Seed | Side | Edge | Action |
|---|---:|---:|---:|
| 42 | 3 | 8 | 6 |
| 7 | 2 | 6 | 10 |
| 123 | 3 | 7 | 8 |

The table counts changes to passage-level side, edge and action cue sets within each synthetic versus matched pair. Lexical differences can be paraphrases and matching terms can have the wrong agent. Repetition means a repeated eight-word sequence. A short output has fewer than 40% of the source word count. Reference clause screens count weak local word support among candidate clauses. Rates are triage and need independent readers. The coordinator holds 98 masked pairs at each seed with actor, direction, edge, target, action, omissions and repetition fields. Human ratings are open. Action-level improvement and a synthetic benefit over exposure-matched in-domain training remain unverified.

Bullinger Digital, University of Zurich, synthetic English from unreviewed GPT-4o used in training only. [Source provenance and limits](../../../data/expanded.md). TEI under CC BY-NC-ND 3.0 CH, separate translation restrictions apply. Private noncommercial replication only. Retain the processed letters and derived models privately. The comparison uses the same archived assignment and the two frozen random controls.


## Coverage and language screens

Every arm returned 98 of 98. [Repository triage](../../../evaluation/failure_detection.py) flags a possible language mismatch when German function words meet its frequency threshold. A repeated four-word sequence must occur at least four times for this separate screen. Some passages trigger several checks. All flagged rows are retained. The [counts](triage.json) guide reading. The blind sheets have zero submitted ratings.

| Arm | Any alert | Possible German | Source copy | Repeat 4× | Long | Short | Empty |
|---|---:|---:|---:|---:|---:|---:|---:|
| letters123 | 11 | 0 | 0 | 11 | 1 | 0 | 0 |
| letters7 | 5 | 0 | 0 | 5 | 0 | 1 | 0 |
| opus-100 | 10 | 0 | 0 | 10 | 4 | 0 | 0 |
| opus-letters | 7 | 0 | 0 | 7 | 0 | 0 | 0 |
| opus-replay | 7 | 0 | 0 | 7 | 0 | 0 | 0 |
| opus-s123 | 8 | 0 | 0 | 8 | 1 | 0 | 0 |
| opus-s7 | 5 | 0 | 0 | 5 | 1 | 2 | 0 |
| random123 | 11 | 0 | 0 | 11 | 2 | 0 | 0 |
| random7 | 7 | 0 | 0 | 6 | 1 | 1 | 0 |
| replay123 | 8 | 0 | 0 | 8 | 2 | 0 | 0 |
| replay7 | 5 | 0 | 0 | 5 | 0 | 0 | 0 |

The historical seed-42 development controls keep their original full-passage decoding. German overlap removed nine rows. English eight-word training overlap affected 46 development rows. The [overlap audit](overlap.json) was run after decoding. The auxiliary overlap columns count development passages with any shared span. The auxiliary matched and synthetic sets were fixed before this comparison. Random replay uses fewer tokens than either, and shares 25 and 35 passages with matched replay at seeds 7 and 123. No synthetic eight-word span occurred on the corresponding development side in either language. The nine-row German sensitivity comes from the main Meyer fit. The English overlap panel is post hoc. Letters and random replay had the same update count, yet random replay scored higher in both new trials. The observed domain advantage could reflect familiarity with the register or repeated instructions. Exact sides, edges and actions still need reading.

## Reproduction and limits

The operator checked 484 training rows and 98 development sources. Training and development IDs are disjoint. The owner retains blind reader sheets under restricted access. The primary metric is corpus chrF on this development panel. Each H100 arm used a fresh process. Peak memory where instrumented appears under training in metrics. The scheduler limit was 3,500 seconds, the shared worker limit 3,000 seconds and the packed phase limit 1,200 seconds. There were zero model retries and no paid quota additions. The frozen plan dates to December 27. The hardware extension used German-only development inputs and archived CPU evidence. The fixed eight-word source sensitivity excludes nine rows. Leave-one intervals in the tables are ranges across chapter deletions. The frozen plan preceded these hardware extensions. The task owner authorized the private GPU replication on 28 December. Its hardware and restricted data projection differ from the CPU pilot. [Model snapshots](identity.json) include tokenizer hashes. Per-condition times and complete failure counts appear in the accompanying aggregates. Zero failed arms and zero missing predictions.

All conditions cover the 98 unique Meyer development passages in seven chapters. Corpus chrF uses SacreBLEU 2.5.1 default character orders, beta 2, mixed case and excluded spaces. chrF++ adds two word orders. BLEU uses 13a. Paired 95% percentile intervals resample all seven chapters jointly for both systems, 10,000 draws at seed 42. A leave-one range spans the seven chapter deletions. The small panel, prior development exposure and one reference limit generalization. Chapter uncertainty conditions on trained models. A metric gain can coexist with technical errors.

[Metrics](metrics.json), [model and input digests](identity.json), [scheduler receipt](runtime.json), [recipe](REPLAY.md) and [checksums](SHA256SUMS). All new trials used one H100 at scheduler weight 1. The shared job took 17.054 GPU minutes including setup and return. The REPLAY condition loops used 6.316 H100 minutes. The receipt is shared by the two specialist reports. Charge the allocation once. One operation with no retries, at existing quota. CPU generation and archived conditions have separate costs. All predictions, errors and flags contribute to scores. Flags call for inspection. Human readers have pending sheets. The task owner coordinates controlled access to the private evidence.

Development uses Rebecca L. R. Garber's translation in HEMA Bookshelf 2023, Michael Chidester transcription of Joachim Meyer 1570 from Wiktenauer revision 168318 as recorded in the [data card](../../../data/phase1.md). CC BY 4.0, text columns only. Only licensed development and training material was processed. The final split remains sealed. The model revisions, scoring inputs and protocol hashes appear in the manifests. Attribution applies to the selected Meyer text. Model use depends on each source license.

## Resource ledger

All arm-level FP32 times below are minutes. GPU minutes include process initialization and saving. The reused CPU result uses its original passage-generation timer. The older comparators are charged to the linked reports. Each job retained failures and ended after the last ordered condition. The scheduler released one device after 0.284 GPU hours. No quota purchase. Per-process timers exclude the shared environment and packaging.

| Registry ID | Hardware | Scored | Minutes | Failures |
|---|---:|---:|---:|---:|
| H4-REPLAY-Op28-letters7 | 1 H100 80 GB | 98/98 | 0.98 | 0 |
| H4-REPLAY-Op28-replay7 | 1 H100 80 GB | 98/98 | 1.00 | 0 |
| H4-REPLAY-Op28-random7 | 1 H100 80 GB | 98/98 | 1.00 | 0 |
| H4-REPLAY-Op28-letters123 | 1 H100 80 GB | 98/98 | 1.10 | 0 |
| H4-REPLAY-Op28-replay123 | 1 H100 80 GB | 98/98 | 1.11 | 0 |
| H4-REPLAY-Op28-random123 | 1 H100 80 GB | 98/98 | 1.12 | 0 |

## Review

AI-assisted report prepared for the owner. Human fencing assessment and independent code and result review are pending. All comparisons are secondary. Each new condition ran once under a fixed stopping rule.

Board conditions: H4-REPLAY-Op28-letters7, H4-REPLAY-Op28-replay7, H4-REPLAY-Op28-random7, H4-REPLAY-Op28-letters123, H4-REPLAY-Op28-replay123, H4-REPLAY-Op28-random123

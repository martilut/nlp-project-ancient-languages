# LIMITS-Op28 · Can sentence packing change which system wins?

LIMITS · AngrySigma/AngrySigma · 28 December 2026 UTC · exploratory · model passes complete · reader review open

**Packing lifted all four systems on the same 23 long passages. Point estimates retained the same order.** After packing the adapted difference was -0.81 [-2.11, +1.15] chrF for NLLB relative to OPUS, compared with -0.47 [-1.90, +0.99] under whole-passage decoding. The intervals include a reversal. Both families gained on this reference and the evidence for a strict winner is weak.

## Comparison fixed before these three decodes

The study asks whether a shared generation allowance determines the order. The archived [OPUS reference](../H4-Op26/report.md) and [NLLB comparison](../F2-Op26/report.md) retained the original greedy whole-passage decode with an 896-token ceiling. We checked all four reference prediction digests and recovered their chrF values. For standard OPUS use the stock whole-passage outputs and the archived 100% fit. For standard NLLB use the direct and final LoRA predictions. A model sees only the source. OPUS uses extended 2,048 positions. NLLB uses German to English language codes and a verified sinusoid prefix with the archived adapter for the full training condition. The worker received German development inputs. References entered scoring locally.

The plan packs consecutive sentences greedily up to 160 whitespace words, splitting only on whitespace after a period, exclamation mark or question mark. Each oversize sentence stays intact. The four planned packed passes use greedy no-sampling single-beam decoding with at most 896 tokens per segment. The join inserts one space. We reused the December 27 CPU adapted OPUS output on all 98 passages. OPUS base, NLLB base and the fitted NLLB used the private GPU. Archived whole-passage controls used H100s. All OPUS and NLLB arms are FP32. Platform and kernel differences can change greedy ties even with the same input.

## What changed

98 inputs produced 126 segments. All 75 unchanged sources yielded identical English within each model. All 23 resegmented sources changed for every model. The same 98 sources and seven chapters remained eligible. Group counts below are computed before generation from German only. The 13 intact segments over budget are retained. The longest source segment used 799 OPUS and 773 NLLB tokens. All source tokens fit within 2,048 positions. Each extra segment adds an independent allowance and discards preceding decoder context. Boundary effects, positional shifts, whitespace and extra budget jointly change the outputs. The four passes exhausted the stop rule.

| Condition | chrF | chrF++ | BLEU | Capped | Empty | Repeat 8 | Short | Low support rows | Flagged clauses |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| opus-control | 27.37 | 25.53 | 3.69 | 11 | 0 | 21 | 0 | 24 | 134 |
| opus-100 | 46.41 | 45.08 | 19.61 | 5 | 0 | 14 | 0 | 13 | 25 |
| nllb-control | 31.58 | 29.53 | 4.44 | 12 | 0 | 36 | 0 | 24 | 37 |
| nllb-100 | 45.94 | 44.35 | 17.00 | 7 | 0 | 29 | 0 | 12 | 24 |
| opus-control-new | 30.45 | 28.55 | 4.90 | 8 | 0 | 18 | 0 | 19 | 70 |
| opus-100-new | 50.50 | 49.03 | 22.30 | 3 | 0 | 7 | 0 | 10 | 16 |
| nllb-control-new | 33.04 | 31.05 | 5.30 | 7 | 0 | 31 | 0 | 19 | 26 |
| nllb-100-new | 49.69 | 48.14 | 20.84 | 1 | 0 | 23 | 0 | 7 | 7 |

| Contrast | Δ chrF | 95% chapter interval | Leave-one range |
|---|---:|---:|---:|
| opus-control-new minus opus-control | +3.08 | [+1.05, +7.27] | [+2.20, +4.01] |
| opus-100-new minus opus-100 | +4.09 | [+1.71, +8.20] | [+3.09, +4.99] |
| nllb-control-new minus nllb-control | +1.46 | [+0.38, +3.29] | [+0.87, +1.76] |
| nllb-100-new minus nllb-100 | +3.75 | [+1.63, +7.74] | [+2.95, +4.55] |
| nllb-control minus opus-control | +4.21 | [+2.01, +5.84] | [+3.63, +4.94] |
| nllb-100 minus opus-100 | -0.47 | [-1.90, +0.99] | [-0.95, +0.01] |
| nllb-control-new minus opus-control-new | +2.59 | [-1.14, +4.49] | [+1.50, +3.28] |
| nllb-100-new minus opus-100-new | -0.81 | [-2.11, +1.15] | [-1.65, -0.03] |

## Truncation and content checks

| Arm | Changed of 75 unchanged | Edited among 98 | Retained caps | Removed caps | New caps | Capped parts | Support before → after | Limit hits in sample before → after |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| opus-control | 0 | 23 | 6 | 5 | 2 | 8 | 134 → 70 | 1 → 0 |
| opus-100 | 0 | 23 | 2 | 3 | 1 | 3 | 25 → 16 | 0 → 0 |
| nllb-control | 0 | 23 | 5 | 7 | 2 | 7 | 37 → 26 | 1 → 2 |
| nllb-100 | 0 | 23 | 1 | 6 | 0 | 1 | 24 → 7 | 1 → 0 |

A passage hits a limit if any decoded part has length at least 896, including a terminal token at that boundary. Each input keeps its original scoring weight. The packed pipeline returned all 126 parts per system with zero empty parts. There were no dropped, fabricated or retried rows. Duplicate counts use a repeated normalized eight-word window. Short means fewer than 40% of the source token count. The low-support test splits the single English reference and candidate at punctuation and semicolons. It flags a reference unit with at least eight words when coverage of its distinct words by any one candidate unit is under 25%. A paraphrase, a changed boundary or a valid merge can trigger this rule. Suspect omissions, repeated instructions and changes of actor, edge, direction and target need expert judgment. See [cue changes](screens.json) for passage-level counts of changes in actor, edge, direction and strike term sets.

## Where the paired change appears

| Condition | Group | n | Chapters | Before | Packed | Paired difference and 95% interval | Cap rows |
|---|---:|---:|---:|---:|---:|---:|---:|
| opus-control | Minus 8 | 89 | 7 | 26.89 | 30.21 | +3.32 [+1.14, +7.72] | 11 → 8 |
| opus-control | Segmented | 23 | 5 | 21.01 | 27.41 | +6.40 [+2.38, +14.75] | 10 → 7 |
| opus-control | Unsplit | 75 | 7 | 33.17 | 33.17 | +0.00 [+0.00, +0.00] | 1 → 1 |
| opus-control | Neither capped | 85 | 7 | 33.94 | 34.70 | +0.77 [+0.23, +1.51] | 0 → 0 |
| opus-control | Original uncapped | 87 | 7 | 33.53 | 33.59 | +0.07 [-0.99, +1.09] | 0 → 2 |
| opus-control | ≤80 words | 33 | 7 | 33.02 | 33.02 | +0.00 [+0.00, +0.00] | 0 → 0 |
| opus-control | 81–160 | 42 | 5 | 33.22 | 33.22 | +0.00 [+0.00, +0.00] | 1 → 1 |
| opus-control | >160 | 23 | 5 | 21.01 | 27.41 | +6.40 [+2.38, +14.75] | 10 → 7 |
| opus-100 | Minus 8 | 89 | 7 | 45.30 | 49.74 | +4.43 [+1.91, +8.63] | 5 → 3 |
| opus-100 | Segmented | 23 | 5 | 40.77 | 49.86 | +9.09 [+5.93, +15.11] | 3 → 1 |
| opus-100 | Unsplit | 75 | 7 | 51.02 | 51.02 | +0.00 [+0.00, +0.00] | 2 → 2 |
| opus-100 | Neither capped | 92 | 7 | 49.38 | 52.87 | +3.49 [+1.06, +8.18] | 0 → 0 |
| opus-100 | Original uncapped | 93 | 7 | 49.14 | 52.46 | +3.32 [+0.99, +8.07] | 0 → 1 |
| opus-100 | ≤80 words | 33 | 7 | 48.69 | 48.69 | +0.00 [+0.00, +0.00] | 0 → 0 |
| opus-100 | 81–160 | 42 | 5 | 51.90 | 51.90 | +0.00 [+0.00, +0.00] | 2 → 2 |
| opus-100 | >160 | 23 | 5 | 40.77 | 49.86 | +9.09 [+5.93, +15.11] | 3 → 1 |
| nllb-control | Minus 8 | 89 | 7 | 31.26 | 32.84 | +1.58 [+0.41, +3.47] | 12 → 7 |
| nllb-control | Segmented | 23 | 5 | 29.00 | 32.05 | +3.06 [+0.93, +6.83] | 12 → 7 |
| nllb-control | Unsplit | 75 | 7 | 33.92 | 33.92 | +0.00 [+0.00, +0.00] | 0 → 0 |
| nllb-control | Neither capped | 84 | 7 | 33.77 | 34.68 | +0.91 [+0.32, +2.05] | 0 → 0 |
| nllb-control | Original uncapped | 86 | 7 | 33.92 | 34.35 | +0.43 [-0.30, +1.64] | 0 → 2 |
| nllb-control | ≤80 words | 33 | 7 | 30.91 | 30.91 | +0.00 [+0.00, +0.00] | 0 → 0 |
| nllb-control | 81–160 | 42 | 5 | 35.13 | 35.13 | +0.00 [+0.00, +0.00] | 0 → 0 |
| nllb-control | >160 | 23 | 5 | 29.00 | 32.05 | +3.06 [+0.93, +6.83] | 12 → 7 |
| nllb-100 | Minus 8 | 89 | 7 | 44.95 | 48.99 | +4.04 [+1.78, +8.24] | 7 → 1 |
| nllb-100 | Segmented | 23 | 5 | 39.58 | 47.38 | +7.80 [+4.11, +14.68] | 7 → 1 |
| nllb-100 | Unsplit | 75 | 7 | 51.68 | 51.68 | +0.00 [+0.00, +0.00] | 0 → 0 |
| nllb-100 | Neither capped | 91 | 7 | 49.87 | 50.98 | +1.12 [+0.23, +2.41] | 0 → 0 |
| nllb-100 | Original uncapped | 91 | 7 | 49.87 | 50.98 | +1.12 [+0.23, +2.41] | 0 → 0 |
| nllb-100 | ≤80 words | 33 | 7 | 48.22 | 48.22 | +0.00 [+0.00, +0.00] | 0 → 0 |
| nllb-100 | 81–160 | 42 | 5 | 53.02 | 53.02 | +0.00 [+0.00, +0.00] | 0 → 0 |
| nllb-100 | >160 | 23 | 5 | 39.58 | 47.38 | +7.80 [+4.11, +14.68] | 7 → 1 |

The uncapped subset is an outcome-conditioned diagnostic. Removing capped outputs from both systems changes sample size by condition. Use the full rows and their failures to compare systems. The fixed Minus 8 sensitivity removes every development source sharing a casefolded eight-word German span with training, leaving 89. Corpus chrF deltas combine n-gram counts across passages, so length-group deltas do not average to the full result.

## Reader queue

Four preselected source hashes per stratum give 12 passages and four model pairs per passage. All four models changed the same four sampled long inputs. This leaves 16 pairs with changed output and 32 identity checks. Two private reader orders contain every pair, with anonymous variants, blank action records, changed spans and fields for dropped clauses. The coordinator retains the key. Until experts resolve those fields, changed action accuracy and technical omission counts are unknown. The screens can support sample triage only. A future study could hold a single passage budget constant and manipulate boundary placement separately.

Additional source notices include Helsinki-NLP OPUS-MT de-en and Meta NLLB-200 distilled 600M. NLLB is subject to CC BY-NC 4.0, used for noncommercial research. The private role screen, verbatim output and model evidence stay with the data owner.


## Coverage and language screens

Every arm returned 98 of 98. [Repository triage](../../../evaluation/failure_detection.py) flags a possible language mismatch when German function words meet its frequency threshold. A repeated four-word sequence must occur at least four times for this separate screen. Some passages trigger several checks. All flagged rows are retained. The [counts](triage.json) guide reading. The blind sheets have zero submitted ratings.

| Arm | Any alert | Possible German | Source copy | Repeat 4× | Long | Short | Empty |
|---|---:|---:|---:|---:|---:|---:|---:|
| nllb-100 | 23 | 0 | 0 | 23 | 3 | 0 | 0 |
| nllb-100-new | 18 | 0 | 0 | 18 | 2 | 0 | 0 |
| nllb-control | 33 | 0 | 0 | 33 | 12 | 0 | 0 |
| nllb-control-new | 29 | 0 | 0 | 29 | 8 | 0 | 0 |
| opus-100 | 10 | 0 | 0 | 10 | 4 | 0 | 0 |
| opus-100-new | 6 | 0 | 0 | 6 | 3 | 0 | 0 |
| opus-control | 16 | 0 | 0 | 16 | 9 | 0 | 0 |
| opus-control-new | 16 | 0 | 0 | 16 | 7 | 0 | 0 |

The fixed 48-pair panel has an additional cap audit of 40 pairs over 19 passages. Five pairs occur in both and require separate accounting. The original adapted OPUS hit the ceiling in five passages and the packed arm hit it in three. The original adapted NLLB hit it in seven and the packed arm in one. On the passages originally below the ceiling, adapted gains were +3.32 and +1.12 respectively. This diagnostic still changes the allocation and available context. Each model had 75 unchanged-input checks, with zero drift. Across all four packed conditions the cap counts in the long stratum and all new caps are retained. The capped rows include possible terminal-token boundary cases. A cutoff flag alone cannot establish that a command was lost.

## Reproduction and limits

The operator checked 484 training rows and 98 development sources. Training and development IDs are disjoint. The owner retains blind reader sheets under restricted access. The primary metric is corpus chrF on this development panel. Each H100 arm used a fresh process. Peak memory where instrumented appears under training in metrics. The scheduler limit was 3,500 seconds, the shared worker limit 3,000 seconds and the packed phase limit 1,200 seconds. There were zero model retries and no paid quota additions. The frozen plan dates to December 27. The hardware extension used German-only development inputs and archived CPU evidence. The fixed eight-word source sensitivity excludes nine rows. Leave-one intervals in the tables are ranges across chapter deletions. The frozen plan preceded these hardware extensions. The task owner authorized the private GPU replication on 28 December. Its hardware and restricted data projection differ from the CPU pilot. [Model snapshots](identity.json) include tokenizer hashes. Per-condition times and complete failure counts appear in the accompanying aggregates. Zero failed arms and zero missing predictions.

All conditions cover the 98 unique Meyer development passages in seven chapters. Corpus chrF uses SacreBLEU 2.5.1 default character orders, beta 2, mixed case and excluded spaces. chrF++ adds two word orders. BLEU uses 13a. Paired 95% percentile intervals resample all seven chapters jointly for both systems, 10,000 draws at seed 42. A leave-one range spans the seven chapter deletions. The small panel, prior development exposure and one reference limit generalization. Chapter uncertainty conditions on trained models. A metric gain can coexist with technical errors.

[Metrics](metrics.json), [model and input digests](identity.json), [scheduler receipt](runtime.json), [recipe](REPLAY.md) and [checksums](SHA256SUMS). All new trials used one H100 at scheduler weight 1. The shared job took 17.054 GPU minutes including setup and return. The LIMITS condition loops used 6.233 H100 minutes. The receipt is shared by the two specialist reports. Charge the allocation once. One operation with no retries, at existing quota. CPU generation and archived conditions have separate costs. All predictions, errors and flags contribute to scores. Flags call for inspection. Human readers have pending sheets. The task owner coordinates controlled access to the private evidence.

Development uses Rebecca L. R. Garber's translation in HEMA Bookshelf 2023, Michael Chidester transcription of Joachim Meyer 1570 from Wiktenauer revision 168318 as recorded in the [data card](../../../data/phase1.md). CC BY 4.0, text columns only. Only licensed development and training material was processed. The final split remains sealed. The model revisions, scoring inputs and protocol hashes appear in the manifests. Attribution applies to the selected Meyer text. Model use depends on each source license.

## Resource ledger

All arm-level FP32 times below are minutes. GPU minutes include process initialization and saving. The reused CPU result uses its original passage-generation timer. The older comparators are charged to the linked reports. Each job retained failures and ended after the last ordered condition. The scheduler released one device after 0.284 GPU hours. No quota purchase. Per-process timers exclude the shared environment and packaging.

| Registry ID | Hardware | Scored | Minutes | Failures |
|---|---:|---:|---:|---:|
| LIMITS-Op28-opus-control-new | 1 H100 80 GB | 98/98 | 1.11 | 0 |
| LIMITS-Op28-opus-100-new | CPU, 2 threads | 98/98 | 7.96 | 0 |
| LIMITS-Op28-nllb-control-new | 1 H100 80 GB | 98/98 | 1.94 | 0 |
| LIMITS-Op28-nllb-100-new | 1 H100 80 GB | 98/98 | 3.19 | 0 |

## Review

AI-assisted report prepared for the owner. Human fencing assessment and independent code and result review are pending. All comparisons are secondary. Each new condition ran once under a fixed stopping rule.

Board conditions: LIMITS-Op28-opus-control-new, LIMITS-Op28-opus-100-new, LIMITS-Op28-nllb-control-new, LIMITS-Op28-nllb-100-new

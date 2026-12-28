# TERM-FT-AngrySigma-20261227-01 · Removing a fencing term family from OPUS training

TERM-FT · AngrySigma/AngrySigma · 27 December 2026 UTC · exploratory development study · three arms complete

**The model retained the expected English cue in 6 of 12 cases after family removal and in all 12 after control removal.** Each deletion arm used 442 training passages. A hit means either predeclared English marker was present somewhere in the passage. The exact English markers are high and overhead. In the 86 passages outside the family, the excluded model used a cue in 21 cases and the matched control in 18. Removal reduced cue use specifically on the small target panel. Six eligible cases lost a cue, six kept one and zero gained one. Human review of the described movements remains open.

## Design and eligibility

The earlier CPU feasibility check ended before fitting. [GPU protocol](GPU.md) and [original plan](PLAN.md) fix the separate replication, family choice, matching and stop rules. The design selected Oberhau on training exposure, with development eligibility already known before GPU allocation. Primary outcome is the proportion of source-family passages whose output contains a predefined English cue, restricted to those where the reference contains such a cue. Hits use normalized whole-word rules and count each passage once. [Rules](terms.py) and [matching](design.py) reproduce the selection. The English cues can also describe unrelated actions. Each passage has one reference. The other three family definitions were audited for exposure only.

The source-only panel coincides with the 12 eligible passages in three chapters. Two development spellings were attested in training and one was unseen. All family occurrences in covered training words were deleted by excluding the 42 family passages, removing 53 tokens. The full and matched arms each retain all 42 family passages. The matched arm drops 42 distinct nonfamily passages using the frozen minimum-cost assignment in the same 13 chapters. Both controls share 400 training passages across all 23 chapters. The full model uses 484 passages. Anchor contrasts include 42 more updates. The exclusion arm had zero diagnostic substring alarms and zero matching family tokens. Compounds and related actions can survive this screen.

The chapter distribution is identical in the two deletion arms. The two deletion sets matched English cue presence for 36 of 42 pairs. Their cue counts matched exactly in 20 pairs. The standardized gap in English cue count was 0.574, compared with −0.059 in source length and −0.049 in target length. This imbalance leaves broader English exposure as an alternative explanation. Family removal deletes 74 cue occurrences and control removal deletes 51. The resulting models see 104 and 110 cue-bearing rows and 163 and 186 total cues respectively. The family arm deletes 6,842 source words and 7,373 target words, against 7,078 and 7,582 for matched removal. The remaining training sets both include 434 passages with other technical families. The largest residual shift among other families is 11 passages. Identical sets of chapter counts and similar lengths still leave differences in wording, action, exposure, order and dropout. [Balance details](balance.json) and [all aggregate results](aggregate.json).

## Development results on all 98 passages

| Training | Cue hits | Cues elsewhere | chrF | chrF++ | BLEU | Empty | Capped |
|---|---:|---:|---:|---:|---:|---:|---:|
| All training | 12/12 | 23/86 | 46.406 | 45.081 | 19.610 | 0 | 5 |
| Family removed | 6/12 | 21/86 | 46.266 | 44.914 | 19.230 | 0 | 1 |
| Control removed | 12/12 | 18/86 | 46.781 | 45.627 | 19.807 | 0 | 0 |

| Paired comparison | Cue difference | Cue 95% | Cue leave-one range | Δ chrF | chrF 95% | chrF leave-one range |
|---|---:|---:|---:|---:|---:|---:|
| excluded minus full | -0.500 | -0.750 to +0.000 | -0.667 to -0.375 | -0.140 | -2.757 to +1.461 | -0.749 to +0.617 |
| excluded minus matched | -0.500 | -0.750 to +0.000 | -0.667 to -0.375 | -0.515 | -2.201 to +0.375 | -0.748 to -0.0000391 |
| matched minus full | +0.000 | +0.000 to +0.000 | +0.000 to +0.000 | +0.375 | -1.012 to +1.610 | -0.182 to +0.634 |

The nonfamily cue rates were 24.4% after family removal and 20.9% after matched removal. A post hoc paired seven-chapter interval for the +3.49-point difference spans 0 to +8.99 points. After overlap removal the difference was +2.60 points [0, +7.55]. The design set no equivalence margin for the other passages. See [context rates](context.json). The primary difference was −50 percentage points. The paired chapter percentile interval reached zero. Sampling seven chapters with replacement at seed 42 gave 9,806 defined ratios and 194 draws with no eligible cases. The interval based on all 807,159 defined ordered chapter samples also spans −75 to 0 points, with 16,384 undefined. Leaving out one chapter at a time kept the direction but sometimes removed much of the corpus effect. The primary metric has just three supporting chapters with 3, 4 and 5 eligible cases. Bootstrap intervals describe variation among these chapters. Training seeds and translators were each fixed.

Both equal-size controls completed the 12 target generations below the cap. The full model reached the limit on two target cases, both counted. [Cap audit](target_caps.json) indexes counts by a pair of bits, cue first and cap second. All systems returned 98 predictions in development order. Each produced one cue in the 52 rows without a reference cue. English cue presence outside the source family includes legitimate uses. The automatic screen flagged 10, 4 and 7 passages in table order. All repetitions, empty strings and capped rows count toward scores. There were zero execution failures. [Counts](extra.json) include overlapping flags via the score file. Manual examination remains private and pending.

## Fixed overlap sensitivity on 89 passages

Remove nine passages sharing a normalized contiguous eight-word German sequence with any of the original 484 training sources. The same nine are dropped in all arms. All 12 eligible cases survive. This sensitivity leaves the technical proxy result intact.

| Training | Cue hits | Cues elsewhere | chrF | chrF++ | BLEU | Empty | Capped |
|---|---:|---:|---:|---:|---:|---:|---:|
| All training | 12/12 | 20/77 | 45.304 | 43.994 | 18.464 | 0 | 5 |
| Family removed | 6/12 | 19/77 | 45.152 | 43.797 | 18.129 | 0 | 1 |
| Control removed | 12/12 | 17/77 | 45.711 | 44.569 | 18.803 | 0 | 0 |

| Paired comparison | Cue difference | Cue 95% | Cue leave-one range | Δ chrF | chrF 95% | chrF leave-one range |
|---|---:|---:|---:|---:|---:|---:|
| excluded minus full | -0.500 | -0.750 to +0.000 | -0.667 to -0.375 | -0.152 | -2.860 to +1.482 | -0.677 to +0.666 |
| excluded minus matched | -0.500 | -0.750 to +0.000 | -0.667 to -0.375 | -0.558 | -2.375 to +0.505 | -0.818 to -0.007 |
| matched minus full | +0.000 | +0.000 to +0.000 | +0.000 to +0.000 | +0.407 | -1.058 to +1.778 | -0.205 to +0.673 |

The result motivates checking the six disagreements for actor, direction, timing and contact. A larger panel across independently selected families and another reference could test whether the same pattern holds for technique meaning. A two-entry cue list, a single development panel and a single seed support a limited inference about wording.

## Reproduction and resources

### Corpus, lexicon and costs

The focal family was chosen from training before development scoring. We count the two cues high and overhead as normalized whole words. Both are common terms outside the family. Counts evaluate lexical agreement with a single translation. A reader must still check which actor delivers the action and what happens to the weapon. In the aggregate file, exposure.cue_support counts distinct cues per training passage. In the matching objective, cue_count includes all occurrences.

The CPU implementation used a device-dependent timing projection and ended at 12,428 projected seconds against a 10,500-second gate before any updates. The separate GPU protocol preserved stock, one epoch, seed, cap and greedy settings. The scheduler ran the three fits in one job at weight 1. GPU time per condition in the registry covers the corresponding loop only. For the shared budget use usage.json. No secondary family received a fit.

See [offline commands](README.md), [stock and split digests](frozen.json), [pre-fit manifest](LOCK), [model environment](environment.txt) and [meter](usage.json). Base Helsinki-NLP/opus-mt-de-en revision 1a922f3b32a8e809e17a47d4b32142d8105924e5, converted locally from pinned stock. Fit full, excluded and matched with independent stock loads, FP32, one example per AdamW update at 1e-5, global clip 1, one epoch, fresh seed 42 and shuffled frozen orders, no prompt or chunking. The 2,048-position extension, shared embeddings and 73,886,208 trainable parameters were verified. Greedy one-beam output limit 896. CUDA 13.0, single H100, weight 1. Scheduler recorded 442.295757 seconds including setup and return. Total measured runner time 239.134 s, peak GPU allocation 3.816 GiB. Three conditions shared this cost. The registry reports per-arm wall time. One scheduler job completed. No retries, new spending or test access.

Meyer 1570, transcription by Michael Chidester, English by Rebecca L. R. Garber, HEMA Bookshelf 2023, [Wiktenauer revision 168318](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318), CC BY 4.0 as described in the [data card](../../../data/phase1.md). Scoring uses only the development split. The held-out split remains sealed. Training and evaluation use the split hashes in frozen.json. Private custodian AngrySigma retains the encrypted-return verification, loss records, design, checkpoints, manifest and predictions for authorized independent review. AI-assisted implementation and analysis. Awaiting independent reviewer, rights and human interpretation checks.

Board conditions: TERM-FT-AngrySigma-20261227-01-full, TERM-FT-AngrySigma-20261227-01-excluded, TERM-FT-AngrySigma-20261227-01-matched

# TERM-ARCHIVE · When does a terminology cue stay in the translation?

Board conditions: study

TERM-ARCHIVE-AngrySigma-20261227-01 · 27 December 2026 UTC · exploratory development study · reported

[Aggregate results](summary.json) · [replay](replay.py) · [tests](test_replay.py) · [input digests](inputs.json) · [provenance](provenance.json)

All three recipes matched more of the reference cues at full budget. Many individual matches disappeared at a larger budget. Qwen matched 297 of 325 reference-positive events at full budget, up from 155. Of 55 events it lost at least once, 41 returned later.

## Full versus base

A unit is a distinct source family within one passage. Across the 98 passages, 27 families yield 426 events. The reference contains the corresponding English cue in 325. Micro recall counts one hit per positive event when any cue from its family occurs anywhere in the output. The other 101 events measure unmatched emissions. They can include valid alternatives. These rules ignore sense, alignment and the number of occurrences.

| Recipe | Hits / 325 across increasing budgets | Gain, pp | Paired 95% chapter interval, pp | Leave-one range, pp | Unmatched base → full / 101 |
|---|---|---:|---|---|---|
| Qwen3-4B | 155 / 198 / 248 / 282 / 290 / 297 | +43.69 | 32.9–51.1 | 39.8–45.9 | 19 → 14 |
| OPUS-MT | 94 / 159 / 194 / 211 / 239 / 255 | +49.54 | 42.3–53.0 | 48.1–51.1 | 21 → 18 |
| NLLB-600M | 98 / 126 / 164 / 180 / 218 / 233 | +41.54 | 33.2–46.7 | 39.8–43.6 | 17 → 14 |
| QDUEL-02 | 207 / 302 | +29.23 | 24.6–33.6 | 28.1–30.4 | 22 → 17 |
| QDUEL-03 | 227 / 299 | +22.15 | 15.2–26.6 | 19.9–23.6 | 22 → 17 |
| QDUEL-04 | 155 / 288 | +40.92 | 31.0–46.6 | 37.9–42.9 | 19 → 22 |

The first three rows use base, 10%, 25%, 50%, 75% and 100%. SHA-256 ordering of seed 42, a colon and decimal ID yields nested prefixes of 48, 121, 242, 363 and 484 pairs. Each fit starts from its own model base. Adjacent changes compare independently fitted data budgets. They cannot trace optimization inside a single fit. QDUEL-01 provides both Qwen endpoints with the S4 partial fits between them. The last three rows compare only matched endpoints. QDUEL-02 adds glossary and weapon context, 03 uses retrieval, and 04 changes loss weighting and gradient accumulation. Its 121 updates differ from QDUEL-01's 484.

## Which gains last?

First records the earliest observed match, including base. Sustained begins at the earliest budget with hits at every remaining size, including full. The last column of each distribution counts events with no qualifying budget. Loss and return counts each event once, even across several reversals.

| Recipe | First by budget, then never | Sustained by budget, then never | Ever lost | Later returned | Adjacent gains | Adjacent losses |
|---|---|---|---:|---:|---|---|
| Qwen3-4B | 155 / 59 / 57 / 34 / 5 / 2 / 13 | 119 / 52 / 60 / 39 / 17 / 10 / 28 | 55 | 41 | 59 / 66 / 47 / 18 / 10 | 16 / 16 / 13 / 10 / 3 |
| OPUS-MT | 94 / 75 / 37 / 24 / 28 / 16 / 51 | 76 / 64 / 33 / 25 / 33 / 24 / 70 | 44 | 27 | 75 / 41 / 29 / 39 / 24 | 10 / 6 / 12 / 11 / 8 |
| NLLB-600M | 98 / 40 / 45 / 22 / 34 / 26 / 60 | 69 / 30 / 39 / 23 / 37 / 35 / 92 | 63 | 38 | 40 / 52 / 33 / 47 / 35 | 12 / 14 / 17 / 9 / 20 |

Qwen's half-to-full net gain was 15 hits. Its last two transitions added 28 and lost 13. Only 119 of the 155 initial matches survived every budget. OPUS ended with the largest recall gain from its own lower starting point, while NLLB lost 20 events on its last transition alone. Different controls, capacities and decoding limits preclude causal comparisons across recipes.

For each family the training exposure triple counts German tokens, containing passages and the subset of those passages with an English cue. For example, the frequent cut family appears in 33 training passages at the smallest budget and 303 at full. Its Qwen hits run 31, 56, 61, 63, 62 and 63. We found no new first hit before exposure. Requiring a training passage that also contained an English cue gave the same result. One development family had zero training occurrences at 10%, so the data give little leverage on acquisition without exposure. Pretraining and prompt context can supply cues. The complete private audit covers all 27 families. The aggregate file displays family breakdowns with at least five positive events, retaining all families in every pooled estimate.

Qwen's recall at 50% was 86.8%. Its additional 4.62 percentage points at full budget had a paired chapter interval of 2.13 to 5.88 points. In QDUEL-02 to 04 the archive contains just two endpoints. Their respective 11, 13 and 9 losses therefore have no subsequent budget at which a recovery could be measured.

## Sensitivity

| Recipe | No shared eight-word span | Uncapped within curve | Uncapped across all arms | Up to 160 words | Longer than 160 |
|---|---|---|---|---|---|
| Qwen3-4B | 144 → 271 / 298 | 151 → 289 / 316 | 106 → 199 / 218 | 94 → 189 / 207 | 61 → 108 / 118 |
| OPUS-MT | 85 → 230 / 298 | 84 → 201 / 232 | 80 → 190 / 218 | 76 → 176 / 207 | 18 → 79 / 118 |
| NLLB-600M | 90 → 211 / 298 | 86 → 190 / 242 | 81 → 176 / 218 | 69 → 167 / 207 | 29 → 66 / 118 |

Cells give base → full hits / eligible positives. Shared spans use contiguous German eight-word windows after NFC, case folding and letter tokenization against all training passages. Length uses whitespace. We kept all 98 passages per arm in primary results, including 67 limit flags across the 28 files and zero blanks. The additional common uncapped check retains 77 passages. Selecting by output length can bias comparisons.

All three full-budget curves improve over their own base in every chapter. The chapters contain 10 to 82 positive events apiece. Both the shared-span exclusion and the uncapped panel retain the direction of all three estimates. The uncapped comparison gives up one third of the original positive events, so the primary analysis retains flagged outputs.

## Relation and style diagnostics

| Recipe | Slot micro F1, % | Raw chrF | Pronoun substitution | Cue removal | Both |
|---|---|---|---|---|---|
| Qwen3-4B | 63.23 → 90.58 | 44.69 → 63.88 | 47.01 → 63.88 | 45.58 → 62.59 | 48.00 → 62.59 |
| OPUS-MT | 30.24 → 73.56 | 27.37 → 46.41 | 29.20 → 46.41 | 28.01 → 45.63 | 29.90 → 45.63 |
| NLLB-600M | 38.68 → 71.01 | 31.58 → 45.94 | 33.65 → 45.94 | 32.27 → 45.11 | 34.39 → 45.11 |
| QDUEL-02 | 69.23 → 90.71 | 43.72 → 63.17 | 45.99 → 63.17 | 43.22 → 61.78 | 45.50 → 61.78 |
| QDUEL-03 | 79.57 → 91.04 | 46.57 → 64.02 | 49.10 → 64.02 | 45.95 → 62.66 | 48.54 → 62.66 |
| QDUEL-04 | 63.23 → 88.97 | 44.69 → 58.98 | 47.01 → 58.98 | 45.58 → 57.60 | 48.00 → 57.60 |

CPU-03 deduplicates lexical tuples within passages and pools counts over development. Predictions on passages without reference tuples contribute to the denominator. The 140 reference tuples come from 61 passages. Qwen's side matches changed from 84 to 85 of 93 while edge matches rose from 4 to 28 of 29. Pronoun substitution on both reference and output raised the base Qwen score but left the full score unchanged. Substantial differences persist after removing cue tokens on both sides. The transformations change string lengths and denominators. Their effects cannot partition the gain into independent causes.

Resample seven whole paired chapters 10,000 times using NumPy default_rng seed 42, multinomial counts and micro ratios after summing. The table shows unadjusted percentile intervals and chapter deletion ranges. The JSON adds full-minus-half and adjacent contrasts, chapter spreads and secondary role deltas with undefined draws counted. The terms include correlated cues in the same passage. Seven chapters, a single budget ordering and a single translator limit inference. Independent fencing readers must still assess technique and acceptable alternative terms.

## Provenance and replay

This study extends the reference cue definition of #50 CPU-06 and the style transformations of CPU-07. It uses #30 CPU-03 slot rules, with #49 supplying saved-arm hashes and independent comparison targets. The full audit also reproduced all ten paired role contrasts in #49, including two omitted zero-denominator draws per contrast. The plan specified three separate full-versus-base contrasts. QDUEL-02 to 04 provide context on alternative prompts and training objectives. The public display threshold, all-arm cap sensitivity, role intervals and chapter spreads are additional summaries.

The evaluation uses Unicode family matching on the source, then single-word English cue sets. The style checks replace masculine singular subject, object and possessive pronouns with neutral forms, remove cue tokens, or apply both in that order. Corpus chrF uses SacreBLEU defaults. Role F1 is twice the matched slot count divided by the combined prediction and reference counts. The JSON further gives rank correlation of sentence chrF with slot F1 on reference-bearing passages.

The comparison uses the frozen 484 Meyer training and 98 development passages. The project data card credits transcription by Michael Chidester, translation by Rebecca L. R. Garber. [Data and rights](../../../data/phase1.md) · [S4](../S4-Op26/report.md) · [training recipes and revisions](../Meyer-Op26/report.md). The held-out split stayed sealed. The project operator holds the restricted evidence for authorized local review. The study excludes development English from prompts and training. Reuse across analyses makes these exploratory estimates dependent.

The patch targets main `f355991b018d5f43a838e28e725399a778a6b57e`. The [revision inventory](provenance.json) pins #30 (`86a8ce391a`, CPU-03), #49 (`ebf6164e09`, the 16-arm relation replay) and #50 (`b4c2e74f89`, CPU-06–12). Compared with the frozen #50 revision `bd77243aac`, only the CPU-10 report and board finding changed. The study implementation and numerical summaries are byte-identical. These are provenance dependencies. Replay uses local definitions and frozen private files so it also runs directly on the pinned main.

Run the commands below from this report directory. Use an authorized private copy of the files identified by [inputs.json](inputs.json). Keep any working results in private storage. Replay is deterministic, checks digests first and stops on drift. A failed replay can restart from the beginning. All replay commands score saved records offline.

The team knew earlier endpoint scores when it froze the 27 December plan. The historical audit reconciled 35 design pins, subset hashes, update counts, token records and loss provenance for 18 fits. The initial audit stopped at serialization. The corrected writer saved the verification record. Fresh scoring matched every frozen trajectory, the 28 role summaries, four style modes and all 16 #49 relation arms. The plan allowed 90 CPU minutes on one thread and required stopping on an input mismatch. The successful provenance stage recorded 14.32 CPU seconds. This diagnostic reuses existing fits and generations at zero incremental model cost.

[QDUEL methods](../QDUEL-01/comparison.md) cover prompts and precision. S4 used one pass with seed 42, LoRA for NLLB and full adaptation for OPUS. The Qwen fits used quantized LoRA and greedy generation. The MT recipes used FP32 and direct greedy decoding. The manifest pins each arm, including shared controls. The 28 manifest entries represent 23 distinct CSV byte streams. Each CSV must carry id, prediction and hit_limit. The replay verifies coverage and subsets, then uses [the frozen rules](rules.py) from CPU-06/07 and CPU-03. The replay environment used Python 3.12, NumPy 2.3.5, SciPy 1.16.3 and SacreBLEU 2.5.1.

```sh
python3 -B -m unittest -v test_replay
python3 -B replay.py "$DATA" "$ARCHIVE" > "$WORK/term.json"
cmp "$WORK/term.json" summary.json
```

DATA contains the two pinned JSONL files. ARCHIVE contains each prediction file under its logical manifest name, including extensionless aliases for the MT arms. WORK is an empty private output directory. In [summary.json](summary.json), interval keys give later minus earlier, with differences in fractions. The None bucket denotes absence. Exposure excludes the control. Unmatched counts concern reference-negative events. The role and chrF summaries use the full 98-passage panel with Garber as the sole English reference. Family screening affects only the displayed breakdowns.

Independent review and integration are pending. The next check is blinded assessment of gains and reversals across distinct families and chapters.

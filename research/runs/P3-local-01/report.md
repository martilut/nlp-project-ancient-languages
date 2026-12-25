# P3-local-01 · Contextual terminology, phrase reuse and metric sensitivity

Board conditions: study

Local coordinator · 26 December 2026 · exploratory development study at 3b654b2, partial pending expert review and QDUEL replication. See [plan](PLAN.md), [aggregates](summary.json), [review procedure](REVIEW.md) and [input hashes](inputs.sha256).

## Does the same spelling have different uses?

In Meyer training, four passages with a single selected *mit Sterck* construction all have an English manner marker (strongly or with strength). None has the blade marker “strong of”. Ten passages with one selected *Sterck* followed by a possessive or article and a blade, sword or edge expression all have the blade marker. One also has a manner marker. Compare training IDs 910 and 1377. This is a post hoc, passage-level contrast. It controls spelling but grammar alone might explain it.

Development gives a harder example. In the five selected blade contexts (1038, 1427, 1428, 1439, 1449), tuned F1 matches the English blade marker in two, compared with zero before tuning. In three *starck* contexts (956, 1251, 1451), it matches “strongly” in all three versus zero. Different spellings confound this second comparison. In 1428, F1 appears to interpret blade strength as an edge, worth checking with a fencer. Alternative valid expressions can miss a marker. These counts do not measure correct senses.

## T1–T5 · Corpus inventory

The 31 hand-specified spelling families match 4,668 tokens in 484 training passages. The same rules match 768 in 98 development passages. Only 16 of those 768 are unseen surface forms after NFC and case folding. Families include common words and broad prefixes. These are candidate occurrences, not 4,668 distinct technical concepts. Some forms and compounds escape detection.

| Family | Training hits | Use |
|---|---:|---|
| Sterck | 155 | Blade part, strength or degree |
| Winden | 94 | Compare descriptions and names of actions |
| Ochs | 36 | Candidate stable guard name |
| Abnehmen | 4 | Sparse in these spellings |
| Indes | 1 | No within-train contrasting pair |

| German sample | Family hits | Word tokens | Hits per thousand |
|---|---:|---:|---:|
| Meyer train | 4,668 | 63,384 | 73.6 |
| Screened ReF | 22,690 | 3,386,191 | 6.7 |
| Augsburg review cells | 90 | 1,028 | 87.5 |
| Kraków review cells | 969 | 10,049 | 96.4 |

This contrast is descriptive. Family selection favors Meyer, and transcription, date, genre and sample sizes differ. Review cells can share material. Neither their English nor their German entered training. Separate discovery ranks 1,026 enriched forms observed at least five times by log likelihood against ReF. Local PMI requires three co-occurrences. Frequent function words remain. Inspect KWIC windows before accepting terms.

The five-iteration IBM Model 1 diagnostic estimates German given English with a null option, then assigns each occurrence its top English token in the passage. Entropy is over those assignments. Ochs has 1.32 bits, Sterck 3.04 and Winden 2.78. Rare unrelated words also attract alignments in long passages. These values prioritize manual checks and cannot establish polysemy or a count of valid translations. See private alignments and passage associations.

## T6–T8 and T10 · Saved prediction replay

All 98 Garber dev IDs, seven chapters, single translator. Inputs and recipes from [Meyer-01](../Meyer-01/report.md). Four existing CSVs, 392 predictions. No empty outputs. OPUS hit limits 11 times before tuning and once after, Qwen zero. Retain all. Low and high halves use nearest German training passage by word trigram Jaccard, split at 0.02126 with 49 each. Copy share counts English five-word windows found anywhere in the 484 training translations. Cue misses count missing reference lexical categories per passage, once per category.

| System | chrF | Low | High | Copy share | Missing cues / 355 |
|---|---:|---:|---:|---:|---:|
| Qwen F1 base | 44.73 | 45.12 | 44.29 | 1.67% | 96 |
| Qwen F1 tuned | 57.73 | 55.65 | 60.08 | 7.36% | 17 |
| OPUS F3 base | 27.37 | 25.45 | 29.58 | 0.36% | 187 |
| OPUS F3 tuned | 47.92 | 44.22 | 52.01 | 6.27% | 38 |
| Garber dev | — | — | — | 11.84% | — |

Qwen gains 10.52 on low and 15.80 on high overlap. OPUS gains 18.77 and 22.43. Leaving out one chapter at a time gives overall gains of 12.27–13.73 for Qwen and 19.13–21.84 for OPUS. These are sensitivity ranges. Length and chapter mix can differ. The result is compatible with gains beyond direct reuse. It cannot exclude memorized templates or pretraining exposure. Even Garber repeats material.

Third-person they/them/their/theirs rise from 0.73% to 4.66% of Qwen tokens and from 0.29% to 4.82% for OPUS, versus 4.44% for Garber. Both tuned outputs lose all he/him/his tokens. This supports stylistic convergence. Cue matching ignores roles, synonyms and order. The private flags need blinded action review.

## T9 · Controlled edits to references

344 paired comparisons across eight categories. For each category, take the first matching expression and compare its change with the first candidate style substitution on the same passage. Measure both against the intact reference. Higher chrF favors the technical edit over the style edit in 60/79 action cases, 30/53 direction cases, 17/20 negation cases and only 9/29 timing cases. Corpus TER ties for all eight categories. For action changes, corpus chrF is 99.21 versus 98.96 and BLEU is 98.70 versus 98.51. All categories appear in summary.json in technical, style order.

These are synthetic edits, with repeated passages across categories. Altered character counts, sentence length and lexical overlap affect scores. A candidate style change can affect meaning and a technical substitution may target a nontechnical use. Verify both before interpreting a preference as a true metric error.

## T11–T17 · Materials ready for review

Generated 30 context pairs, 272 German direction substitutions across 62 dev passages, 98 action templates, 27 spelling-family splits with development coverage, a guarded sense split builder, training-only retrieval for 98 dev queries and 135 cross-text screening records. No gold labels, sense training, new model outputs or cross-author scores yet. See [review instructions](REVIEW.md). Do not train on review pools or open held-out data.

## Reproduction

Python 3.12 and SacreBLEU 2.5.1 with the repository evaluation dependencies. Run from this directory. D is an authorized private data/local directory. Use a fresh output name each time. The coordinator retains private artifacts and checksums. No downloads or text publication. Two full CPU runs took 75 and 76 seconds wall time, about 157 CPU seconds combined, no spend. The second added the post hoc Sterck check and reproduced every original aggregate. No test access.

```bash
D=../../../data/local
python study.py "$D" P3-replay --pair F1="$D/colab02/F1" --pair F3="$D/colab02/F3"
cmp summary.json "$D/P3-replay/summary.json"
python review.py "$D/P3-replay"
python test_study.py
```

QDUEL custodians can use only the frozen train/dev files and original prediction folders. Use exact labels for hash validation. For S4-Q42-10, S4-Q42-25, S4-Q42-50 or S4-Q42-75, copy share always uses the same full Meyer bank, not actual subset exposure.

```bash
python study.py "$D" P3-qduel --predictions-only --pair QDUEL-01="$ROOT/QDUEL-01" --pair QDUEL-03="$ROOT/QDUEL-03"
```

Share only reviewed aggregate summary.json. Do not upload private files.

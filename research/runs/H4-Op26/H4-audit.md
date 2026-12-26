# H4 | Training input and overlap audit

**The 121 selected Bullinger letters have no whole-row match and no eight-word window matching at least seven positions against Meyer train or dev in either language.** Their longest shared English run was six words. Short, recurring English constructions do occur. These observations bound detectable surface reuse on these files. They cannot establish independence of the GPT-4o inputs, pretraining sources or translations.

## Exposure and control

I rebuilt the assignment from the frozen German and English strings, encoding one row at a time with the local Helsinki-NLP/opus-mt-de-en tokenizer (revision 1a922f3b32a8e809e17a47d4b32142d8105924e5). Lengths include tokenizer-added symbols. The objective minimizes summed absolute differences on both sides using 484 Meyer train rows, 559 letters and 363 zero-cost dummy columns. Dev has no role in the objective. The 121 real pairs reproduced the ordered lists, list hashes and totals in the private manifest (SHA-256 `9478135dbed203ecc726436d0575ec849b45c85e4e6cb682f506a412f030df64`). Each side uses unique IDs. Transposing the assignment and adding the corresponding dummy columns recovered the same cost, 1,722, with only 102 identical pairings. Retain the exact manifest to resolve ties.

| Input | Rows | German tokens | English tokens | Maximum DE / EN | Median words DE / EN |
|---|---:|---:|---:|---:|---:|
| Meyer train | 484 | 108,891 | 82,077 | 1,760 / 1,364 | 113.5 / 121 |
| Replay subset | 121 | 40,670 | 29,269 | 830 / 606 | 182 / 193 |
| Letter pool | 559 | 495,324 | 309,765 | 9,400 / 5,938 | 309 / 329 |
| Selected letters | 121 | 41,278 | 28,281 | 844 / 587 | 149 / 166 |
| Meyer dev | 98 | 20,813 | 15,786 | 846 / 661 | 97 / 106 |

Only one pair matched both lengths exactly. Median absolute pair differences were 3 / 5 tokens, maxima 38 / 41 and sums 656 / 1,066. Letters add 608 German tokens (+1.50%) and remove 988 English tokens (−3.38%) relative to replay. Combined auxiliary volume differs by −380 tokens (−0.54%). Both auxiliary sets fit the 2,048-token limit on each side. The pool includes 36 over-limit letters. The original solver checks the selected lengths after assignment.

With the single-row updates in the local trial code, either auxiliary arm schedules 121 updates and then 484 Meyer updates at seed 42. The standard arm schedules only 484. The replay arm sees 121 Meyer rows twice. The optimizer and shuffle seed reset before the Meyer stage. The two auxiliary arms have equal planned update counts and different target volumes, lexical content and compute costs. These are input checks only. Actual completion, loss logs, quality, drift and uncertainty require the experiment report.

## Surface overlap

Each cell under a length threshold counts distinct row pairs with at least one match anywhere within the two rows. Near-8 includes exact matches and permits one substitution. Max J is the largest Jaccard similarity between two sets of contiguous word trigrams. Values are rounded. The pool includes the selected rows.

| Side | Comparison | Pairs scanned | ≥4 | ≥6 | ≥8 | Near-8 | Longest | Max J |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| DE | Pool × train | 270,556 | 24 | 0 | 0 | 0 | 5 | .0077 |
| DE | Pool × dev | 54,782 | 2 | 0 | 0 | 0 | 4 | .0061 |
| DE | Selected × train | 58,564 | 1 | 0 | 0 | 0 | 4 | .0070 |
| DE | Selected × dev | 11,858 | 0 | 0 | 0 | 0 | <4 | .0061 |
| DE | Replay × dev | 11,858 | 1,024 | 95 | 7 | 41 | 10 | .0601 |
| DE | Train × dev | 47,432 | 2,708 | 256 | 11 | 105 | 10 | .1087 |
| EN | Pool × train | 270,556 | 2,948 | 38 | 0 | 1 | 6 | .0206 |
| EN | Pool × dev | 54,782 | 504 | 8 | 0 | 0 | 6 | .0288 |
| EN | Selected × train | 58,564 | 326 | 14 | 0 | 0 | 6 | .0206 |
| EN | Selected × dev | 11,858 | 53 | 3 | 0 | 0 | 6 | .0288 |
| EN | Replay × dev | 11,858 | 3,490 | 778 | 95 | 329 | 11 | .0892 |
| EN | Train × dev | 47,432 | 10,347 | 2,185 | 244 | 923 | 11 | .2042 |

All comparisons had zero normalized whole-row matches and zero runs of 12 or more words. No normalized whole-row repeats occurred within either side of the three input files. Meyer train and dev had disjoint IDs and chapters. The single pool-to-train English near match involved a letter outside the selected set. A private inspection of that window found a common grammatical construction with different main verbs. The three selected-to-dev English six-word matches came from one letter and three dev rows. Shared six-word strings in the pool included conventional references and connective phrases. Short matches alone provide weak evidence of copied content.

The same-sized replay and selected comparisons show substantially greater in-domain formula reuse. For English, 54 of 98 dev rows matched a replay window at seven or more of eight positions, versus zero for selected letters. Rehearsal of recurring language is a potential explanation for differences between arms. No independent sampling or causal isolation of synthetic quality is implied.

The scan applies NFC followed by Unicode casefolding, extracts alphanumeric runs, ignores punctuation and never crosses row boundaries. For eight positions with at most one substitution, at least one four-word half is exact. The scan indexes both possibilities and checks the full window. Trigram Jaccard also captures more diffuse resemblance. Neither measure reliably detects paraphrase, insertions, historical spelling variation, translation-mediated reuse or unseen source material. Thresholds are descriptive. No test access, model inference, network requests or external corpus checks were used.

## Source and selection limits

The 559 local letters have unique German strings and unique IDs. All carry the unreviewed GPT-4o flag, have at least 20 whitespace words per side and a longer-to-shorter word ratio at most 2. Totals match the source card at 230,373 / 244,760 words. The extractor describes matching by letter ID and filtering on German language metadata and sentence tags. The processed rows cannot independently verify those tags, editorial choices, context prompts, sentence alignment or translation accuracy. Embedded other languages, omissions, hallucinations and selection against multilingual correspondence remain plausible. No human translation review was performed here. Keep the synthetic targets confined to the auxiliary training arm.

Length matching selected shorter letters and longer Meyer rows than their pool medians. Replay covers 19 of 23 train chapters and draws 47 Sword, 32 Dusack and 42 Rapier rows. As a post hoc genre check, 114 of 121 selected English letters versus 4 replay rows contained at least one of *god, lord, brother, grace, letter*. Only 1 selected letter versus 117 replay rows contained *sword, strike, cut, guard, thrust, blade*. These exact word indicators are sensitive to spelling and polysemy. Correspondence, register, translation method, source variety and exposure to domain formulas vary together. Neither the full pool nor the selected letters represent a random sample of historical prose.

## Credits and private reproduction

The repository's [Meyer data card](../../../data/phase1.md) credits Joachim Meyer (1570), transcription by Michael Chidester and English translation by Rebecca L. R. Garber, HEMA Bookshelf (2023), [Wiktenauer revision 168318](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318), with CC BY 4.0 indicated for both text columns. The [expanded data card](../../../data/expanded.md) credits Bullinger Digital, University of Zurich, for [letter TEI](https://github.com/bullinger-digital/bullinger-korpus-tei/tree/cc94710da3efa42f0c3e93121e2e8682c221e2be) and [context-assisted GPT-4o English](https://github.com/bullinger-digital/bullinger-translations/tree/2935cf97a322a2ea293ea57f3b640eb3091daba2). The card reports CC BY-NC-ND 3.0 CH for the TEI and unresolved translation reuse terms. These are local attribution records. Permission to release transformed texts, translations or derived model artifacts requires separate review. Keep source material and manifests private.

Copy the audit script to a folder named audit under a private root, alongside data/ with the three train and development files, models/opus/ with the pinned tokenizer, and gpu/ with matched.json and code/inputs.py produced by the [shared recipe](../Meyer-Op26/report.md). From audit/ use an activated offline environment. The script checks exact SHA-256 pins before processing. It reads only the three named corpora, manifest, input code hash and local tokenizer resources. The aggregate JSON includes additional per-side hit counts in the order pair count, first-set rows, second-set rows.

```bash
set -o pipefail
python -B audit_h4.py | cmp audit.json -
```

Verified a byte-identical repeat with Python 3.12.3, Transformers 4.57.6, SentencePiece 0.2.3, Sacremoses 0.2.0, NumPy 2.3.5 and SciPy 1.16.3. No model weights are needed.

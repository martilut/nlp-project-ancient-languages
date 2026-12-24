# Phase 1 · NLP course project · Due 31 December 2026

**Primary objective · [Multi-reference evaluation](../evaluation/multi-reference.md).** Test whether model rankings and adaptation gains hold across independent modern English translations of the same ENHG fencing passages. Preserve Garber-only scores as a separate baseline. A second independent reference is still needed.

**Does spelling normalization improve translation of Meyer’s 1570 fencing treatise into modern English, and do heavily fragmented passages translate less accurately?**

This is a within-author experiment on unseen chapters. It produces the data, retrieval baseline and error analysis needed for the [longer paper](../proposition.md). It cannot demonstrate generalization to other authors.

## Assessment

The supplied rubric allocates 35 points for report (2), repository (3), related work with results (10), dataset and task (10), and method with competitors (10). The own-dataset route adds up to 15. The published same-task, same-dataset route adds up to 25. Treat these as alternatives under the 60-point cap unless the instructor clarifies otherwise. No qualifying prior score was verified on these Meyer passages. For the 60-point route, evaluate historical German spelling normalization separately on HistNorm RIDGES using the published partitions and scoring conventions. Verify the strongest comparable published result and course eligibility before claiming a bonus. Report exact word accuracy and character error rate against identity, a training-set majority dictionary with identity fallback, and our contextual normalizer. Tune on development data only. Benchmark success and translation gains are separate claims.

## Release decision

C6 covers course writing and opens after C2 and A3. It can be completed using development results alone. Leave C5 unclaimed when the test remains sealed. Only include confirmatory findings after an authorized C5 run has passed review.

Use the 98 development IDs for the course pilot. Label H1 and H2 exploratory on this split. If the second independent translation is missing, report Garber-only development diagnostics and leave the multi-reference objective open. If coverage is partial, name the matched subset and report exclusions. Reserve the 118 held-out IDs for Phase 2 confirmation unless a human explicitly authorizes an earlier C5 release after the split, eligible panel, scoring order, metrics, prompts and systems are frozen and verified. Without all prerequisites, keep the test sealed and submit the exploratory report. An early release counts as the single confirmation and cannot be reused as fresh test evidence.

## Hypothesis tests

Use one primary LLM selected on development data with its original tokenizer. Freeze the normalizer, prompt, context window, decoding and metrics before opening the Meyer test translations. Keep each complete passage within budget in both conditions. Document exclusions. Treat retrieval as a separate experiment.

**H1. Automatic spelling normalization improves English translation.** Translate each eligible passage twice, once from the transcription and once from automatic German normalization. Use identical direct prompts without examples. Compare both against the same frozen independent English references on matched IDs. Report each translator separately as a sensitivity check. The primary effect is normalized minus raw corpus chrF on a 0–100 scale. Report passage wins, ties and losses and review changed technical terms, agents and directions for meaning drift. German normalization accuracy alone cannot establish H1.

**H2. More fragmented ENHG passages have larger translation errors.** Reuse the raw H1 outputs. For each passage compute the percentage of source words split into multiple tokens by the translating model, using the [benchmark](tokenization/benchmark.py) letter and combining-mark rules and a leading space per isolated word. Estimate Spearman correlation with 100 minus sentence chrF. A positive value supports the predicted direction. Check sensitivity to source word count, weapon section and proportion of words unseen in Meyer training data using rank regression. Analyze models separately. Compare against blinded expert errors where available. Reference mismatch is an imperfect proxy and correlation cannot establish causation.

For each estimate resample whole independent chapter groups with replacement 10,000 times, preserving passage pairs and recomputing the statistic. Report 95% percentile intervals and group counts. An interval spanning zero is inconclusive. With very few groups report leave-one-group-out sensitivity and treat results as descriptive. Explore whether reductions in fragmentation accompany chrF gains separately from H2.

## Tokenizer study

Use the [pilot](tokenization/README.md#bilingual-pilot) to compare domain German and bilingual training at 16k vocabulary. Reserve pilot training chapters for training and pilot development chapters for development. Check near duplicates across chapters before freezing splits and remove conflicting families from test eligibility. The earlier full-corpus counts are exploratory. Keep the final test out of tokenizer selection. If time is limited, prioritize MR1–MR4, H1 and H2 over retrieval variants and further tokenizer sweeps.

## Experimental protocol

See the [current task board](../PIPELINE.md) for priorities. Retrieval variants are optional for the course.

Step 1 data preparation is recorded in the [data card](../data/phase1.md). Use the [frozen manifest](../data/meyer-splits.csv) for all runs. The RIDGES scoring caveat must be resolved before a published-score claim.
[Expanded Step 1](../data/expanded.md) adds screened ReF, Anselm, synthetic Bullinger letters and four review collections. Use the screened training files for future adaptation. Reserve the unverified review collections for expert alignment.

1. Reconstruct the German and English fields from the [Meyer source](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318) and [inventory script](../data/meyer_inventory.py). The [742-row index](../data/meyer-candidates.csv) contains metadata. Audit ten rows per weapon section. Log omissions, editorial insertions, duplicate German rows 1126–1127 and any split or merged passages. Credit Garber, Chidester and the edition, verify terms and document transformations.
2. Keep eligible material across all three weapons. Keep the frozen 484 train, 98 development and 118 test assignments. Report near-duplicate sensitivity separately. Keep headings and introductory material separate. If the alignment audit fails, restrict to manually verified chapters and document the reduction. Use source-only queries against training examples. Keep all test translations out of prompts and indexes.
3. Run a small multilingual instruction model that fits available hardware. Record version, precision, prompts, generation limits and runtime. Cache outputs by input and configuration. Benchmark direct translation, fixed few-shot examples and standard word BM25 retrieval. Compare against a hybrid that combines character n-gram TF–IDF for spelling variants with a score for shared technical terms in context. Build term lists from training sources only. Choose weights and example count on development data. Match example token budgets and decoding between retrieval systems. Include character-only retrieval to measure the term contribution.
4. Preselect multi-reference corpus chrF as primary, sacreBLEU as secondary. Score identical eligible IDs under the [reference order policy](../evaluation/multi-reference.md#ties-and-reference-order) and retain failures. Report deltas by weapon and length, and uncertainty by chapter where sample size permits. Record public-source memorization risk. Use scores from other papers only in their original context.
5. For a small terminology study, select about 20–30 eligible passages on the authorized split by source text before model scoring. Record term span, acceptable English readings, actor/action, direction or timing where present, and uncertain cases. Have the fencing researcher review blinded outputs if available. If specialist review is unavailable, report only reference-based diagnostics and label qualitative observations as provisional. A single reference can penalize valid paraphrases.
6. Freeze the method before testing. Report wins, ties, losses and concrete errors even if a baseline wins. Claim only the best observed result among tested systems under this protocol.

## Original proposed schedule

For actual progress consult the [live board](https://martilut.github.io/nlp-project-ancient-languages/) and [T4 development results](../research/REVIEW.md). The dates below are planning estimates.

| Date | Deliverable |
|---|---|
| Dec 22 | Confirm scope, bonus interpretation and contributor roles. Establish Git repository and access. Smoke-test extraction and model on development candidates. |
| Dec 23 | Verify RIDGES protocol and baselines. Review existing split manifest and data cards. Create report skeleton and related-work comparison table. |
| Dec 24 | Validate the normalizer and run raw and normalized direct translation on development data. Estimate full inference cost. Define terminology annotations. |
| Dec 25 | Compute H2 features and smoke-test paired scoring. Implement BM25 and character retrieval, check for leakage, inspect retrieved evidence. |
| Dec 26 | Add technical term scoring. Select configuration on development data, freeze metrics, splits and prompts. |
| Dec 27 | Run the development comparison. Only run C5 if the release decision above permits it. Save predictions, configurations and metrics. |
| Dec 28 | Calculate H1 and H2 estimates and intervals. Review anonymized outputs, analyze errors by term and weapon, produce final tables. |
| Dec 29 | Complete English report in the supplied template, compile PDF and finish README. |
| Dec 30 | Reproduce metrics from saved outputs, smoke-test a clean checkout, check repository access and submit PDF plus repository URL in “Решение”. |
| Dec 31 | Buffer for corrections and verification of submission. |

## Report and repository

[Official Overleaf template](https://www.overleaf.com/read/vyqdnhjfjnwh). English is encouraged and Russian allowed. Follow the supplied order.

- Abstract and Introduction including Team and responsibilities.
- Related Work with citations, datasets, directions, metrics and published results. Start from the [adaptation review](../adaptation-review.md) and [Talaga review](../talaga-literature.md).
- Model Description with retrieval scoring, prompt construction and a worked example.
- Dataset with attribution, access, cleaning, annotation, splits and statistics.
- Experiments with Metrics, Experiment Setup and Baselines.
- Results with competitor scores, interpretation and translation examples.
- Conclusion and bibliography.

Deliver a reproducible repository with data acquisition instructions, environment, split IDs, code, prompts, saved predictions where permitted and a command to regenerate the tables. Keep credentials, model weights and uncleared texts out of the public repository. Inspect the PDF and verify the link from a reviewer’s perspective.

## Additional research · Only if time permits

**H5. Does using ReF’s linguistic annotations to train a tokenizer improve ENHG-to-English translation of fencing passages?** This study can wait until Phase 2. Proceed with the scheduled LLM experiments independently.

1. Compare byte-level BPE trained on diplomatic UTF (`tok_dipl`), linguistic UTF (`tok_anno`), linguistic ASCII and a mixture of both UTF layers. Use the same 189 screened [ReF documents](../data/expanded.md), matching vocabulary size and training budget. Inspect punctuation separately from word splits and joins.
2. Compare joint training with English against bilingual continuation of the best ReF variant. Use Meyer training chapters for adaptation and the same raw development passages for evaluation. Measure tokens per word, split-word rate and full-text token counts.
3. If resources allow, test BPE constrained by [CorA](https://aclanthology.org/W14-0612.pdf) annotation boundaries. Evaluate H5 using translation chrF against the diplomatic BPE baseline under matched model adaptation. Compression alone cannot establish H5.

## Phase 2 · Research paper

Preserve the course version and results. Reserve Ringeck, Pseudo-Danzig and general ENHG works for independent evaluation. Add ReF continued pretraining, Meyer supervised tuning and the combined condition. Cross adaptation with retrieval using the same evidence. Expand the expert challenge to distinct term families and competing glosses following Talaga. Test unseen authors and report source attribution and uncertainty. Check venue requirements before publishing any expanded version.

## Parallel training update · 23 December

Reserve F1 and F2 for independent translation training runs alongside N1–N3 normalization and P5/H4 adaptation. Teams choose models, sizes, hardware, software and execution environments. The existing Colab experiment is historical evidence. Use the [shared scoring contract](../evaluation/README.md) to compare runs. Keep the direct H1 and H2 protocol fixed. The [live board](https://martilut.github.io/nlp-project-ancient-languages/) takes precedence over the original schedule for dispatch.

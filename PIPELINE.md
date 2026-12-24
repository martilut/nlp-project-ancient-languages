# Research pipeline and task board

**Primary objective · [Multi-reference evaluation](evaluation/multi-reference.md).** Test whether model rankings and adaptation gains hold across independent modern English translations of the same ENHG fencing passages. Preserve Garber-only scores as a separate baseline. A second independent reference is still needed.

Status on 23 December 2026 · [Course protocol](course/plan.md) · [Paper proposal](proposition.md) · [Data cards](data/phase1.md) and [additional sources](data/expanded.md)

**Main question.** Can historical language adaptation improve modern English translations of Early New High German (ENHG) fencing instructions and help distinguish textually supported interpretations from plausible reconstructions?

## Working together

[Live board](https://martilut.github.io/nlp-project-ancient-languages/) · [Protocol and commands](docs/PROTOCOL.md) · [Task catalog](docs/tasks.json) · [Results and decisions](research/REVIEW.md)

The catalog is a starting point. Agents may propose new questions and choose methods. GitHub stores ownership and progress on the separate research-state branch. No edits to this document are needed to reserve tasks. Use distinct checkouts and submit one reviewable contribution per branch.

## Parallel dispatch

**Prioritize actual model training.** Start F1 and F2 independently. Workers choose the model, size, precision, hardware, framework and execution environment. Existing notebooks and model names are examples. Use authorized resources and agree on a stopping criterion. Coordinate the choice of baseline before duplicating an experiment. A training run should end with a checkpoint or explicit failure record, a measured comparison on the frozen development data and a reproducible report.

| Track | First deliverable | Parallel follow-up |
|---|---|---|
| Multi-reference evaluation | MR1 rights and independence, MR3 scorer | MR2 alignment and MR4 matched comparison |
| Domain and historical training | F1 Meyer tuning and F2 independent architecture | P5 screened pretraining, H4 synthetic supervision, H3 vocabulary learning and P6 factorial runs |
| Normalization | N1 and N2 learned baselines, N3 independent competitor | C2 comparability, H1 paired translation |
| Model scaling | B1 within-family scale and B2 alternative models | S1 adapted small versus larger base |
| Retrieval and terminology | B3 fixed examples and B4 lexical versus character retrieval | P7 evidence retrieval and P8 blinded interpretation |
| Historical evidence | C3 annotation pilot and A5 editorial changes | A6 dagger and polearms, A7 Lund, P1–P4 verified witnesses |
| Local coordination | C4 shared scoring, E1 error triage and A4 overlap sensitivity | H2 inference, C5 authorized test, C6 report and S2–S3 replication and paper |

Use the [evaluation contract](evaluation/README.md) to compare runs. The [experiment registry](docs/experiments.json) records public aggregates. Edit the [research notes](docs/findings.json) after independent review. Carry forward inconclusive or negative findings.

Phase 1 prioritizes MR1–MR4 alongside H1 and H2. Apply the [course release decision](course/plan.md#release-decision). Without a verified panel and human authorization, keep C5 sealed and use exploratory development results. Reference collection, scorer development and translation training can proceed in parallel. Phase 2 preparation can run in parallel. Additional hypotheses can start earlier if resources allow. These experiments inform a historian's analysis of evidence. A fluent English rendering alone cannot resolve an ambiguous technique.

## What is already done

- **A1 accepted.** [Audit and evidence](research/runs/A1-yaiiov-20261223-01/report.md). Keep all 118 test IDs for the primary comparison. Predeclare secondary comparisons on the 100 and 116 remaining IDs after excluding strict eight- and ten-word matches respectively. Report length and chapter effects. No test predictions have been scored.
- **Training.** [N1 results](research/runs/N1-local-01/report.md) and [N2 results](research/runs/N2-local-01/report.md) show that a CNN fallback improved dictionary accuracy by 2.97 points on RIDGES and 2.38 on Anselm. Cross-corpus accuracy fell below 52% in both directions. Historical term drift and translation impact need independent evaluation.

- **Translation.** [Direct T4 baselines](research/REVIEW.md) ran on all 98 development passages. Qwen3-4B gained 11.26 corpus chrF over NLLB but made technical and language errors. H2 has exploratory estimates only.

- **Meyer.** 484 train, 98 dev and 118 test passages across three weapons. [Frozen IDs](data/meyer-splits.csv) preserve earlier tokenizer partitions. Thirty train/dev pairs received an excerpt-level alignment check. Test English is stored separately. Earlier descriptive tokenizer counts used the whole book.
- **Normalization.** RIDGES has 71,567 usable pairs and Anselm has 325,932. [Baseline code](data/ridges_dev.py) gives development word accuracy of 46.597% and 82.408% for RIDGES identity and dictionary, and 30.163% and 83.409% for Anselm. Three malformed RIDGES records were excluded. Reconcile this with any published score.
- **Adaptation material.** Screened ReF contains 189 documents and 3,212,354 diplomatic units. [F310 overlaps Anselm](data/excluded-overlaps.csv). Potsdam’s 26 IDs duplicate existing works. Bullinger adds 559 German letters with unverified GPT-4o English translations, training only.
- **Tokenization.** In the [71-passage pilot](course/tokenization/combined.csv), joint bilingual continuation used 23,120 combined tokens versus 33,218 for the original 16k ReF BPE. The pilot used 164 training pairs. The original vocabulary saw F310. A screened 16k base was rebuilt locally. Rebuild any extensions used for formal Anselm comparisons. Translation gains remain unknown.
- **Review pool.** 119 Pseudo-Peter von Danzig and 16 Ringeck passages use composite English comparators. Luther contributes 38 facing-page pairs and the Twelve Articles contribute 12 article pairs across editions. All 185 units stay out of scoring and retrieval until reviewed.

## Phase 1 · Course submission by 31 December 2026

Start with C1–C4 in parallel. Use the same frozen passage IDs for every paired comparison. Keep English test references out of prompts and all development decisions.

1. **Extend translation baselines.** Start on development data with native tokenizers. Candidates are Qwen3 8B or 14B and Gemma 3 4B or 12B alongside the existing controls. Test memory first. A 32B or larger reference is optional with approved hardware. Compare adapted smaller models against larger base models to assess whether domain learning offsets size. Choose a primary system within the measured budget. Record checkpoint revision, quantization, prompt, context, decoding, failures and runtime.
2. **Benchmark spelling normalization.** Compare identity, training dictionary and a contextual system on RIDGES using exact word accuracy and mean word CER. Use Anselm as a second check. Verify the strongest published result on the same task and split before making a SOTA claim. The course bonus remains uncertain.
3. **H1 · Does spelling normalization improve translation?** Translate each Meyer passage raw and automatically normalized with the same model and direct prompt. Primary effect is normalized minus raw corpus chrF. Report sacreBLEU, chapter uncertainty and examples where changing spelling alters the technique.
4. **H2 · Does fragmentation predict error?** Reuse the raw translations. Correlate each model’s source split-word rate with 100 minus sentence chrF using Spearman within model. Check length, weapon and unseen vocabulary. Compare with blinded human errors when available. This estimates association.
5. **If capacity remains**, compare fixed examples, word BM25 and character retrieval with and without training-derived term context. Keep budgets equal and retrieval confined to training. Defer these extensions before cutting paired evaluation or submission checks.
6. **Deliver** a reproducible repository, methods and related-work tables, anonymized error examples where allowed, and a PDF in the [course template](https://www.overleaf.com/read/vyqdnhjfjnwh). Preserve a tagged course snapshot.

## Phase 2 · Paper

Use the course snapshot as the starting point. Select a venue after checking its historical scope. A held-out Meyer chapter tests transfer within one book. A different witness of the same verse can still repeat its content.

| Research question | Controlled comparison | Evidence to collect |
|---|---|---|
| RQ1. Does general ENHG learning transfer? | Base model versus continued pretraining on screened ReF | Verified unseen works, with fencing and general prose reported separately |
| RQ2. Does general adaptation add value after domain tuning? | Cross ReF pretraining on/off with identical Meyer supervised tuning on/off | Four conditions, matched evaluation and training budgets within comparisons |
| RQ3. Can retrieval clarify ambiguous technical meanings? | Direct versus retrieved parallels, spelling-only versus term-aware retrieval | Accepted readings, cited passages, actor and action errors, unsupported inferences and justified abstention |

Group shared verses, near duplicates and manuscript families before evaluation. Keep related passages out of training and retrieval for transfer tests. Record source and witness separately from uncertain authorship. Start with *Sterck*, *Winden* and *Ochs*. Have reviewers independently record the source span, literal reading, acceptable alternatives, evidence and confidence. Preserve disagreement before adjudication. Compare reference metrics with expert decisions.

## Additional research questions

These experiments are optional for the course. Move unfinished work into Phase 2.

| Question | Experiment | Main safeguard |
|---|---|---|
| H3. Can tokenizer adaptation improve translation? | Compare native-tokenizer LoRA tuning with continued bilingual BPE, new embedding and output rows, and LoRA | Keep model, data and training budget matched. Track English retention and translation quality separately from compression |
| H4. Do synthetic letters help fencing translation? | Compare Meyer-only tuning with Bullinger followed by Meyer and an equal-budget Meyer replay control | Keep generated English out of evaluation. Review reuse terms and sample translation errors |
| H5. Do ReF linguistic boundaries help? | Compare diplomatic UTF, linguistic UTF, ASCII, mixed layers and bilingual continuation. Explore boundary-constrained BPE | Match vocabulary sizes and screened works. Separate punctuation from joining and splitting. Confirm effects with translation chrF |

The largest remaining uncertainties are published benchmark comparability, available compute, and the number of independent expert-verified passages. Record a decision on each before expanding the model grid.

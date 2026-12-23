# C3 · Can German parallels help readers interpret a fencing action?

AngrySigma · 23 December 2026 UTC · Exploratory development pilot complete · Independent review pending

[Annotation guide](annotation-guide.md) · [Offline visual summary](report.html) · [Proposed sample](selection.csv) · [Paired checks](checks.csv)

**Keep the passage-only condition.** Qwen gained four checks with three German parallels but lost two focal meanings and four exact quotations. One passage accounts for three of the four additional points. GLM tied overall, with timing judgments changing in both directions. These results motivate separate checks for meaning, movement and quotation accuracy.

## What to review

1. Try the [guide](annotation-guide.md) on development IDs 950, 951 and 1446. Can independent readers distinguish the actor, side, timing and source of evidence? In 950 one assisted Qwen answer quotes training row 1133. The quotation is present in that window and absent from the target.
2. Review [24 proposed held-out IDs](selection.csv), eight per weapon across all ten held-out chapters. Before pilot scoring, we selected by source ID and chapter alone, copying page locators afterwards. This is a coverage sample. No held-out text, predictions or reference judgments entered the pilot. The list awaits human approval before any test use.
3. Inspect the material sensitivity to scoring and context below. Both pilots predate the board reservation for preparing this review. A human fencing specialist has yet to adjudicate the judgments.

## Design

Run `C3-AngrySigma-20261223-01` used the [original protocol](protocol.md). Twelve deliberately chosen development passages cover four chapters and three weapons. Each contains one [marked span](spans.csv). A gets the German target, weapon and focus. B adds three [German windows](retrieval.csv) from distinct training IDs. Messages use the same instructions and fresh contexts. Extra input length and retrieval vary together. Neither condition uses English examples, references or translator notes. Neither model received additional training.

The primary contrast is B minus A within each model. Each passage earns up to four binary points under a provisional key written from German before the first run. Quotation matching is separate. The 48 checks cluster within twelve passages. There is no random population sample or independent human gold standard here. The comparison across models also changes serving, budgets and scoring visibility.

| Check | Qwen A | Qwen B | GLM A | GLM B |
|---|---:|---:|---:|---:|
| Focal sense | 3 | 1 | 12 | 12 |
| Actor and action | 1 | 3 | 11 | 11 |
| Direction or target | 4 | 6 | 12 | 12 |
| Timing or condition | 1 | 3 | 10 | 10 |
| **Total out of 48** | **9** | **13** | **45** | **45** |
| Verbatim target evidence out of 12 | 11 | 7 | 11 | 11 |

| B compared with A | Scored pairs | B wins / ties / losses | Mean change out of 4 | Sword A → B | Dusack A → B | Rapier A → B |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3 4B | 12/12 | 5 / 4 / 3 | +0.33 | 3 → 2 | 4 → 4 | 2 → 7 |
| GLM 5.3 Flash | 12/12 | 2 / 8 / 2 | 0 | 15 → 14 | 15 → 15 | 15 → 16 |

**Post hoc checks.** Removing 1446 leaves Qwen at 9 versus 10 and GLM at 41 versus 41 out of 44. Removing all rapier rows reverses the Qwen difference. For GLM, timing improved on 1241 and 1457 and declined on 961 and 1252. Review the hand position on 951 before treating the actor score as settled. The high GLM scores leave little room for a gain.

## Runs and deviations

**Qwen.** The same AI analyst wrote the key and rated shuffled X/Y outputs before seeing the assignment map and consulting the development translations. Answers can reveal the condition. The local model and tokenizer were [MLX Qwen3-4B-Instruct-2507 4-bit](https://huggingface.co/mlx-community/Qwen3-4B-Instruct-2507-4bit/tree/50d427756c6b1b2fe0c0a10f67fbda1fc8e82c1b). Seed 23, greedy decoding, 320 generated tokens, 24 calls or 30 minutes. All 24 parsed and stopped below the cap without retries. Python 3.12.13, MLX 0.33.0 and mlx-lm 0.32.2 on Apple M4 Pro, 48 GB. Elapsed time 63.8 seconds including load, peak MLX allocation 3.23 GB, no paid service.

**GLM.** Run `C3-AngrySigma-20261223-02` is a retrospective assessment of a separately supplied GLM 5.3 Flash comparison. The analyst had seen the development references and condition labels. We verified all 12 target strings and focal spans against run 01. The comparison reports three ranked parallels in B, temperature zero and reasoning despite a request to disable it. Exact requests, training windows, seed, model revision, precision, hardware use, time and cost could not be independently verified.

The proposed follow-up had called for shuffled scoring, a 4,096-token cap, no regeneration and a 30-minute limit. The supplied comparison reports a 2,048-token cutoff on 1446 A followed by an 8,192-token retry. We scored the final answer and report the exclusion above. Token counts for a 320-visible-token sensitivity check were unavailable. The 15-word field limit and literal quotation checks together passed on 9/12 A and 10/12 B. Both failed verbatim evidence on 957. These automatic checks do not determine the meaning scores.

## Reproduce the public results

From this directory use Python 3.11+ with assertions enabled. No network, weights or private corpus are required for these checks.

```sh
shasum -a 256 -c SHA256SUMS
python3 -m unittest -v test_pilot
python3 summarize.py
```

[checks.csv](checks.csv) contains binary assessor judgments and a quotation flag. The scripts validate membership, coverage, pairing and counts. One optional test skips without reconstructed inputs. These files support recounting judgments. Independent rescoring requires authorized access to the private evidence. The HTML is a standalone summary for local viewing. These focused annotations use a separate rubric from the [full translation leaderboard](../../../evaluation/README.md).

## Rebuild private inputs

Use the train and development files from [A1](../A1-yaiiov-20261223-01/report.md) or the [course data card](../../../data/phase1.md). Source revision `176e919d9485eb97d3b5d1d13fdc6d873feecb67`, Wiktenauer 168318, Joachim Meyer (1570), German transcription by Michael Chidester, translation by Rebecca L. R. Garber (2023). The manifest digest is in SHA256SUMS. The public builder recovers focuses by character offsets in place of reading the private key. It checks all training window ranks, token offsets and the original input digest before writing.

```sh
umask 077
python3 prepare.py ../A1-yaiiov-20261223-01/private
python3 -m unittest -v test_pilot
```

For a new authorized Qwen replication, use a fresh checkout, the [recorded environment](requirements-lock.txt), and a local snapshot of the linked model. After preparation run `python3 infer.py "$LOCAL_MODEL"`. Resume only missing requests with the same snapshot and configuration. Give the scorer the targets and private/blind.json. Keep private/assignment.json separate until ratings are locked. Never reuse the old label mapping for new generations. The GLM evidence is observational and this package makes no service calls.

AngrySigma retains the private artifacts. [Artifact digests](artifacts.md) identify the original files without distributing raw passages, predictions, translations, private notes or service details.

## Decision pending

Request independent verification of the sampler, score arithmetic and evidence attribution. Human reviewers should assess the rubric and proposed coverage before any freeze. A useful next comparison would add unrelated text of similar length to distinguish extra context from helpful retrieval.

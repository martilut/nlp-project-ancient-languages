# S2 · Do higher Meyer scores preserve more fencing details?

S2-AngrySigma-20261225-01 · AngrySigma · 25 December 2026 UTC · exploratory development · partial S2 · independent review pending

**On the 18 selected movement checks, all three systems preserved the specified side or target.** Qwen3-4B still led Astra by 17.82 chrF on those passages. On a separate count check, Qwen omitted the number of cuts in passage 1252 and scored higher than Astra. A reader evaluating these translations needs to inspect what happened to the action as well as how closely the English matches Garber.

## One detail per passage

| Original development output | Side | Body target | Count, ordinal or label | All checks | chrF on these 24 |
|---|---:|---:|---:|---:|---:|
| QDUEL-01 tuned | 9/9 | 9/9 | 5/6 | 23/24 | 66.27 |
| Astra high | 9/9 | 9/9 | 6/6 | 24/24 | 49.78 |
| GLM 5.3 Flash first pass | 9/9 | 9/9 | 6/6 | 24/24 | 53.66 |

Qwen beat Astra on sentence chrF in 24 of 24 cases. **Passage 1252** is the disagreement to inspect. The German counts five cuts. Astra and GLM kept the number. Qwen dropped it. Sentence chrF was 44.97 for Qwen, 37.12 for Astra and 57.08 for GLM. Each judgment concerns one specific detail. A target can be correct even if the actor, timing, edge or direction elsewhere is wrong. The sample was chosen deliberately for [B2](../B2-AngrySigma-20261223-01/source-plan.md), with eight examples per weapon. It cannot rank overall fencing correctness.

## Sensitivity to pronoun conventions

On all 98 passages Garber uses *their* 348 times and *his* zero times. Tuned Qwen uses them 324 and zero times respectively. Astra uses them 10 and 342 times. We noticed this after reading the translations, so the following is a **post hoc scoring diagnostic**.

We mapped standalone *he, him, his* to *they, them, their* respectively in copies of **every** prediction and the reference. Qwen and the reference contained none of the three source forms. Astra rose from 50.66 to 53.95. Qwen stayed at 63.88. The Qwen lead declined by **3.29 chrF** [2.41, 4.16], about one quarter of the original 13.22. Deleting all six forms instead reduced the lead by 2.94 [2.26, 3.62]. Both manipulations can change number, agreement or attribution. Neither yields a corrected score or a causal estimate of stylistic bias. The unmodified scores remain primary.

![Original and pronoun-mapped paired differences at six Qwen training budgets](budget.svg)

| Qwen pairs | Original Qwen minus Astra [95% interval] | After pronoun mapping |
|---:|---:|---:|
| 0 | −5.98 [−7.29, −3.71] | −6.95 [−8.61, −4.03] |
| 48 | −3.74 [−5.77, −2.09] | −5.69 [−8.27, −3.25] |
| 121 | +2.63 [1.20, 4.51] | −0.67 [−2.20, 1.35] |
| 242 | +8.74 [7.48, 9.88] | +5.44 [4.14, 6.68] |
| 363 | +11.22 [9.56, 12.54] | +7.92 [6.32, 9.29] |
| 484 | +13.22 [11.77, 14.13] | +9.93 [8.82, 10.76] |

At 121 pairs the estimated lead depends on this scoring choice. At 242 pairs and above both intervals favor Qwen. The [S4 budgets](https://github.com/martilut/nlp-project-ancient-languages/pull/24) come from one seed and one epoch, so data size and update count change together. After removing the nine passages flagged for strict eight-word training overlap, the unmodified full-data lead was 12.95 [11.50, 13.88] on 89 passages. Removing the one ten-word match gave 13.22 [11.75, 14.14] on 97. This checks only the specific A1 screen.

## Source edits and repeatability

In the [Astra archive](https://github.com/martilut/nlp-project-ancient-languages/pull/25) all 48 diagnostic calls returned usable English. Both readings matched the designated concept in **24/24 original–edit pairs**, including 18/18 movement pairs and 6/6 other pairs. All 24 edited responses followed the new detail, with zero observed reversions. This matches the earlier GLM result. No corresponding edits were run on Qwen. These results show local responsiveness. They cannot establish whether the book appeared in pretraining.

None of Astra’s 24 fresh original translations repeated its first version verbatim. All 24 retained the selected detail on both runs. Corpus chrF changed from 49.78 to 49.45, a paired change of −0.33 [−1.34, +0.75]. No synthetic passage was scored against the original reference.

## Scope and review

One AI reader recorded the 48 shuffled English readings without the assignment key and hashed them before decoding. The same reader then knew the intended concepts and recorded 72 shuffled development readings with system names hidden. Prior exposure, repeated slots and recognizable translation styles limit blinding. No independent human adjudication yet. Please check 1252, the arm and target distinctions, and the pronoun substitution before drawing broader conclusions.

All scores use the same [Garber reference](../../../data/phase1.md). Intervals resample whole chapters jointly 10,000 times at seed 42, seven chapters for the full split and six for the 24-case panel. They do not account for training randomness, selection, multiple comparisons or reader uncertainty. No new model calls, test access or GPU allocation for S2. Replication across training seeds, additional prompt variants and independent reader checks remain open.

[Analysis notes](PLAN.md) · [Replay instructions](REPRODUCE.md) · [Per-case checks and full estimates](results.json) · [Private file digests](artifacts.sha256)

Board conditions: study

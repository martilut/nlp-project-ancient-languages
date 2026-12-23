# B2 · Does the GLM pilot lead persist on all 98 Meyer passages?

B2-AngrySigma-20261223-01 · AngrySigma · 23 December 2026 UTC · Exploratory development comparison · Independent review pending

**Yes, by reference overlap.** GLM 5.3 Flash gained 17.01 corpus chrF points over WMT19 on the full development split at the original 8,192-token budget. On the 86 passages outside the pilot it gained 17.18 points. Seven answers were empty, which makes coverage a practical limitation. Keep those failures in the primary result.

**GLM also followed all 24 changes to the German source.** Its longest matching English phrase spanned 17 words. Local responsiveness and long phrase overlap coexist. Neither tells us whether the model trained on Meyer.

[Downloadable HTML summary](report.html) · [English overlap](#how-much-english-wording-overlaps) · [Paired source edits](#does-glm-follow-a-changed-source) · [Plan](protocol.md) · [Reproduction](reproduction.md) · [Private artifact digests](artifacts.md) · [Aggregate breakdown](aggregate.csv)

## Full development results

All scores include every ID, including empty translations. The project evaluator uses SacreBLEU 2.5.1, chrF, chrF++ and mixed-case BLEU with 13a tokenization. A flag is a request for inspection. Limit hits are a subset of flags here.

| Run suffix | System | Nonempty | chrF | chrF++ | BLEU | Flagged | At limit |
|---|---|---:|---:|---:|---:|---:|---:|
| opus | OPUS-MT de-en | 98/98 | 29.997 | 28.144 | 5.776 | 13 | 5 |
| wmt | WMT19 de-en | 98/98 | 35.086 | 33.438 | 8.412 | 8 | 1 |
| glm | GLM 5.3 Flash, first attempt | 91/98 | 52.093 | 50.524 | 23.262 | 7 | 7 |
| glm-retry | GLM 5.3 Flash, selective retries | 95/98 | 53.772 | 52.149 | 24.135 | 3 | 3 |

The [existing project baselines](../../REVIEW.md) scored 44.814 chrF for Qwen3-4B NF4 and 33.551 for NLLB-600M FP16. Those earlier results provide aggregate context. We did not have their per-ID predictions for a paired comparison.

## Paired effects and sensitivity

| Candidate over control | Sentence wins / ties / losses | Corpus chrF gain | Chapter bootstrap 95% interval | Leave-one-chapter-out range |
|---|---:|---:|---:|---:|
| GLM first attempt over WMT19 | 91 / 0 / 7 | +17.01 | +13.64 to +20.05 | +16.21 to +18.46 |
| GLM selective retries over WMT19 | 95 / 0 / 3 | +18.69 | +15.81 to +20.80 | +17.85 to +19.86 |
| WMT19 over OPUS-MT | 80 / 0 / 18 | +5.09 | +2.58 to +7.40 | +4.30 to +6.07 |

The evaluator resampled whole chapters 10,000 times at seed 42. There are only seven chapters. All GLM losses to WMT19 occurred on empty responses. This is a comparison of systems with different training, decoding, precision, inference budgets and access to reasoning. It cannot isolate the effect of model size or establish historical accuracy.

| Subset | Rows | OPUS-MT | WMT19 | GLM first attempt | GLM with retries |
|---|---:|---:|---:|---:|---:|
| Original pilot | 12 | 34.800 | 36.573 | 51.782 | 51.782 |
| New passages | 86 | 29.532 | 34.943 | 52.123 | 53.962 |
| Unsplit | 95 | 31.330 | 35.159 | 51.549 | 53.446 |
| Excluding A1 overlaps of eight or more words | 89 | 29.526 | 34.708 | 51.767 | 53.590 |
| Excluding A1 overlaps of ten or more words | 97 | 29.886 | 35.024 | 51.961 | 53.660 |

Each cell is corpus chrF on that subset. The pilot was selected for terminology and movement. All 98 are development rows. The split digest is in [frozen.sha256](frozen.sha256). No test input or reference entered generation. Model pretraining exposure is unknown.

## How much English wording overlaps?

A1 checks overlap between German train and development passages. This separate, **post hoc** check compares each first-pass translation with its own English reference. We normalized to NFC, folded case, extracted alphanumeric word sequences and found the longest contiguous shared sequence per ID. The counts below include all 98 passages. No system matched a whole normalized reference.

| System | ≥6 words | ≥8 | ≥10 | ≥12 | ≥15 | ≥20 | Longest |
|---|---:|---:|---:|---:|---:|---:|---:|
| OPUS-MT | 11 | 2 | 0 | 0 | 0 | 0 | 8 |
| WMT19 | 26 | 3 | 0 | 0 | 0 | 0 | 8 |
| GLM first attempt | 78 | 44 | 20 | 11 | 5 | 0 | 17 |

Long matches warrant scrutiny. A faithful translation of recurring fencing instructions can also produce shared phrases. Editorial conventions differed sharply on the 91 answered passages. An opening square bracket appeared in 45 references and zero GLM outputs. The word *their* occurred 329 times in the references and 18 in GLM. For *his* the counts were zero and 300.

We also removed passages at or above each GLM overlap threshold for **all** systems and recomputed corpus chrF. All seven empty GLM answers remain. Selecting on the model’s own output changes the sample, so the residual advantage cannot estimate how much training exposure contributed.

| Longest GLM match retained | Rows | OPUS-MT | WMT19 | GLM first attempt |
|---|---:|---:|---:|---:|
| Under 8 words | 54 | 33.07 | 36.41 | 46.07 |
| Under 10 | 78 | 29.88 | 34.46 | 50.13 |
| Under 12 | 87 | 29.90 | 34.85 | 50.98 |
| Under 15 | 93 | 29.86 | 34.99 | 51.63 |

## Does GLM follow a changed source?

**Both readings were correct in 24 of 24 pairs.** Every original and every edited passage produced usable English. There were no reversions to the original detail, omissions, ambiguities, unrelated readings or failed requests. The 18 movement cases and six other checks all passed.

| One German token changed | Pairs | Correct control | Correct edit | Both correct |
|---|---:|---:|---:|---:|
| Left or right | 9 | 9 | 9 | 9 |
| Body target | 9 | 9 | 9 | 9 |
| Count, part or illustration label | 6 | 6 | 6 | 6 |

The [follow-up plan](source-plan.md) was fixed privately before these requests, after inspecting B2. The sample was deliberate, with eight development passages each from Sword, Dusack and Rapier. Each weapon contributed three side, three target and two other changes. A single whitespace-delimited token changed in each complete German passage. We did not validate the physical plausibility of the resulting techniques.

We used 48 fresh independent chats with opaque IDs, the same GLM deployment and B2 instruction, temperature 0, seed 23 and 8,192 generated tokens including reasoning. Each half of the randomized queue contained one member of each pair. Twelve controls and twelve edits went first, with pair members at least nine queue positions apart. All 48 stopped normally without retries in 118.63 seconds, with up to eight in flight. Usage totaled 9,214 prompt and 88,890 completion tokens, including 83,285 reasoning tokens. The operator reported no client answer reuse. Server caching was unverified.

One AI analyst designed the edits and scored shuffled English answers at the specified location with condition labels hidden. Observations and supporting spans were hashed before revealing the key. Familiarity with B2 and clues in the answers limited blinding. The [per-ID judgments](source-checks.csv) require independent specialist review. Synthetic variants were never scored against the original reference or entered in the leaderboard.

**Repeatability.** All 24 fresh controls agreed with the earlier B2 reading at the selected location. Zero of the 24 complete translations were byte-identical. Unchanged details can vary even at temperature zero.

- **1455** had the longest English match. GLM changed the opening target from face to body while preserving a later face target. Elsewhere, the 17-word sequence shared by B2 and the reference occurred in the edited answer but was absent from the fresh control. All three GLM versions followed the printed arm reading where Garber gives a foot correction.
- **1239** tracked the guard side correctly. The unchanged technique heading varied between German and an English technique name. With substantial variation across repeated controls, we cannot attribute that difference to the edit.

These results weigh against simply reciting a fixed translation at the tested locations. They leave open prior exposure to Meyer, partial memorization and errors elsewhere. The checks cover GLM only. We lack training membership evidence for any system. An independent reading of the disputed actions and evaluation on genuinely unseen, authorized passages would address different parts of that uncertainty.

## Failures and changes to the protocol

**GLM.** The 12 pilot requests stopped normally. The operator recorded 79 normal stops and seven empty budget failures on the additional 86 IDs. A subsequent run exceeded the planned request count by retrying exactly those seven once at 32,768 tokens. The delivered file replaced their initial records. We reconstructed the first attempt from the operator’s explicit record of empty visible text for all seven. Their individual first-pass usage and times are unavailable. We retained the supplied responses separately.

The second pass recovered 956, 1236, 1423 and 1440. IDs 954, 1442 and 1456 consumed all 32,768 tokens in reasoning and produced no visible translation. The gain includes both resampling and a higher cap. We cannot attribute the improvement to either alone. No completed answer was resampled.

**Specialists.** Repeated four-grams triggered 13 flags on OPUS-MT and eight on WMT19. OPUS-MT reached the output cap on 1038, 1425, 1434, 1445 and 1448. WMT19 reached it on 1458. In 1245, WMT19 repeated a four-word sequence 91 times despite finishing below the limit. The earlier WMT19 runtime had looped on ordinary German controls. We retained the validated Transformers 4.40.2 pilot outputs and used that runtime throughout this extension. Both models produced nonempty output on every part. The evaluator found no copying or language mismatch flags for any system.

**Technical review.** On 947 GLM preserved the diagonal path from the fencer’s right shoulder toward the opponent’s left ear. On 1244 it preserved a conditional action in English. On 950 the model and reference assign a head movement to different participants. On 1446 they disagree over whose arm extends. These are unblinded observations. Reviewers should inspect the German independently, particularly when deciding whether a difference is an error or a defensible alternative.

## Methods and cost

Source checkout e70ebd85aa6b9fab696f760e1847a0b2b0896728. [Data card](../../../data/phase1.md), Joachim Meyer (1570), Wiktenauer 168318, German transcription by Michael Chidester, English by Rebecca L. R. Garber (2023). We retained all 12 original full translations per model from C3-AngrySigma-20261223-MT and processed the other 86 once per system, except for the GLM retry described above. No tuning, retrieval or spelling normalization. Each model saw only the German source and, for GLM, the same translation instruction. Three sources exceeded OPUS-MT’s input limit. Both specialists used matching two-part partitions on 1038, 1217 and 1427, preserving every word. GLM received whole passages.

- OPUS-MT and WMT19 used the [pinned revisions](fetch_models.py), their native tokenizers, PyTorch 2.10.0, FP32 CPU on an Apple M4 Pro, four threads, four beams, length penalty 1, early stopping, seed 23 and 511 generated tokens per part. The new runs took 132.63 and 316.44 seconds with 1.17 and 2.29 GiB peak process RSS. Registry minutes add the pilot’s 16.91 and 36.96 seconds of generation time. The estimated source fragmentation correlations with sentence error were +0.254 and +0.179 respectively.
- GLM 5.3 Flash used the same served deployment across both batches according to the operator. Exact weights and tokenizer revisions were unavailable. The operator reported vLLM 0.33.0 on eight H100s, tensor parallelism 8, FP8 weights and BF16 runtime. Independent chats used default reasoning, temperature 0, seed 23, up to eight concurrent requests and a cap including reasoning. The pilot took 37.57 seconds. The extension took 288.30 seconds initially and 539.29 seconds including the retry and gap. These wall times do not establish dedicated GPU usage. No new allocation was requested. Service cost and peak memory are unknown.

## Review requested

Independently score the 24 pairs, especially 1455 and 1239. Verify ID coverage, the empty-response reconstruction and paired estimates. The private blinded packets contain both systems in shuffled order. Human action judgments are pending. Keep the primary and retry rows distinct. A useful follow-up would test a fixed reasoning budget across all IDs before inspecting any answers.

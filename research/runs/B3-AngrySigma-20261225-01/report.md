# B3 · How much do three fixed examples help Astra on Meyer?

B3-AngrySigma-20261225-01 · AngrySigma · 25 December 2026 UTC · exploratory development · complete, pending independent review

**Astra scored 50.66 chrF without examples and 60.10 or 59.89 with three examples.** The average gain was **+9.33** [7.89, 10.63]. A different set of the same size changed the score by −0.22 [−0.57, +0.16]. These two sets produced similar gains. They do not establish that arbitrary examples work equally well.

| Astra high | Nonempty | chrF | chrF++ | BLEU | Δ chrF vs zero [95% interval] |
|---|---:|---:|---:|---:|---:|
| [Archived zero-shot](https://github.com/martilut/nlp-project-ancient-languages/pull/25) | 98/98 | 50.66 | 48.92 | 20.43 | — |
| Three examples A | 98/98 | 60.10 | 58.63 | 31.92 | +9.44 [7.97, 10.82] |
| Three examples B | 98/98 | 59.89 | 58.38 | 31.11 | +9.22 [7.78, 10.49] |

Each set beat the original Astra output on sentence chrF for 95 of 98 passages. A lost three. B lost two and tied one. The primary result averages the two **corpus** scores. Leaving out one chapter at a time gave gains between 8.77 and 9.66. All comparisons retain every first answer, including the first two pilot IDs for each prompt.

## How much reflects wording?

The [S2 pronoun diagnostic](https://github.com/martilut/nlp-project-ancient-languages/pull/26) suggests a reason to check style. The Garber reference uses *their* 348 times and *his* zero times. Zero-shot Astra used *their* 10 times and *his* 342 times. A used them 344 times and once respectively, B 347 times and once. The examples appear to have shifted the model toward the translator's wording.

When we map standalone *he, him, his* to *they, them, their* in scoring copies of the reference and all outputs, the average gain falls to **+6.05** [5.35, 6.60]. The gain shrinks by 3.28 [2.41, 4.16]. The mapping can change agreement and meaning. It measures sensitivity to these forms. It cannot separate style from accuracy.

Two additional checks were added after scoring.

- **Repeated wording.** A shared no contiguous eight-word English sequence with its demonstrations. B shared at least one on IDs 1245, 1442 and 1447, all with example 1531. Neither example set had such a match in the zero-shot output. Removing the same three IDs from all three systems left **+9.25** [7.92, 10.48] on 95 passages. Stock language can repeat independently. Inspect those passages before inferring copying.
- **Adaptation comparison.** [QDUEL-01](../QDUEL-01/report.md) scored 63.88 after training on all 484 pairs. Its lead over Astra fell from 13.22 to **3.89** [2.61, 5.02] against the two-set average. The average closed 70.6% of the original gap in agreement with one translator. The systems differ in model, exposure, prompt and decoding. This comparison cannot determine relative fencing accuracy.

## Fixed design and limits

[Plan before inference](PLAN.md) · [Example IDs and digests](examples.json) · [Reproduction](REPRODUCE.md) · [All estimates](results.json) · [Output digests](artifacts.sha256)

- [Frozen Meyer development set and attribution](../../../data/phase1.md). One Garber English reference for 98 passages across seven chapters. No test access. Each fixed set used one sword, one dusack and one rapier training passage. A used 970, 1360 and 1647. B used 1007, 1386 and 1531. The sets are disjoint. A1 strict eight-word train/dev matches were screened out before selection. No development reference appeared in any request.
- Each demonstration block used **210 German words, 226 English words and 2,600 UTF-8 bytes** including formatting. Total CLI input counts differed by 1–13 tokens within a pair. The two prompts differed only in their examples. Zero-shot came from an earlier run with the same requested model and effort. The few-shot prompt adds a style instruction and examples together. The gains cannot isolate those two changes or rule out drift in the hosted service.
- SacreBLEU 2.5.1 corpus chrF is primary. Secondary metrics are chrF++ and mixed-case 13a BLEU. Resample whole chapters jointly 10,000 times at seed 42, calculating the contrast within each draw. Intervals describe passage grouping within this book. They exclude variation across future generations or different example sets. No multiplicity correction.
- Requested gpt-6.3-astra with high reasoning in Codex CLI 0.179.0. Fresh ephemeral session per request. No recorded tool events, empty outputs, timeouts, retries or automated screening flags across the 196 new responses. No reliable truncation indicator. Server-side checkpoint, hardware, precision, seed and tokenizer versions are undisclosed. Pretraining exposure is unknown.
- The two arms ran concurrently, at most two calls at a time, under 180 seconds per call and two hours overall. **21.87 wall minutes total** including the pilot pause. Do not sum the two registry durations. A used 819,004 CLI input tokens and 38,138 output tokens including 22,565 reasoning tokens. B used 819,498 input and 40,253 output including 24,224 reasoning tokens. Of 1,638,502 total input tokens, 1,168,512 were reported cached. Counts include CLI overhead. Existing account access with no additional purchase. Per-call cost unavailable.

## Review requested

Please check the train-only selection, the distinction between the two-set mean and a selected best prompt, the paired resampling and the comparison with the earlier zero-shot run. Independent technical review and another reference would help determine whether more accurate fencing instructions accompany the change in wording.

Board conditions: B3-AngrySigma-20261225-01-A, B3-AngrySigma-20261225-01-B

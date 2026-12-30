# CONTRAST-FT-01 · Do training foils improve passage-level direction response?

Exploratory • 28 December 2026 UTC • AngrySigma/AngrySigma • two completed fits • independent review pending

**The study missed its scaling threshold.** The 95% direction interval includes a small loss, even though the point estimate stayed positive after omitting any one chapter. The rule required a strictly positive lower endpoint and a full-development chrF change of at least −0.5. Only the chrF condition passed. Five of 62 sources changed rate. Scaling stops here.

## Directional response

The equally weighted response rate moved from **79.39%** to **80.60%**. The contrast minus control difference was **+1.210 percentage points**. The paired 95% chapter interval was [-0.721, +2.869] points. Leaving one of the seven chapters out gave +0.521 to +2.222 points.

| Response on the same direction edit | Count |
|---|---:|
| Both | 231 |
| Control only | 2 |
| Contrast only | 8 |
| Neither | 31 |
| Raw successes, control / contrast | 233 / 239 |

Across 62 source passages, contrast improved 3 source rates, lowered 2 and tied 57. Each of 272 directional edits is scored by comparing that model's edited output to its own unmodified translation. Success requires fewer occurrences of the old side and more of the new side, using the original word tokenizer. Target polarity follows the German at the archived character offset. The rule credits passage-level changes even when they affect the wrong local action. Repeated cues give one passage several chances to respond. Averaging the binary events in each passage gives every eligible source one vote.

The raw edit gain was six events. The passage-weighted estimate is smaller because several edits share a passage. The absolute success counts give more weight to frequently edited passages.

## Full development and German overlap sensitivity

| Rows | Measure | SFT | Contrast | Difference | Chapter 95% | Leave-one-out |
|---|---|---:|---:|---:|---:|---:|
| 98 | chrF | 64.0007 | 64.1444 | +0.1437 | [-0.216, +0.404] | +0.021 to +0.223 |
| 98 | chrF++ | 62.7920 | 62.9265 | +0.1345 | [-0.217, +0.376] | +0.019 to +0.213 |
| 98 | BLEU | 37.7168 | 37.8452 | +0.1283 | [-0.347, +0.458] | +0.012 to +0.244 |
| 89 | chrF | 63.6655 | 63.8426 | +0.1771 | [-0.219, +0.489] | +0.056 to +0.266 |
| 89 | chrF++ | 62.4539 | 62.6256 | +0.1717 | [-0.215, +0.478] | +0.054 to +0.259 |
| 89 | BLEU | 37.1775 | 37.3767 | +0.1992 | [-0.347, +0.609] | +0.059 to +0.330 |

Scores use a single Garber reference, default corpus SacreBLEU chrF, chrF++ and BLEU. The 89-row diagnostic excludes nine unchanged passages sharing at least eight contiguous strict German words with training. Edited phrases can still overlap training. The diagnostic leaves shorter matches, paraphrases and potential pretraining exposure unresolved. Model comparisons use the same seven chapter draws in each group, 10,000 paired resamples at seed 42. Corpus statistics are summed with chapter multiplicities. Direction means are recomputed by source with the same multiplicities. Intervals describe development composition, with just seven chapters and one training seed.

## Fixed design

The [assigned comparison](reproduction.md) is exploratory and fixed. Two fresh Qwen3-4B starts share stock, initialization, seed 42, original shuffled 484-passage schedule, answer labels including EOS, optimizer, 484 updates and generation order. Both compute the same CE and foil graph. The additional coefficient is zero for SFT and two for contrast. The training-only rule proposed a single edit per category and passage, keeping the first differing token for the shared prefix. It yielded 1,251 aligned triples on 441 passages. These are weak labels. A nearby alternative may be valid. English cues from the same translation lineage also inform the reference comparison.

action 327, body 287, count 94, direction 312, edge 144, negation 87 are the training counts after token alignment. See the [recipe and hashes](reproduction.md) for stock, NF4, LoRA, learning rates, input digests, the frozen direction rules and commands. The [data card](../../../data/phase1.md) gives source, translation and rights. Only training supervision and the fixed development bank enter this study. Worker evaluation inputs had source text only. Both receipt sets were locked before comparison.

## Coverage and descriptive checks

| Scope | Condition | Rows | Empty | At limit | No EOS | Generated tokens |
|---|---|---:|---:|---:|---:|---:|
| dev | Control | 98 | 0 | 0 | 0 | 14222 |
| dev | Contrast | 98 | 0 | 0 | 0 | 14248 |
| edits | Control | 443 | 0 | 0 | 0 | 83647 |
| edits | Contrast | 443 | 0 | 0 | 0 | 83672 |

| Edit | N | Changed SFT / contrast | Either capped | Either empty |
|---|---:|---:|---:|---:|
| action | 59 | 58 / 59 | 0 / 0 | 0 / 0 |
| direction | 272 | 271 / 272 | 0 / 0 | 0 / 0 |
| edge | 18 | 18 / 18 | 0 / 0 | 0 / 0 |
| height | 50 | 50 / 48 | 0 / 0 | 0 / 0 |
| negation | 23 | 23 / 23 | 0 / 0 | 0 / 0 |
| number | 11 | 11 / 11 | 0 / 0 | 0 / 0 |
| time | 10 | 10 / 8 | 0 / 0 | 0 / 0 |

| Proxy | Condition | Reference slots | Predicted | Matched | Absent | Extra | Rows differing |
|---|---|---:|---:|---:|---:|---:|---:|
| action | Control | 2 | 4 | 1 | 1 | 3 | 4 |
| action | Contrast | 2 | 5 | 1 | 1 | 4 | 5 |
| side | Control | 93 | 90 | 86 | 7 | 4 | 10 |
| side | Contrast | 93 | 90 | 85 | 8 | 5 | 11 |

| Triage | Control | Contrast |
|---|---:|---:|
| flagged | 1 | 1 |
| empty | 0 | 0 |
| short | 0 | 0 |
| long | 0 | 0 |
| copy | 0 | 0 |
| repetition | 1 | 1 |
| possible_german | 0 | 0 |
| hit_limit | 0 | 0 |

Both runs had one repetition flag on unchanged data and 17 on edited rows. Contrast matched one fewer side slot and added one more unmatched action slot. These sparse lexical counts merit inspection before interpreting the directional change.

Every response through the first generated EOS counts. The cap includes a terminal EOS at 896. Counted edit-pair limits and empties include either endpoint, so one reused original can affect many counts. Other edit classes measure surface change only. Device failures and missing outputs are tracked separately. Repetition and language flags use the evaluator's triage rules. The two lexical slot checks use unique action-target or side-body tuples per passage from [CPU-03](../../cpu26/cpu03.py). A missing or extra slot can reflect wording, cue ambiguity or a genuine action error. Technical sense, scope, actor and correctness await blinded human review.

## Limitations and accountability

This diagnostic uses edited development inputs to probe a failure mode selected from prior work. Results may depend on the wording of a particular translation. Repeated direction cues and synthetic substitutions can break local coherence, and alternative outputs may be legitimate. Changed strings in adjacent classes give no evidence of a correct replacement. The few chapters do not cover uncertainty from a new seed, book, translation or model. The two fits followed the same execution protocol. An operation receipt became final after workflow completion, so each terminal clock was refreshed read-only. Prediction and training artifacts were retained for both arms. Prior controls are context only. A single bank was kept out of the optimizer and the language model received no example from the human review queue.

The author checked the edit outcomes against the archived evaluator and repeated the chapter draws with explicit lists. Please independently review source grouping, pairing, token alignment, lexical proxies, bootstrap denominator and leakage. Review and integration dates and commit remain pending. A private disagreement worksheet is available to the evidence custodian.

Control and contrast both triggered a repetition flag on development ID 1427. Flags are row counts and can overlap. A changed response to a direction edit can coincide with a wrong action or accidental change of body part. Failure to respond can occur when the old cue was absent even in the original translation. Scope ambiguity, compound forms and mismatched body targets limit the lexical interpretation. Human technical decisions are pending. No row was omitted from either full condition.

## Resources and review

| Condition | Scheduler s | H100 job s | Fit s | Decode s | Peak allocated GiB |
|---|---:|---:|---:|---:|---:|
| control | 2688.325838 | 2677.303415 | 263.248 | 2067.723 | 14.12 |
| contrast | 2718.221011 | 2703.454764 | 249.240 | 2086.318 | 14.12 |

Scheduler time runs from operation start to finish. GPU time uses the single worker allocation including setup and packaging. Fit includes state checks and saving. Decode includes batched tokenization and receipt writes. Existing quota covered both jobs.

The two arms ran sequentially under four hours per arm and eight H100 hours total including losses. Total scheduler duration was 5,406.546849 s. Two workers allocated sequentially used 5,380.758179 H100 s. There were two successful jobs, zero failed attempts, zero restarts and zero discarded rows. No preliminary or repeated inference. Public aggregate checks and [evidence digests](evidence.sha256) support the arithmetic. The run owner holds the sealed private adapters, predictions and step traces. Independent reproduction, human judgment and any scaling decision remain open.

[Aggregate values](aggregate.json) · [Offline arithmetic](verify.py) · [Analytic checks](checks.py)

Board conditions: CONTRAST-FT-01-control, CONTRAST-FT-01-contrast

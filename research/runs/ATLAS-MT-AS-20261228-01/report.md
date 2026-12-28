# ATLAS-MT-AS-20261228-01 · Historical vocabulary evidence for adapted Qwen

ATLAS-MT · Meyer development · single Garber reference · exploratory · complete automated evaluation with two infrastructure recoveries · reader work open

Historical evidence changed corpus chrF by **-1.486 [-2.785, +0.350]** relative to the archived plain output. Across the common English reuse exclusion the estimate was -1.509 [-2.800, +0.346]. On all-evidence queries it was -1.627 [-2.979, +0.423]. Neither sensitivity changes passage selection for inference. Historical evidence minus a Meyer training pair was -1.565 [-2.723, -0.628]. These comparisons depend on one translation and a small set of chapters.

All four completed conditions contribute 98 rows each. The 392 translation cards use opaque codes and two distinct orderings. All 28 empty lookups used the exact plain prompt. 28 of these 28 predictions exactly matched the archived plain output. Unavailable outcomes on the separate interrupted attempts are counted only in the incident ledger. Both historical cap hits are retained. The nine repeated-span flags under historical context, compared with three under plain decoding, are leads for expert examination. No intervention based on those flags entered scoring.

| Evidence | Covered | Plain fallback | Mean / max additional tokens | Unique payloads | Fallback output matches |
|---|---:|---:|---:|---:|---:|
| Glossary | 91 | 7 | 48.53 / 96 | 86 | 7 |
| Meyer | 91 | 7 | 286.11 / 384 | 54 | 7 |
| ReF | 84 | 14 | 76.65 / 113 | 64 | 14 |

Each evidence condition had the same 384-token ceiling. Actual added lengths differ. Even source-only context adds an instruction and a reading task. In 84 historical hits there were 64 unique windows across 33 proxy families. The top three families account for 26 hits and a single window can serve four queries. Two direction cues trigger 41 of 84 hits. A median of ten other shared word types can reflect common phrasing. Lexical retrieval across genres and proxy families does not establish an independent parallel or identify the intended historical meaning.

The English notes alone trigger actor, edge, direction and action flags on 8, 17, 16 and 22 training-pair cases. Glossary notes flag ten possible action additions. These are cue opportunities in frozen context, independent of the output risks below. The private readers have four blind outputs per source across 392 cards. A separate pair of historical sheets tests context relevance on the 84 hits. Identical fallbacks and repeated sources can undermine blinding. Ask for the strongest competing sense before giving weight to a concordance match.

For the primary comparison the interval includes zero. The paired comparisons against the other context conditions are exploratory. Use plain as the default pending expert assessment of the historical contexts. Historical context produces one action-cue omission flag and 20 additions, compared with zero and 18 for plain. A training pair raises direction additions from two to six. Two fluent readings can disagree on movement, blade use or agency. Only the independent readers can decide those cases. Plain fallback rows enter every full score. No ID was silently dropped.

### Validity and independent review

The released checksums bind the private evidence and the public aggregates. Inspect failed-attempt metadata separately from the reported arms. A failed draft never reached a device. A controller configuration guard stopped another before the encrypted package opened. In both cases there are zero scoreable rows. The controller disabled infrastructure and application retries. On a replacement signal the lane stopped the affected operation. Only the scoreable isolated passes are represented in condition metrics. A scheduler record can include startup for a replacement. Prior failures remain charged to the shared budget. Financial amounts are unavailable.

[Single-reference evaluation](../../../evaluation/README.md) · [Reader assessment](../../../evaluation/expert_annotation.py) · [Chapter sampling](../../../evaluation/statistical_tests.py)


## Frozen comparison

For each query hold the entire chapter out, drop training candidates sharing any normalized eight-word German span with development, require four words and exclude matching IDs. The 473 eligible pairs supply glossary validation and bilingual evidence. The inherited source glossary must requalify at four supports and at least 85% target agreement. Its origin is the earlier training-curated dictionary. This lineage and its contextual senses merit independent review.

Use the 189 screened German ReF training documents only. Preserve the archive's CC BY-SA 4.0 terms and attribution. Exclude the reserved proxy families, repeated windows and overlapping windows. Start from the Atlas metadata and screened document hashes. Select historical windows using the shared trigger and at least two other overlapping normalized types. Select whole Meyer training pairs of the same weapon with trigger support and Jaccard at least 0.07. Rank the helper evidence deterministically and require the complete addition to fit 384 tokenizer tokens. Keep the final unaltered German query in every prompt. On an empty lookup use the exact plain prompt. All 392 prompts were frozen at once. Rebuild and audit took place before generation. [Source card](../../../data/expanded.md) · [Atlas](../ATLAS-operator26-20261226-01/report.md)

The primary contrast is historical context minus the verified archived plain output. Each condition keeps all 98 outcomes. An interrupted glossary allocation reported at least 74 local rows. A subsequent training-example allocation reported at least 59. Infrastructure loss prevented encrypted return of both files. Both failed conditions count as 98 unavailable outcomes on their original attempts, with unknown truncation. After confirming that neither attempt had returned predictions, we ran each missing condition again from the frozen inputs. Each return is isolated, with identical frozen input and decoding. The order of successful packets was historical, glossary, training example. No predictions were carried over from failed allocations. The historical comparison was specified before these incidents.

The 96-row check drops the same two shared English eight-word examples from all conditions. This diagnostic followed prompt freeze. The 83-row comparison retains only joint coverage, which selects passages with recoverable evidence. Neither sensitivity changes the system inputs.


## All seven chapters

| Condition | chrF | chrF++ | BLEU | Limit | Empty | Repeated 8-gram | Short | Decode s |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Plain | 63.884 | 62.637 | 37.496 | 0 | 0 | 3 | 0 | 918.2 |
| Glossary | 63.883 | 62.685 | 37.812 | 0 | 0 | 4 | 0 | 1060.6 |
| Training pair | 63.962 | 62.625 | 36.329 | 0 | 0 | 4 | 0 | 1236.8 |
| Historical | 62.398 | 60.926 | 30.916 | 2 | 0 | 9 | 0 | 1261.6 |

| Contrast | Paired chrF difference [95% interval] | Leave-one-chapter range |
|---|---:|---:|
| Glossary minus Plain | −0.00015 [-0.612, +0.684] | -0.207 to +0.394 |
| Training pair minus Plain | +0.079 [-0.648, +1.000] | -0.102 to +0.610 |
| Historical minus Plain | -1.486 [-2.785, +0.350] | -1.802 to -0.791 |
| Historical minus Glossary | -1.486 [-3.085, +0.030] | -1.752 to -0.585 |
| Historical minus Training pair | -1.565 [-2.723, -0.628] | -1.716 to -0.922 |


## Sensitivity

**Common exclusion of English overlap (96)**

- Glossary minus Plain +0.012 [-0.609, +0.694]
- Training pair minus Plain +0.068 [-0.662, +0.999]
- Historical minus Plain -1.509 [-2.800, +0.346]

**All evidence types available (83)**

- Glossary minus Plain -0.018 [-0.595, +0.640]
- Training pair minus Plain -0.028 [-0.694, +0.928]
- Historical minus Plain -1.627 [-2.979, +0.423]

## Action screens

| Condition | Actor | Edge | Direction | Action |
|---|---:|---:|---:|---:|
| Plain | 53 / 5 | 0 / 12 | 3 / 2 | 0 / 18 |
| Glossary | 53 / 5 | 0 / 11 | 3 / 2 | 0 / 21 |
| Training pair | 53 / 5 | 0 / 13 | 1 / 6 | 0 / 18 |
| Historical | 53 / 5 | 0 / 12 | 3 / 2 | 1 / 20 |

Counts show possible missing / added cues. Lexical screens overcount paraphrases and miss variant spellings, polarity, argument changes and reversals. The short-output flag uses a target/source word ratio below 0.4. Repetition means a repeated eight-word sequence within one prediction. A cap marks exhaustion of the output allowance, even when the passage seems complete. Keep every flagged case in all primary comparisons.


### Protocol and replay

Exploratory English translation, 98 of 98 development passages across seven chapters. Score all passages together using SacreBLEU 2.5.1 default chrF. Paired chapter sampling with replacement uses seed 42, seven draws per replicate and 10,000 shared replicates. Each draw recomputes corpus chrF. Show percentile limits and all seven delete-one estimates. With seven groups the tails depend on chapter composition. No multiplicity correction.

Meyer 1570, transcribed by Michael Chidester, translated by Rebecca L. R. Garber (HEMA Bookshelf, 2023), CC BY 4.0 for the two credited text columns. Use the fixed 484 training and 98 development pairs with the original grouping. Retain the split and rights information. [Meyer data card](../../../data/phase1.md)

The sole development reference favors one translator's wording. No held-out evaluation or model selection. Prompt construction used source information plus permitted training evidence. English development references entered scoring and frozen sensitivity checks only. Training reuse can survive an eight-word exclusion. All generated text, reader materials, prompt records, retrieved text and weights are in the private research archive.

Qwen3-4B at `1cfa9a7208912126459214e8b04321603b3df60c` with the original one-epoch adapter, NF4 double quantization, BF16 computation and greedy decoding, seed 42. Adapter SHA-256 `a317cdb2b6c25832040447dd56efd91037729672ea68d41915e1794986a1f384`. Retain the original no-thinking user template and 896 new-token ceiling. Single offline H100 80 GB. Torch and Transformers were checked against the archived QN package list. Use the same frozen dev IDs in source order. [Adaptation](../QDUEL-01/report.md) · [Control methods](../Meyer-Op26/report.md)

The combined ATLAS-MT and SPELL worker receipts total 159.93 GPU minutes including setup, return and losses. This number is shared across the reports. Decode seconds are sums of row timers and exclude setup and return. Existing quota, one GPU at a time, weight 1. Initial cloud allocations were interruptible. All new scored conditions ran in the standard guaranteed pool. No paid expansion or automatic inference retry. No published cost rate. Archived control costs are historical and excluded from this total. H100 timing differences across workers are not controlled throughput comparisons.

Run from repository root with the pinned evaluation environment. First run the aggregate check. For independent full scoring place 98 locally authorized JSON lines in original alignment order with fields `id`, `chapter`, `en` and `systems`. The latter maps each aggregate arm code to its predicted string. Empty rows count. Reuse the same IDs in both systems for every paired comparison. The custodian retains the predictions and split bindings. The public check verifies aggregate arithmetic and file hashes. The private command verifies the ordered ID, chapter and reference digest, then recomputes chrF, chrF++, BLEU, the paired differences, chapter intervals and leave-one-chapter estimates.

For the sensitivity panels, supply an optional `include` object on every row with boolean fields `without_shared_english` and `covered_all`. Each true value includes that passage in the named panel. The replay verifies each ordered mask against its recorded digest. Without masks it checks the full panel and explicitly skips the sensitivity panels.

```sh
d=research/runs/ATLAS-MT-AS-20261228-01
python3 "$d/verify.py"
python3 "$d/replay.py" "$AUTHORIZED_ROWS"
```

[Aggregate results and evidence hashes](aggregates.json) · [Checksums](SHA256SUMS) · [Replay](replay.py) · [Validation](verify.py)

### Review

Reported by AngrySigma/AngrySigma on 28 December 2026 UTC. Independent metric verification, two private readings and adjudication pending. Preserve conflicting readings and allow abstentions. Automatic scores alone cannot determine who moves, where an attack lands or which edge is used. Readers should prioritize disagreement in actor, direction, edge, target, missing actions and uncertain interpretations. No reader annotations have been scored.


Board conditions: ATLAS-MT-AS-20261228-01-glossary, ATLAS-MT-AS-20261228-01-meyer, ATLAS-MT-AS-20261228-01-ref, ATLAS-MT-AS-20261228-01-glossary-interrupted, ATLAS-MT-AS-20261228-01-example-interrupted, ATLAS-MT-AS-20261228-01-glossary-draft, ATLAS-MT-AS-20261228-01-closed-setup

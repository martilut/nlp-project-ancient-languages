# ASTRA · How does high-reasoning Astra compare with adapted Qwen on Meyer?

ASTRA-AngrySigma-20261225-01 · AngrySigma · 25 December 2026 UTC · exploratory development · translation run complete · independent review pending

**Astra translated all 98 passages and scored 50.66 chrF.** Qwen3-4B scored 44.69 before tuning and 63.88 after one epoch on 484 Meyer pairs. GLM scored 52.09 despite seven empty responses. These scores measure agreement with one English translation by Rebecca L. R. Garber. They cannot establish which system better preserves the actions in the German instructions.

## All 98 development passages

| System | Nonempty | chrF | chrF++ | BLEU | Flagged | Astra minus system, chrF [95% interval] |
|---|---:|---:|---:|---:|---:|---:|
| Qwen3-4B base | 98 | 44.69 | 42.93 | 14.83 | 4 | +5.98 [3.71, 7.29] |
| Astra high | 98 | 50.66 | 48.92 | 20.43 | 0 | — |
| GLM 5.3 Flash first pass | 91 | 52.09 | 50.52 | 23.26 | 7 | −1.43 [−4.08, −0.12] |
| Qwen3-4B tuned | 98 | 63.88 | 62.64 | 37.50 | 1 | −13.22 [−14.13, −11.77] |

The primary comparison retains every first attempt. [QDUEL-01](../QDUEL-01/report.md) supplied the two Qwen conditions. [B2](../B2-AngrySigma-20261223-01/report.md#failures-and-changes-to-the-protocol) reconstructed the seven empty first answers from the original run record. No retry text enters these scores. Flags are automated screening results. Astra had no detected repetition, copying or language alerts. The client exposed no reliable truncation indicator.

**Coverage matters.** In a post hoc comparison restricted to the 91 passages with two nonempty answers, GLM scored 55.11 and Astra 50.64. Astra minus GLM was −4.47 [−5.69, −3.81]. This subset drops all seven GLM failures and changes the question. Use the full table for the primary comparison.

## What was measured

- [Frozen development data and attribution](../../../data/phase1.md) · [Plan before generation](PLAN.md) · [Reproduction](REPRODUCE.md) · [Exact estimates](scores.json) · [Private file digests](artifacts.sha256).
- The requested model was `gpt-6.3-astra` with high reasoning in Codex CLI 0.179.0. Each German passage started a fresh ephemeral session in an empty directory. The user instruction matched the raw QDUEL-01 wording. The client also supplied its own instructions and a tools prohibition. All 146 records show exactly one final message and no tool events. No references, examples, retrieval, test requests or prior translations entered the prompts.
- Retained the first three operational pilot translations. No retries, timeouts or empty Astra answers. The client wall limit was 180 seconds per call with up to two concurrent calls and a two-hour overall budget. Development took 14.38 wall minutes including the pilot pause. CLI usage totaled 752,082 input tokens including 572,800 cached, and 40,572 output tokens including 24,879 reasoning tokens. These counts include client overhead. Existing account access, no additional purchase. Server hardware, precision, seed, tokenizer, exact checkpoint and per-call costs were unavailable.
- The separate [source sensitivity protocol](../B2-AngrySigma-20261223-01/source-plan.md) contributed 24 fresh originals and 24 one-token edits. All 48 returned text in 5.29 wall minutes. Their blinded worksheet awaits review. None enters the scores. Possible pretraining overlap remains unresolved. After completion a local scheduler repeated offline scoring until unloaded. It reused saved records and made no further model calls.
- Corpus chrF, chrF++ and mixed-case 13a BLEU use SacreBLEU 2.5.1. The paired chapter bootstrap draws seven chapters with replacement 10,000 times at seed 42. Every leave-one-chapter comparison retained the same sign. Intervals describe chapter variation within this book. They exclude generation variability and multiple-comparison adjustments. Removing passages with strict eight- or ten-word train overlap yielded Astra chrF of 50.55 and 50.58 respectively.
- GLM used a different prompt and generation budget. Qwen had different chat formatting and decoding. The comparison cannot isolate reasoning effort, model scale or training exposure. An independent English reference and blinded review of actor, direction and target would help separate wording from interpretation.

## Review requested

Please verify the development digest, event checks, paired differences and treatment of empty GLM answers. AngrySigma holds the private originals. No independent review or merge recorded yet.

Board conditions: ASTRA-AngrySigma-20261225-01

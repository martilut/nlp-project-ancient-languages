# QDUEL-03 · Glossary + retrieval

Exploratory · Meyer development · Garber only · 24 December 2026 UTC · reported, independent review pending

Adds up to two complete short same-weapon examples to the glossary prompt. Train-only German word and character TF-IDF retrieval gave examples on 89 dev passages. Up to 160 whitespace words of examples per prompt. Shared eight-word spans, at least 55% four-gram containment and cosine similarity at or above 0.8 each excluded a candidate.

On all 98 passages the untuned control scored 46.5668 chrF. The final adapter scored **64.0239 chrF**, 62.8474 chrF++ and 38.0407 BLEU. The paired gain was +17.46 chrF with a 95% chapter bootstrap interval of [+14.06, +20.38]. The difference from the published Meyer-01 F1 aggregate was +6.29 chrF. No paired interval is available for F1.

Read the [joint report](../QDUEL-01/comparison.md) for all four runs, failure cases, paired comparisons, compute, limitations and reproduction details. The [full scores](../QDUEL-01/scores.csv) include both overlap exclusions. The [artifact hashes](../QDUEL-01/artifacts.sha256) identify the private outputs.

[Reproduction commands](../QDUEL-01/REPRODUCE.md) · [Training and input code](../QDUEL-01/replay)

Board conditions: QDUEL-03, QDUEL-03-base

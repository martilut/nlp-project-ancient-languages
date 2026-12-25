# QDUEL-04 · Weighted loss + accumulation

Exploratory · Meyer development · Garber only · 24 December 2026 UTC · reported, independent review pending

Original prompt with 1.5× loss on 8,063 selected terminology, direction and anatomy tokens. Four passages per update, normalized by total token weight. This also reduces the updates from 484 to 121 and warmup from 24 to 6. The loss effect cannot be isolated.

On all 98 passages the untuned control scored 44.6861 chrF. The final adapter scored **58.9832 chrF**, 57.7583 chrF++ and 31.5151 BLEU. The paired gain was +14.30 chrF with a 95% chapter bootstrap interval of [+11.76, +15.98]. The difference from the published Meyer-01 F1 aggregate was +1.25 chrF. No paired interval is available for F1.

Read the [joint report](../QDUEL-01/comparison.md) for all four runs, failure cases, paired comparisons, compute, limitations and reproduction details. The [full scores](../QDUEL-01/scores.csv) include both overlap exclusions. The [artifact hashes](../QDUEL-01/artifacts.sha256) identify the private outputs.

[Reproduction commands](../QDUEL-01/REPRODUCE.md) · [Training and input code](../QDUEL-01/replay)

Board conditions: QDUEL-04, QDUEL-04-base

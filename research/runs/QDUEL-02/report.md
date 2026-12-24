# QDUEL-02 · Weapon + glossary

Exploratory · Meyer development · Garber only · 24 December 2026 UTC · reported, independent review pending

Adds a weapon label and up to eight optional terminology hints. After excluding the current passage and close matches, a hint required at least four eligible training passages and 90% English co-occurrence. 91 dev passages received hints. Co-occurrence is a heuristic for alignment.

On all 98 passages the untuned control scored 43.7218 chrF. The final adapter scored **63.1716 chrF**, 61.9530 chrF++ and 37.7096 BLEU. The paired gain was +19.45 chrF with a 95% chapter bootstrap interval of [+15.88, +21.58]. The difference from the published Meyer-01 F1 aggregate was +5.44 chrF. No paired interval is available for F1.

Read the [joint report](../QDUEL-01/comparison.md) for all four runs, failure cases, paired comparisons, compute, limitations and reproduction details. The [full scores](../QDUEL-01/scores.csv) include both overlap exclusions. The [artifact hashes](../QDUEL-01/artifacts.sha256) identify the private outputs.

[Reproduction commands](../QDUEL-01/REPRODUCE.md) · [Training and input code](../QDUEL-01/replay)

Board conditions: QDUEL-02, QDUEL-02-base

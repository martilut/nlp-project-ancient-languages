# CPU-03 · What changed in archived translations after tuning?

Board conditions: study

T12/T13 · [Methods and replay](../../cpu26/README.md) · [Results](summary.json) · 2.17 CPU seconds.

All 392 [Meyer-01](../Meyer-01/report.md) predictions, including length caps, were matched to 98 Garber dev IDs. No QDUEL predictions were available. English rules extract unique tuples per passage for side and body part, edge, action and target, count, and negation. There are 140 reference tuples across 61 IDs. Micro F1 uses exact tuple overlap across all 98 passages.

| System | Found | Matched | Micro F1 | Side matches / 93 | Edge matches / 29 |
|---|---:|---:|---:|---:|---:|
| Qwen base | 150 | 93 | 64.14 | 84 | 4 |
| Qwen tuned | 144 | 125 | 88.03 | 84 | 27 |
| OPUS base | 65 | 31 | 30.24 | 30 | 0 |
| OPUS tuned | 127 | 99 | 74.16 | 67 | 23 |

Qwen matched the same number of side relations while producing fewer unmatched ones. Its edge gain accounts for 23 of 32 additional matches. Sentence chrF versus tuple F1 Spearman correlation for tuned Qwen is 0.054 on the 61 reference-bearing passages. Wording changes can drive both metrics. There are only two reference action-target matches and three negations. These rules miss synonyms, repeated events, ordering and actor identity. No expert accuracy estimate follows.

443 German edit candidates across seven categories include 272 direction changes from 62 passages. The same nearest training passage was returned after 93.01% of direction edits with word TF-IDF and 98.16% with character TF-IDF. These are retrieval results. We did not translate altered passages. Some edits are implausible or nontechnical, and unchanged retrieval can be appropriate.

# Q4-CF-local-01 · Does Qwen change direction when the German changes?

Board conditions: study

28 December 2026 · local-coordinator · exploratory · synthetic edits · no expert labels

[Design](../../colab28/PLAN.md) · [Replay](../../colab28/README.md) · [Counts](summary.json) · [Shared models, resources and hashes](../Q4-HOLD-local-01/report.md)

We translated 443 modified passages from 90 development sources twice, once before and once after full Meyer tuning. We paired each with the model's original output. Across 272 directional edits from 62 sources the old English side count fell and the opposite count rose on 231 edits before tuning (84.9%) and 232 after (85.3%). Of these, 213 met the criterion in both conditions, 19 gained it, 18 lost it and 22 met neither. Weighting each source equally gave a change of +0.59 percentage points. Neither contrast establishes a reliable improvement.

The six other edit classes measure output change only. All 443 edited translations changed before training and 441 changed after. No edited outputs were blank. Original rows lack exact generated lengths. One legacy flag occurred for a tuned action edit. True cap counts are unknown. No cases were dropped. The toy count rule can match the wrong movement, and repeated edits share a passage. This is a different panel from the seven screened OPUS cases. Review direction, participants and plausibility before drawing semantic conclusions.

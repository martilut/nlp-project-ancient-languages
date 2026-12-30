# Q4-HOLD-local-01 · Qwen3-4B and Oberhau

Board conditions: Q4-HOLD-local-01-base, Q4-HOLD-local-01-full, Q4-HOLD-local-01-oberhau-excluded, Q4-HOLD-local-01-oberhau-matched, Q4-HOLD-local-01-oom

28 December 2026 · local-coordinator · exploratory · Meyer dev · Garber only

[Design](../../colab28/PLAN.md) · [Replay](../../colab28/README.md) · [Counts and hashes](summary.json)

| Training | chrF | BLEU | Empty | Capped |
|---|---:|---:|---:|---:|
| qwen-base | 45.929 | 16.216 | 0 | unknown |
| qwen-full | 56.677 | 28.917 | 0 | unknown |
| qwen-oberhau-excluded | 56.376 | 28.158 | 0 | 0 |
| qwen-oberhau-matched | 55.686 | 27.609 | 0 | 0 |

| Family | Removed | Eligible | Full hits | Excluded hits | Matched hits | Lost | Gained |
|---|---:|---:|---:|---:|---:|---:|---:|
| oberhau | 42 | 12 | 9 | 5 | 9 | 4 | 0 |

Lost and gained compare exclusion against matched deletion on the same passages. The full model uses more examples. A single seed, overlapping chapters and small panels limit inference. Review IDs in the paired counts identify disagreements. Human adjudication pending.

Exclusion lost four target cues despite raising corpus chrF by 0.69 relative to the matched arm. Both deletion arms have 442 passages. Full tuning increased target hits from 3 to 9, but also increased off-family uses of high or overhead from 12 to 25 out of 86. Contextual correctness is unresolved. The 12 target passages are too few for a strong generalization claim.

A100 allocation timed out and L4 requests were canceled without an assignment. The authorized fallback used a second T4 for this and Q4-CF. These are Q/V adapters with FP16 frozen weights, not a replication of the higher-scoring NF4 all-projection recipe. The base and full stages, including edits, finished in 3,196 runner seconds. The first excluded fit failed during backward propagation after at least 200 passages. No predictions from this attempt were used. A fresh run completed both deletion arms in 1,159 seconds using target-only logits and expandable segments. See the replay notes for the memory and cap changes. Cap counts for baseline and full are unknown. Both completed deletion arms recorded token lengths and stayed below the boundary.

Colab displayed 68.08 units before Qwen and 66.37 at release, shared with the edit experiment. No active assignments remained. Timing excludes some setup and the failed attempt. Outputs and adapters are held privately by the local coordinator. Independent review requested.

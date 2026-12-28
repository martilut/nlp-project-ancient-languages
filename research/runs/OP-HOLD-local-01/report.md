# OP-HOLD-local-01 · OPUS and five terminology families

Board conditions: OP-HOLD-local-01-full, OP-HOLD-local-01-oberhau-excluded, OP-HOLD-local-01-oberhau-matched, OP-HOLD-local-01-ochs-excluded, OP-HOLD-local-01-ochs-matched, OP-HOLD-local-01-sterck-excluded, OP-HOLD-local-01-sterck-matched, OP-HOLD-local-01-winden-excluded, OP-HOLD-local-01-winden-matched, OP-HOLD-local-01-schwach-excluded, OP-HOLD-local-01-schwach-matched, OP-HOLD-local-01-first

28 December 2026 · local-coordinator · exploratory · Meyer dev · Garber only

[Design](../../colab28/PLAN.md) · [Replay](../../colab28/README.md) · [Counts and hashes](summary.json)

| Training | chrF | BLEU | Empty | Capped |
|---|---:|---:|---:|---:|
| opus-full | 47.919 | 20.722 | 0 | unknown |
| opus-oberhau-excluded | 46.273 | 19.490 | 0 | unknown |
| opus-oberhau-matched | 46.118 | 20.127 | 0 | unknown |
| opus-ochs-excluded | 45.771 | 19.254 | 0 | unknown |
| opus-ochs-matched | 46.614 | 19.790 | 0 | unknown |
| opus-sterck-excluded | 43.497 | 17.964 | 0 | unknown |
| opus-sterck-matched | 44.498 | 18.096 | 0 | unknown |
| opus-winden-excluded | 47.197 | 20.387 | 0 | unknown |
| opus-winden-matched | 47.902 | 20.530 | 0 | unknown |
| opus-schwach-excluded | 46.547 | 20.865 | 0 | unknown |
| opus-schwach-matched | 44.639 | 20.212 | 0 | unknown |

| Family | Removed | Eligible | Full hits | Excluded hits | Matched hits | Lost | Gained |
|---|---:|---:|---:|---:|---:|---:|---:|
| oberhau | 42 | 12 | 11 | 5 | 12 | 7 | 0 |
| ochs | 31 | 13 | 13 | 13 | 12 | 0 | 1 |
| sterck | 126 | 12 | 4 | 0 | 3 | 3 | 0 |
| winden | 54 | 6 | 6 | 3 | 6 | 3 | 0 |
| schwach | 25 | 4 | 0 | unknown | 1 | 1 | 0 |

Lost and gained compare exclusion against matched deletion on the same passages. The full model uses more examples. A single seed, overlapping chapters and small panels limit inference. Review IDs in the paired counts identify disagreements. Human adjudication pending.

Oberhau cue loss (5/12 vs 12/12) echoes #57, which observed 6/12 vs 12/12. Differences in batched decoding, device and library versions preclude exact replication. Ochs kept all 13 hits, so the drop varies by family. Sterck and Schwach have weak controls. The frozen matcher finds 33 residual substring alarms for Winden and three for Schwach. These arms test operational family labels only. English cue prevalence and other content also change with deletion.

The first T4 attempt failed before step one when a JSON key was read as an integer. The corrected trial started fresh. The runner logged 665 seconds for 11 fits and 1,078 translations, with no empty outputs. Colab balance changed by 0.29 units including setup and release. A previous L4 allocation request stalled without an assignment. The initial T4 setup reported unrelated Gradio and Diffusers dependency warnings. No other workflows used this disposable environment. All results are self-checked pending external review.

The original flags did not count final-slot forced EOS. Raw token lengths were not archived. True cap counts are unknown for all arms, represented by null. Original flags remain separate for audit only. Future runs save lengths through first EOS including forced termination. Scores include all original outputs.

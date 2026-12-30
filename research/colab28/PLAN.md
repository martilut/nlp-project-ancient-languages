# Meyer matched deletion and synthetic edits

Local-coordinator, 28 December 2026. Registered Q4-HOLD, OP-HOLD, Q4-CF. Exploratory, one seed (42). One Colab GPU at a time, 30 existing units total, no purchases. Stop on nonfinite training, mismatch or projected excess. Train and development only. No human labels. The sole reference is Garber.

Reuse the TERM-FT matcher at 5aec082. Exclude all German family passages versus the same number of matched nonfamily passages in the same chapters. Compare excluded minus matched English cue hits on source-family development rows with the cue in Garber. Also count off-family hits and report corpus metrics on all 98. Full training is a descriptive anchor. Deletions change update count relative to full. Check remaining substring alarms. This is a lexical intervention, not removal of all concept knowledge.

OPUS uses Oberhau, Ochs, Sterck, Winden and Schwach, selected with development support known. One shared full fit and ten separate deletion fits. Qwen uses Oberhau, full, excluded and matched plus an untuned baseline. Each model starts fresh. Greedy generation in batches of 16 for OPUS and 8 for Qwen sorted by source length, cap 896. No claim of exact H100 replication.

Use all 443 CPU-03 edits with Qwen base and full. Reuse original development outputs. Primary diagnostic on 272 directional edits is a decrease in old-side word count AND increase in new-side count. Separately report any text change, caps and blanks by edit class. Edits share passages and have no expert validation. No comparison to the independently screened seven-item OPUS panel.

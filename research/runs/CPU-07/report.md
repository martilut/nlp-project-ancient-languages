# CPU-07 · Separate style and technical wording

Board conditions: study

27 Dec 2026 · local-coordinator · exploratory CPU replay · train/dev only

Compare parallel score changes after pronoun and term masking with archived base and tuned predictions. Document limitations.

Qwen gained 13.00 chrF. Pronoun mapping reduced the gap to 10.69, and removing terminology as well left 8.82. OPUS retained 16.84 of 20.55. Pronouns can encode roles, so this cannot isolate style causally.

[Full counts](summary.json) · [Methods, inputs, verification and limitations](../../terms27/README.md)

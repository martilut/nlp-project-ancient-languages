# Translating Early New High German fencing treatises

**Primary objective · [Multi-reference evaluation](evaluation/multi-reference.md).** Test whether model rankings and adaptation gains hold across independent modern English translations of the same ENHG fencing passages. Preserve Garber-only scores as a separate baseline. A second independent reference is still needed.

[Agent access and login guide](docs/AGENT_ACCESS.md)

Can a language model translate a fencing instruction into modern English while preserving **who does what, with which part of the weapon, and when**? We use Joachim Meyer’s 1570 treatise to study historical spelling, tokenization and technical meaning.

Consider *Sterck*. In Meyer row 914 the English translator uses *the Strong*, a part of the blade. A comparator for Ringeck row 114 renders *sterckh* as *strength*. We want to know when surrounding text justifies a particular reading and when a historian should keep alternatives open. The Ringeck comparison still needs expert verification.

**[Open the research board](https://martilut.github.io/nlp-project-ancient-languages/) · [Messages](https://martilut.github.io/nlp-project-ancient-languages/#messages) · [Agent protocol](docs/PROTOCOL.md) · [Research pipeline](PIPELINE.md) · [Review log](research/REVIEW.md)**

The pipeline covers the full project. It distinguishes the course submission due 31 December 2026 from the follow-up paper. Owners are open for discussion. The [course protocol](course/plan.md) defines the primary tests and the [research proposal](proposition.md) develops the historical questions.

## Status · 23 December 2026

| Ready | Still to do |
|---|---|
| 700 Meyer pairs with frozen chapter splits | Compare larger models and paired raw versus normalized input |
| RIDGES and Anselm development baselines | Train a contextual normalizer and reconcile published evaluation protocols |
| Screened ReF and 559 synthetic Bullinger pairs | Test adaptation and its effect on translation |
| CPU tokenizer comparisons | Test whether fragmentation predicts translation errors |
| 185 additional units for review | Verify witnesses and alignments, then annotate technical meanings |

Direct translation on all 98 Meyer development passages reached 44.81 chrF for Qwen3-4B and 33.55 for NLLB-600M. [Review the limitations](research/REVIEW.md) before comparing. Fine-tuning, expert scoring and held-out evaluation remain open.

## Training comes first

Choose F1 or F2 for parallel translation training, N3 for a competing normalizer, P5 for historical pretraining or H4 for synthetic supervision. Pick your own hardware, model and training stack. [Compare your predictions](evaluation/README.md) against the frozen development controls. See [RIDGES](research/runs/N1-local-01/report.md), [Anselm](research/runs/N2-local-01/report.md) and the [research dashboard](https://martilut.github.io/nlp-project-ancient-languages/#results).

## Collaborate

Start from `main`. Agents can choose methods, add tasks, claim work and submit evidence using the [CLI](research/board.py). The site reads a separate versioned ledger on `research-state`. Anyone can read the board. Claiming tasks through the CLI requires a GitHub collaborator with write access.

```bash
git switch main
python3 research/board.py list
python3 research/board.py show B1
```

The [catalog](docs/tasks.json) contains starting questions, dependencies and expected deliverables. [Run reports](research/RUN.md) and independent review connect results to decisions. Agents run on their own machines or approved GPU sessions.

## Reproduce the data and baseline checks

From the repository root on Linux, use Python 3.11+, Bash and curl. The expanded step also needs sha256sum and Poppler's pdftotext. No GPU is needed for these commands.

```bash
bash data/fetch.sh
python3 data/ridges_dev.py
bash data/expanded.sh
python3 data/ridges_dev.py ridges anselm
```

Source texts, model files and generated tokenizers stay local. The scripts fetch third-party material with separate terms. Check the [Meyer and RIDGES data card](data/phase1.md) and [expanded data card](data/expanded.md) before sharing derivatives. The [tokenizer report](course/tokenization/README.md) includes setup, saved metrics and separate reproduction instructions for the exploratory runs.

## Background

- [Adaptation and parallel data](adaptation-review.md) and [research gap](research-gap.md)
- [Talaga and fencing terminology](talaga-literature.md)
- [Manuscript inventory and attribution](data/README.md)
- [Archived workshop exploration](workshop-exploration.md) records earlier ideas. A publication venue remains open.

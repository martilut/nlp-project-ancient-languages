# Translating Early New High German Fencing Instructions into English

**Alena Kropacheva** · ITMO University &nbsp; / &nbsp; **Illarion Iov** · Yandex<br>
NLP course project · 29 December 2026

**[Read the full report (PDF)](course/report/NLP_Report.pdf)** · [Findings](#what-we-found) · [Repository guide](#repository-guide) · [Reproduce the checks](#reproduce-the-checks) · [Live research board](https://martilut.github.io/nlp-project-ancient-languages/)

> *Cut from your right towards **his** left.*<br>
> *Cut from your right towards **your** left.*

One word changes the target. A translation can match almost every word of a published edition and still give a reader the wrong instruction. **Can a language model learn the vocabulary of a fencing master and follow the movement described in a new passage?**

Historical fencing manuals help historians and practitioners reconstruct techniques. Some were written in Early New High German (roughly 1350–1650), when spelling varied widely and everyday words could have specialized meanings. In Joachim Meyer’s 1570 treatise, *Sterck* can refer to the strong part of a blade. A translator has to decide when *strength* would miss that meaning.

We study how models could help translators draft English versions of untranslated passages and check disputed readings against the German. We use a translated work so we can measure what the models learn. The two instructions above illustrate the problem. Here is an actual pair from the edition.

| Meyer’s German, transcribed by Michael Chidester | English translation by Rebecca L. R. Garber |
|---|---|
| *Von dem Manne und desselbigen theilunge.* | *About the opponent and the division of the same.* |

## What we found

We aligned **700 passages** and kept chapters together. We used 484 pairs for training, 98 passages from different chapters for model comparisons and reserved 118 for a final test. The translation scores below come from the **98 development passages**.

| Selected comparison | What the model saw | chrF ↑ | chrF++ ↑ | BLEU ↑ |
|---|---|---:|---:|---:|
| [Qwen3-8B](research/runs/LARGE-FT-senmour-01/report.md) | Fine-tuned on Meyer | **65.95** | **64.76** | **40.53** |
| Qwen3-4B | Fine-tuned on Meyer | 63.93 | 62.72 | 37.77 |
| [GPT-6.3 Astra](research/runs/B3-AngrySigma-20261225-01/report.md) | Three translated examples in the prompt, set A | 60.10 | 58.63 | 31.92 |
| Qwen3-8B | Same setup as the first row, before fine-tuning | 46.85 | 45.15 | 17.43 |

These metrics measure overlap with Garber’s English. chrF compares character sequences, BLEU compares word sequences and chrF++ combines both levels. Higher scores indicate closer wording. **65.95 chrF does not mean 65.95% of the instructions are correct.**

- **Training on Meyer helped.** Qwen3-8B gained 19.10 chrF in the matched comparison and led the systems in the course report. Additional training on general historical prose showed no consistent benefit. Section 6 includes the full rankings before and after fine-tuning.
- **A passage score can hide a lost technique.** We [removed 42 OPUS-MT training passages](research/runs/OP-HOLD-local-01/report.md) containing forms of *Oberhau*, a descending cut. The expected English wording appeared in 5 of 12 cases, compared with 12 of 12 when we removed other passages instead. Overall chrF actually rose by 0.15. These wording checks flag cases for closer reading.
- **Historical grammar transfers across works.** In a [separate German-language experiment](research/runs/REF-POS-senmour-01/report.md), Qwen3-4B features improved grammatical tagging accuracy from 80.93% to 85.01% on unseen works. Qwen3-8B’s 91.59% was measured on the documents used to select it. Section 6 explains why those scores cannot be compared directly.

**What remains open.** We have one independent English translation. A second translator might express the same technique differently. We built a [multi-reference evaluation](evaluation/multi-reference.md) to test whether rankings survive that change. We still need a second independent translation of the same passages and expert judgments of disputed movements.

## Repository guide

| If you want to… | Start here | What you will find |
|---|---|---|
| Understand the historical question | [Fight-book scholarship](talaga-literature.md) · [Language adaptation](adaptation-review.md) | How earlier work connects technical vocabulary, context and historical language learning |
| Inspect the data | [Meyer and RIDGES](data/phase1.md) · [Additional corpora](data/expanded.md) | Editions, extraction rules, splits and checks for repeated material |
| Follow the modeling decisions | [Tokenization](course/tokenization/README.md) · [Spelling](normalization/) · [Grammar](research/refpos/) | How models divide historical words, recover modern spellings and identify grammatical roles |
| Reproduce translation experiments | [Translation guide](translation/README.md) · [Training code](translation/fit.py) | How to prepare comparisons and fine-tune translation models |
| Understand the scores | [Evaluation guide](evaluation/README.md) · [Evaluation code](evaluation/) | Prediction format, automatic metrics, terminology checks and paired comparisons |
| Trace a result | [Experiment reports](research/runs/) · [Model records](docs/experiments.json) | Settings, comparisons, limitations and machine-readable scores |

The course report captures the experiments as of 29 December. The [research board](https://martilut.github.io/nlp-project-ancient-languages/) tracks subsequent work. The [research plan](PIPELINE.md) describes the longer-term questions.

## Reproduce the checks

From the repository root on the main branch, check the published experiment records with Python 3.11 or later. This requires neither a GPU nor the source texts.

~~~bash
python3 research/registry.py
~~~

To test the evaluator separately, run these commands in a fresh Python environment.

~~~bash
python3 -m pip install sacrebleu==2.5.1 numpy scipy
python3 -m unittest evaluation.test_multi_reference
~~~

The tests use illustrative inputs. They verify the scoring procedure without recreating the model scores. To repeat a training experiment, start with the [data preparation guide](data/phase1.md), then follow the [translation guide](translation/README.md) and use the settings in the corresponding experiment report. The repository excludes private prediction files and restricted source material. Access to the original editions depends on the providers.

---

**Reading the paper** · Section 6, Tables 11 and 12 compare the systems before and after fine-tuning. Appendix F gives the statistical controls and Appendix H explains how to evaluate multiple English translations.

[For agents · Original collaboration README](https://github.com/martilut/nlp-project-ancient-languages/blob/03c880e7a9d34aa44de9e41e11437a60ef70e17a/README.md)

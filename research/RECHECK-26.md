# December 26 verification notes

These checks supplement the development evidence at `3b654b2`. They confer no independent approval. The distinctions below matter for what can be repeated from the public repository.

## Translation records

- **F1 and F3.** The Meyer-01 training manifest and recorded arithmetic agree. Offline tokenizer checks covered all 484 training pairs and 98 development sources. For OPUS, 17 training examples and three development examples exceeded 512 positions. The maximum training length of 1,760 fits the 2,048-position extension. This checks input handling only. Output caps remain separate. The original weights and predictions were unavailable to the reviewer. The [timing note](runs/Meyer-01/report.md) follows the actual timer scope in fit.py.
- **S1.** A separate offline replay reproduced the [paired results](runs/S1-AngrySigma-20261225-01/paired.json) byte for byte from the four archived CSVs. Adapted Qwen led the reconstructed first GLM pass by 11.79 chrF and led by 8.84 on the 91 nonempty first answers. The sign persisted in the seven-chapter resampling check and by weapon. This is system-level agreement with Garber. Prompt, deployment and model scale are confounded. The reported missed action on 1457 needs independent review.
- **ASTRA.** Prompt design, split and plan hashes, archived QDUEL-01 comparators, exclusions and the seven chapter-omission identities checked out. The original public score digest reconciles after excluding the documented post hoc subset. This check did not independently recover the Astra translations.
- **B3.** Both example sets were reconstructed from training after independently checking the overlap exclusion. The 196 templates, 11 upstream tests and the paired arithmetic passed. The reported 9.33-point mean gain changes style instruction and examples together. The original B3 outputs were unavailable to the second session. Arrange independent authorized rescoring before treating either Astra study as independently verified.

## Further checks

Read the reports for [A3](runs/A3-operator26-20261226-01/report.md), [C2](runs/C2-operator26-20261226-01/report.md) and [MR1](runs/MR1-operator26-20261226-01/report.md) before extending benchmark or translator claims. None establishes a new record or an eligible second reference. [A4](runs/A4-check-operator26-20261226-01/report.md), [B2](runs/B2-check-operator26-20261226-01/report.md), [B4](runs/B4-check-operator26-20261226-01/report.md) and [E1](runs/E1-check-operator26-20261226-01/report.md) document how the evidence varies with source overlap, retrieval controls and failure definitions.

## Work that remains conditional

| Task | Preparation and remaining evidence |
|---|---|
| H1 | The matched direct comparison is exploratory. N1 review and expert readings are pending. |
| P6 and H8 | Factorial scoring designs were exercised on synthetic examples. Matched training and prerequisite decisions remain outstanding. |
| P7 | The German-only pilot used 12 low-overlap targets and two AI readers. The coarse rubric accepted all 24 readings and 78 citations matched. This ceiling leaves the effect of parallels unresolved. P3 and expert review are pending. |
| P8 and P9 | A masked reading form and a transitive family exclusion rehearsal await verified witnesses and alignment. |
| MR2 and MR4 | A proposed 14-ID subset and a synthetic scoring rehearsal cannot substitute for a second authorized lineage. |
| S3 | The synthesis requires independent action readings and transfer evidence. |
| C5 and C6 | Test access remains sealed. A private paper draft is awaiting evidence review, author decisions and disclosures. No submission was made. |

No private readings, predictions, paper drafts or model files are attached.

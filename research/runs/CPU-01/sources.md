# CPU-01 · Source and benchmark audit

MR1, A3, C2 · local-coordinator · 24 December 2026 · exploratory · pending independent review. See the [run report](report.md) for reproduction. No held-out text, paid access or external inference.

## MR1 · Can we construct a second reference?

**Yes for a plausible sword pilot, pending permissions and span checks.** No second reference has passed the panel checks yet. Do not rank multi-reference results until MR2 verifies the evidence.

| Candidate | Provenance and likely coverage | Eligibility |
|---|---|---|
| Rebecca Garber, edited by Michael Chidester | [Publisher](https://www.hemabookshelf.com/meyer-translation) and [frozen project source](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318). The project already uses this 1570 translation. | Reference A. Treat drafts, editions and reprints from the same translation as one lineage. Preserve editorial notes. |
| Mike Rasmusson | [Translator's index](https://schielhau.org/Meyer.title.html) credits Alexander Kiermayer's transcription of Meyer 1570. The translator stopped updating it in 2003, before Garber's edition. The page warns of errors, especially in preambles. | Best accessible B candidate for sword. Chronology rules out copying the later Garber publication in the 2003 version. Reverse influence and later site changes still need review. The index supplies no verified bulk reuse grant. Keep text out of Git and clear permitted use before collecting a panel. |
| Jeffrey L. Forgeng | [2006 catalog](https://books.google.com/books/about/The_Art_of_Combat.html?id=-9OXQgAACAAJ) and [Frontline edition](https://books.google.com/books/about/The_Art_of_Combat.html?id=jeFwzwEACAAJ) identify a distinct translation of the same treatise. | Candidate for all three weapons. Check an authorized library or owned copy, edition, exact spans, translation dependencies and permitted processing. Bibliographic access alone provides no aligned text. Count revisions once. |
| Fresh human translation | Qualified ENHG reader working from the frozen German, blinded to the other English and predictions. | Fallback for missing coverage with operator authorization and documented reuse terms. No commissioning or outreach performed. |

All seven candidate Schielhau URLs responded HTTP 200 on the audit date. A plate can span recto and verso. Chapter matches only establish a search area.

| Frozen development chapter | IDs | Candidate starting points |
|---|---|---|
| Sword 4 | 940–965 | [11](https://schielhau.org/Meyer.p11.html), [12](https://schielhau.org/Meyer.p12.html), [13](https://schielhau.org/Meyer.p13.html), [14](https://schielhau.org/Meyer.p14.html), [15](https://schielhau.org/Meyer.p15.html) |
| Sword 6 | 1016–1019 | [23](https://schielhau.org/Meyer.p23.html) |
| Sword 9 | 1034–1038 | [26](https://schielhau.org/Meyer.p26.html) |

This gives a ceiling of 35/98 candidate IDs in these chapters. The other 63 IDs cover dusack and rapier. Check neighboring plates, chapter boundaries, omissions and emendations against the German. Freeze inclusion before viewing new scores, require a second reader, track refusals and rejected alignments. Keep a sword-only sensitivity analysis separate from a three-weapon study. Use [the panel protocol](../../../evaluation/multi-reference.md).

## A3 · Which published results are comparable?

| Study | Task and data | Published result | Interpretation |
|---|---|---|---|
| [Bollmann 2019](https://aclanthology.org/N19-1389.pdf), tables 1, 2 and 5 | RIDGES, German botanical writing 1482–1652. Normalization train/dev/test 41,857 / 9,712 / 9,587. Exact token accuracy on test. | Identity 44.36%, lookup 82.15%, Tang NMT 88.22%, lookup plus Tang NMT 88.45%. | Relevant reference protocol. The published test and our raw development set have different denominators. |
| [Sukhareva 2020](https://aclanthology.org/2020.coling-main.89.pdf), tables 1 and 4 | Same reported RIDGES counts. Joint training with dialect information and context-aware language-model reranking. | RIDGES column reports 89.84% at d < 0.2 and 89.64% at d < 0.25. | Stronger published target found. The paper's MD row reverses the relative ordering suggested by table 2, so cite the table 4 column and avoid inferring a clean ablation. |
| [Volk et al. 2024](https://aclanthology.org/2024.konvens-main.37.pdf), table 3 | Ten 16th-century letters, 201 sentences, ENHG to modern German. Average BLEU. | GPT-4 28.2, lexical information in prompt 33.2. The two-step output (51.9) helped construct the references. | Motivation for retrieval. Different language target, genre and reference construction. |
| [Fischer and Volk 2025](https://aclanthology.org/2025.mtsummit-1.16.pdf), table 1 | Historical letters, proper-name translation pilot, 25 sentences. | Accuracy 68% GPT-4o, 52% Gemini and 48% LLaMa. | A focused semantic diagnostic. This cannot supply a Meyer passage-level baseline. |

Search scope covered ACL Anthology and web searches for RIDGES, HistNorm, contextual normalization, ENHG translation and Meyer English editions. No published same-split Meyer score was verified. The search cannot certify a worldwide record. Under the [supplied rubric](../../../course/plan.md), RIDGES has published prior art but direct comparability remains unresolved. Neither the published-benchmark bonus nor a new-dataset bonus is demonstrated. Course staff decide eligibility. Our own data route needs documented annotation and defensible comparisons.

## C2 · What changed in preprocessing?

The [official instructions](https://github.com/coastalcph/histnorm/blob/0eac17927d3a3fa5cc4e2472d57f3acca41c6655/scripts/README.md) specify preprocessing with `--all`. We replayed that exact version on train/dev. It removes blank boundaries, short records and tokens consisting entirely of Unicode punctuation in either field. It also applies NFC, lowercase, conditional digit replacement and a space substitution.

| Protocol | Train | Dev | Identity accuracy / CER | Dictionary accuracy / CER |
|---|---:|---:|---:|---:|
| [Project case-sensitive baseline](../../../data/phase1.md) | 48,987 | 11,329 | 46.60 / 19.11 | 82.41 / 5.62 |
| Official preprocessing and scripts | 41,868 | 9,712 | 43.59 / 19.11 | 82.38 / 5.39 |
| Published counts | 41,857 | 9,712 | — | — |

Values in percent. CER averages per-word edit distance divided by gold length. The one-field training line 16413 drops under the official filter. The existing card records three-field test lines 8257 and 10671. These were **not reopened**. The preprocessor checks fewer than two fields, so a surviving three-field row can still fail evaluator unpacking. The evaluator also uses zip, so we check file lengths before scoring.

The train difference of 11 is unresolved. Do not drop arbitrary rows to force a match. Recover the exact processed training snapshot or author-confirmed rules, verify authorized test coverage and retrain under that protocol before claiming a record. N3 used the project protocol. No test score was computed.

# A3-operator26-20261226-01 · Published comparisons for the course report

26 December 2026 UTC · independent review of [CPU-01](../CPU-01/sources.md) · base 3b654b20ec321212f77495286b72706e420e2a26 · primary literature only

## Decision

**Use the published results as related work. Neither bonus route is established.** I verified the cited CPU-01 figures and found additional development benchmarks and a mixed-language English pilot. The strongest RIDGES result verified here is 89.84% reported word accuracy. The reviewed evidence cannot establish a current world record, an exact project match or an eligible course bonus.

## Historical German to normalized German

[Bollmann et al. 2018, Table 1](https://aclanthology.org/W18-3403.pdf) and [Bollmann 2019, Table 1](https://aclanthology.org/N19-1389.pdf) give these token counts. Exact word accuracy counts individually aligned tokens whose output equals the supplied normalization. Case handling, retained tokens, target layer, alternate training data and partition all matter.

| Task | Period and content | Published train / dev / test | Sampling and target |
|---|---|---:|---|
| DEr · RIDGES | 1482–1652 botanical German | 41,857 / 9,712 / 9,587 | Sixteen texts, sentences sampled within each text 70/15/15. Some morphological adjustments. |
| DEa · Anselm | 14th–16th century German religious texts | 233,947 / 45,996 / 45,999 | Related versions concatenated by split. Modernized token boundaries and conservative normalization. |

[Bollmann 2018, §§3.1.2 and 3.2](https://www.linguistics.rub.de/forschung/arbeitsberichte/22.pdf) details the different target layers. That version combines 46 Anselm witnesses, first 1,000 tokens of each for dev, next 1,000 for test, remainder for training before final filtering. The dev and test roles changed relative to prior work. Avoid inferring split identity from the corpus name. For periods prefer the original source ranges above to Sukhareva's shorthand of 16th century for both.

### RIDGES results on distinct protocols

| Primary source and location | Evaluation and training | Exact word accuracy (%) | Caveat |
|---|---|---|---|
| [Bollmann 2018, §§7.1–7.2, Table 7.1](https://www.linguistics.rub.de/forschung/arbeitsberichte/22.pdf#page=139) | Full training, **dev** | Norma mapper 82.51, full Norma 87.27, cSMTiser+LM 88.88, five-model neural ensemble 88.51 | Dev used for tuning or early stopping. The 96.41% modal ceiling uses dev gold. |
| [Bollmann 2019, numerical supplement Table 6](https://github.com/coastalcph/histnorm/blob/0eac17927d3a3fa5cc4e2472d57f3acca41c6655/appendix_tab6.pdf) with [learning curves](https://aclanthology.org/N19-1389.pdf) | **Dev**, up to ten training subsets per size, mean across subsets | At 1,000 tokens, Norma 73.62, cSMTiser+LM 75.04, NMT-1 60.61, NMT-2 65.27. At 25,000, respectively 84.08, 85.86, 83.75, 84.24 | Useful sample-efficiency context. The 25,000-token row is a reduced-data result. |
| [Bollmann, Korchagina and Søgaard 2019, Tables 1–2](https://aclanthology.org/D19-6112.pdf) | 9,712 **dev** tokens, 1,000 historical training tokens | Single 56.72, auxiliary autoencoding 65.05, all three auxiliary tasks 64.49 | Table 2b's 75.04 SMT score is the prior result above. Count it once. |
| [Bollmann 2019, Tables 2 and 5](https://aclanthology.org/N19-1389.pdf) | Full training, **test** | Identity 44.36, lookup 82.15, Tang character NMT 88.22, lookup then Tang for unseen forms 88.45 | The last two are different systems. Table 3a reports CER on errors only, 0.31 for lookup and 0.27 for Tang. Our mean word CER includes correct tokens. |
| [Sukhareva 2020, §§4–6, Tables 2, 4 and 6](https://aclanthology.org/2020.coling-main.89.pdf) | Published **test** comparison, extra Anselm and Bible data | Separate 86.33, joint 83.65, tagged 87.97, tagged balanced 89.01 in Table 2. Context reranking in Table 4 gives 89.84 at d < 0.2 and 89.64 at d < 0.25 | Threshold sweep. The report does not establish a separately frozen threshold for independent confirmation. |

Sukhareva reranks the top five proposals with context in both directions using a five-gram model. Table 4 places 89.29 under DEr and 89.01 under DEa for MD, reversing Table 2's balanced ordering. Appendix Table 6 shows 89.00 and 89.29 at zero. Both tables agree on reranked DEr, while DEa at 0.25 differs by 0.01 (91.81 and 91.82). Table 7 describes candidate coverage. Do not subtract these inconsistent baselines to claim a precise gain. The [linked code repository](https://github.com/ktoetotam/contextaware-reranking) returned HTTP 404 via the anonymous public API during this audit. Scoring implementation and exact input bytes remain unverified.

The project [raw development protocol](../../../data/phase1.md) uses 48,987 training and 11,329 dev pairs, case-sensitive. [CPU-01](../CPU-01/sources.md) reports 41,868 / 9,712 after the published script. A separate train/dev replay confirmed those counts. The earlier dissertation's 96.41% dev modal ceiling differs from our 96.43% even at equal size. Do not treat equal counts as proof of equal pairs. Direct ranking requires source-confirmed inputs, preprocessing, scorer and allowed resources, plus a separately authorized evaluation.

## Translation and technical meaning

| Primary study | Material and direction | Reported metric and result | Relevance to Meyer |
|---|---|---|---|
| [Volk et al. 2024, §4 and Table 3](https://aclanthology.org/2024.konvens-main.37.pdf#page=5) | Sixteenth-century Bullinger correspondence, 10 letters comprising 201 sentences, ENHG → modern German | Lowercase SacreBLEU computed per letter then averaged. GPT-4 28.2, lexical information in text 29.5, in prompt 33.2, two-step 51.9 | The two-step output formed the basis for expert corrections. The second correction check does not remove that dependence. Test the lexical idea with training-only resources. |
| [Volk et al. 2024, §6](https://aclanthology.org/2024.konvens-main.37.pdf#page=6) | Separate selection of 61 mixed Latin and ENHG sentences → modern English, no context, expert English reference | BLEU / ChrF as printed, GPT-4 23.2 / 46.3 and Gemini 25.4 / 48.2 | English target is closer. Source mixing, sentence selection, reference, genre and metric settings preclude a direct ranking. |
| [Fischer and Volk 2025, §§4.1–4.4 and Table 1](https://aclanthology.org/2025.mtsummit-1.16.pdf#page=4) | Sixteenth-century Latin and ENHG letters → modern German, 25 randomly selected instances for system selection | Proper-name accuracy against manual accepted forms, with equal token count for person names. GPT-4o 68%, Gemini 52%, LLaMa 48% | A focused semantic diagnostic. The pilot selected GPT-4o for later experiments. No general passage-level claim follows. |

BLEU measures modified n-gram precision with a length penalty. ChrF uses character n-gram precision and recall. Neither alone establishes the right agent, blade part or direction. Keep the [project evaluation](../../../evaluation/README.md) on Meyer's 1570 text separate. It uses chapter-based splits (484 train, 98 dev, 118 reserved), Garber English and development corpus chrF. No published same-passage score surfaced.

## Eligibility and next steps

The [supplied course plan](../../../course/plan.md) assigns 10 points to related work with results and describes alternative bonus routes under a 60-point cap. The same-task, same-dataset route (up to 25) needs an eligible comparison. Exact normalization comparability is unresolved. The new-dataset route (up to 15) needs documented original contribution, provenance, annotation decisions and an instructor ruling on derived data. A pre-existing translation plus new alignment is insufficient to guarantee eligibility. Ask course staff which route is accepted and which sources and evaluation protocol qualify. No staff contact or award is implied. C6 can present exploratory development results once C2 and A3 pass independent review. Keep C5 sealed.

Search scope covered ACL Anthology, Ruhr University, HistNorm and public web literature searches for RIDGES, Anselm, historical normalization, Meyer fencing translation, ENHG and Bullinger benchmarks. This is a bounded primary-source review. Further methodological lead outside the comparison table is [Ehrmanntraut 2024](https://arxiv.org/abs/2409.02841), which combines per-type candidates with a causal LM in later German literary texts (ca. 1700–1900). A useful small study would rerank frozen candidates with train-only context and measure changed decisions separately for ambiguous and unseen forms.

## Reproduce the evidence check

[Manifest](sources.json) pins eight primary PDFs. [Checker](a3_audit.py) verifies their hashes and ordered numeric anchors on specified PDF pages. It checks transcription consistency. Interpretation still requires reading headings, methods and captions. No project data, inference or held-out files enter the checker. Review URLs and install PyMuPDF 1.26.7 in an isolated CPython 3.12 environment. The optional fetch command needs a fresh private destination. No PDF text is redistributed.

```bash
umask 077
p=research/runs/A3-operator26-20261226-01
d=data/local/a3-review
python3 -B "$p/fetch.py" "$d"
python3 -B "$p/a3_audit.py" "$d" > "$d/replay.json"
cmp "$p/stats.json" "$d/replay.json"
python3 -B -m unittest discover -s "$p"
```

Board conditions: study

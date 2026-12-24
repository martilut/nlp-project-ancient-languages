# CPU-01 · Development results

24 December 2026 · local-coordinator · base ea09bd4 · exploratory · independent review pending

[Plan](plan.md) · [MR1, A3 and C2 evidence](sources.md) · [Aggregate output](metrics.json)

## N3 · Which fallback should we use?

On 11,329 RIDGES development tokens, a dictionary backed by a bidirectional character LSTM improved accuracy by 2.73 percentage points over lookup alone. Its score was 0.25 points below dictionary plus CNN. Retain the CNN hybrid as the control for H1 and test the LSTM as a sensitivity condition. This does not establish a translation benefit.

| Method | Accuracy % | Mean word CER % | Accuracy on unseen tokens % |
|---|---:|---:|---:|
| Dictionary with identity fallback | 82.408 | 5.620 | 17.73 |
| BiLSTM alone | 74.587 | 6.547 | — |
| Dictionary + BiLSTM | 85.135 | 3.893 | 36.81 |
| Dictionary + CNN (N1) | 85.383 | 3.890 | 38.54 |

There were 1,619 unseen occurrences of 1,538 historical forms. The new hybrid won 337 and lost 28 decisions against lookup, and won 113 and lost 141 against the CNN hybrid. Exploratory paired 95% intervals from 10,000 source-form cluster resamples (seed 42) were [+2.10, +3.49] and [−0.56, +0.04] points respectively. These intervals omit training variance and document dependence.

The new hybrid changed 45/172 selected Meyer term occurrences versus 159/172 for N1. Case and punctuation contribute. Copying can preserve a technical term or leave difficult spelling unresolved. Have a specialist check the changed readings before drawing a semantic conclusion.

**Run N3-local-01.** Trained on all 48,987 project training pairs for six epochs with seed 42. N1 alignment and edit labels, five neighboring characters per side, 32-dimensional embeddings, one bidirectional LSTM with 64 units per direction, dropout 0.1, 129,245 parameters, AdamW 0.004, batch 256. CPU FP32 on Intel Core Ultra 5 125H, three threads, 138.3 seconds including evaluation and term probe. Saved checkpoint reloaded and reproduced both scores. No GPU or paid APIs.

## H2 · Does fragmentation predict error?

Recomputed sentence chrF on all 98 Meyer development IDs for each saved run, including truncations. The predictor is the recorded split percentage. Error is 100 minus sentence chrF. Regress both ranks on ranked source word count, ranked fraction of casefolded source words absent from the 484 training passages, and weapon indicators. Correlate residuals. Use 10,000 paired whole-chapter resamples at seed 42, reranking within draws.

| System | Raw Spearman (95% interval) | Adjusted (95% interval) | Adjusted leave-one-chapter-out range |
|---|---|---|---|
| Qwen3-4B | +0.162 [−0.071, +0.359] | +0.061 [−0.180, +0.331] | −0.088 to +0.162 |
| NLLB-600M | −0.067 [−0.340, +0.098] | −0.037 [−0.257, +0.108] | −0.094 to +0.064 |

Both adjusted estimates change sign under chapter omission. H2 remains inconclusive. Seven chapters and one translator limit inference. A controlled vocabulary intervention would address a different, causal question.

## B4 · Which examples should we retrieve?

Rank all 484 training passages for each development source using German alone. BM25 uses unique query terms, k1 1.5, b 0.75. Character cosine uses TF-IDF over 3–5 grams. Equal reciprocal rank fusion uses offset 60, average tied ranks and stable training order. Add 0.01 times cosine over term, signed distance and neighbor triples within three words of the fixed technical lexicon. No tuning. Save three IDs per condition privately before scoring.

**Proxy only.** Compare the retrieved passage's existing English to the query reference by sentence chrF. This measures lexical resemblance and can reward length or translator style. It supplies neither relevance judgments nor generated translations.

| Method | Mean top 1 | Mean across top 3 | Top 1 excluding nine A1 overlaps | Top 1 minus BM25, chapter 95% interval |
|---|---:|---:|---:|---|
| Word BM25 | 37.62 | 37.11 | 37.04 | — |
| Character TF-IDF | 36.17 | 35.81 | 35.33 | −1.44 [−2.95, −0.05] |
| Rank fusion | 37.15 | 36.45 | 36.52 | −0.47 [−1.41, −0.005] |
| Fusion + context | 36.84 | 36.55 | 36.18 | −0.78 [−1.92, +0.19] |

The bonus changed 13 first choices. Prefer BM25 as the first retrieval control. Next compare blinded technical relevance and paired translations at a matched prompt budget, especially on ambiguous terms. Keep direct translation as a control given C3's evidence-attribution errors.

## Reproduction and limitations

Run from the root using the existing private files, N1 outputs and saved direct predictions. Python 3.12.16, Torch 2.16.0+cpu, NumPy 2.5.5, SciPy 1.18.1, SacreBLEU 2.5.1. HistNorm used a separate Python 3.11.18 environment with StringDist 1.0.9 because the extension raised SystemError on Python 3.12. The replay script checks pinned script and corpus hashes. Use a fresh run directory for retraining. The coordinator retains private files. Peak RAM and separate analysis runtimes were not captured.

```bash
# With the isolated Python 3.11 environment active
bash research/runs/CPU-01/replay_histnorm.sh
# With the experiment environment active
python normalization/train.py --arch bilstm --device cpu --threads 3 --run N3-local-01
python normalization/transfer.py data/local/N3-local-01/model.pt --target ridges
PYTHONPATH=data python normalization/compare_dev.py
OPENBLAS_NUM_THREADS=1 python -m evaluation.cpu_study /path/to/qwen.csv /path/to/nllb.csv
python -m unittest evaluation.test_cpu_study
```

See [hashes](SHA256SUMS) for private reproduction. No test inputs, test outputs or new model translations were used. This combined report shares development controls across tasks. Acceptance requires independent checks for each.

# CPU-04 · Retrieval coverage and cross-text vocabulary shift

Board conditions: study

T16/T17 · [Methods and replay](../../cpu26/README.md) · [Results](summary.json) · 8.59 CPU seconds.

426 queries take the first occurrence of each family per Meyer development passage with ±6 words. Search only the 484 German training passages. A hit is any candidate containing that family. Exclude zero scores, break ties in source order. The random baseline is the mean probability that five uniformly drawn distinct passages include a hit.

| Method | Hit@5 |
|---|---:|
| Random | 76.67% |
| Word TF-IDF with family masked in query | 89.44% |
| Character TF-IDF | 95.54% |
| Word TF-IDF | 96.95% |
| RIDGES dictionary both sides + word TF-IDF | 96.95% |
| Exact form | 97.42% |
| BM25 | 97.89% |
| Max-scaled BM25 plus character cosine | 98.59% |

Common families make this easy. Exact matches satisfy the definition automatically. The hybrid gains just three hits over BM25. Same-sense relevance remains unjudged.

| German sample | Tokens | Unseen in Meyer train | After symmetric RIDGES lookup |
|---|---:|---:|---:|
| Meyer dev | 11,721 | 5.26% | 5.03% |
| Augsburg review | 1,028 | 21.79% | 17.22% |
| Kraków review | 10,049 | 24.19% | 22.39% |
| Screened ReF | 3,386,191 | 54.45% | 48.10% |

Surface coverage is token weighted and casefolded. Query-only N1/N2 normalization against raw Meyer raises dev OOV to 16.28% and 23.43%. This asymmetric diagnostic is sensitive to different spelling conventions. The aggregate also reports base-2 Jensen–Shannon distance and within-word character trigram perplexity using boundary symbols and add-0.1 smoothing, with an extra alphabet slot for unseen symbols. Treat as descriptive indices. Sample size, genre, transcription and shared witnesses confound comparisons. No English review cells were scored.

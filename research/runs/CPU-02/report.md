# CPU-02 · Spelling and context predict different English renderings

Board conditions: study

T11/T15 · [Methods and replay](../../cpu26/README.md) · [Results](summary.json) · 8.56 CPU seconds.

Using 484 training passages, 27 of 31 P3 families had at least ten hits. Two-cluster K-means (seed 42, ten starts) and Ward clustering used TF-IDF word unigrams and bigrams on ±6 words with every target family occurrence masked. Adjusted Rand agreement measures consistency between methods. It does not label a sense.

For 13 families with specified English cues, retain single-occurrence passages with exactly one matching English cue type, at least five examples per retained class, at least two classes and three chapters. Six families qualified, giving 369 family-passage examples. Compare balanced linear SVMs with up to five grouped folds holding out entire chapters. Fit vocabularies inside each fold. Macro-average per-family balanced accuracy, with majority based only on each training fold.

| Input | Balanced accuracy |
|---|---:|
| Majority | 48.27% |
| Target spelling, character 3–5 grams | 71.70% |
| Masked nearby words | 58.72% |
| Masked nearby character features | 56.80% |
| Masked whole passage | 49.21% |
| Form plus nearby words | 59.58% |

Spelling beats nearby word context in all six. For Sterck the comparison is 85.99% versus 73.06%. K-means agreement with the rendering proxy is 0.270 adjusted Rand for Sterck, near zero for the other five families. A separate novelty probe excludes one rendering and one chapter, ranking held chapter contexts by distance from nearest remaining context. Average AUROC across mixed-label chapter contrasts then families is 0.583. This is exploratory and sensitive to small strata.

Label eligibility uses corpus-wide counts. Singular/plural and inflections can drive the result. Cue co-occurrence cannot identify the corresponding word with certainty. Human review of the generated pairs is necessary before a real sense-held-out evaluation.

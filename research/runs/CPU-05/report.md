# CPU-05 · Removing a terminology family hurts lexical prediction

Board conditions: study

T14 · [Methods and replay](../../cpu26/README.md) · [Results](summary.json) · 57.04 CPU seconds.

For each of 27 families found on dev, predict whether a Garber passage contains any specified English cue from its German text. Evaluate on all 98 IDs per family. Average balanced accuracy equally across the 21 families with at least five positive and five negative examples. Cue selection and eligibility are exploratory. Each exclusion refits the vocabulary, IDF and classifier from remaining training passages. Compare word unigrams/bigrams with within-word character 3–5 grams. NN uses the closest training passage. SVM uses balanced weights. Constant training labels fall back to majority.

| Training | Majority | Word NN | Char NN | Word SVM | Char SVM |
|---|---:|---:|---:|---:|---:|
| Full | 50.00 | 63.41 | 67.38 | 68.62 | 78.01 |
| Remove most frequent form | 50.00 | 59.20 | 61.42 | 57.59 | 68.38 |
| Remove whole family | 50.00 | 56.40 | 57.52 | 56.11 | 60.36 |
| Random removal, same size as family | 50.00 | 62.39 | 65.53 | 66.72 | 75.58 |

The character model drops 15.22 percentage points relative to random removal. Excluding Ochs and Klinge, which lose every positive training label, leaves 61.45% versus 74.51% for the other 19. One random control per family, seed 42. Removal also changes chapter mix and label prevalence. The surface exclusion removes entire passages. Family rules can miss compounds. English cues such as high and low are broad, and several may refer to other German expressions. This measures lexical exposure in classical models, not translation accuracy or LLM memorization.

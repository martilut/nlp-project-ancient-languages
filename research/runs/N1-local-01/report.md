# N1-local-01 · RIDGES spelling normalization

N1 · local normalizer · 23 December 2026 · exploratory, complete · awaiting independent review

Can a learned fallback improve on exact dictionary lookup? Primary endpoint is word accuracy on the full development partition. Secondary endpoint is mean per-word CER. No test targets, ReF, translation supervision or paid services were used. Base data code at 0c019b7. See the [data cards](../../../data/phase1.md) and [expanded inventory](../../../data/expanded.md) for exclusions, overlap and rights.

## Model and reproduction

Train on 48,987 historical/normalized pairs. Align characters with minimum edit distance, then classify edits with three width-five convolutions, 64 channels and five adjacent characters from each neighbor. Copy is an explicit label. The dictionary uses the most frequent label and first observation to break ties. The combined method uses CNN predictions only for unseen source forms. Empty CNN outputs fall back to source spelling.

One seed (42), six epochs, AdamW at 0.004, batch 256, 93,789 parameters. PyTorch 2.16.0+cpu, Python 3.12, CPU, four threads, FP32. Observed 61.7 seconds including development inference and the term probe. Local limit was 15 minutes. No GPU use. Peak RAM was not captured. The commands document this run. Other workers choose their own resources. Restart from scratch with a new run ID.

```bash
python normalization/train.py --corpus ridges --threads 4 --run N1-local-01
python normalization/transfer.py data/local/N1-local-01/model.pt --target anselm
```

## In-domain development results · 11,329 of 11,329

| System | Accuracy % | Mean word CER % |
|---|---:|---:|
| Identity | 46.597 | 19.107 |
| Dictionary | 82.408 | 5.620 |
| CNN | 79.557 | 5.313 |
| Dictionary + CNN | 85.383 | 3.890 |

Combined minus dictionary accuracy was +2.975 percentage points. All IDs retained. This single seed does not measure variance across training runs. Confirm across seeds before selecting a final system. These are development results, with no published-record claim.

## Transfer to Anselm · 45,996 development pairs

| System trained only on source | Accuracy % | Mean word CER % |
|---|---:|---:|
| cnn | 46.574 | 20.124 |
| dictionary_cnn | 47.219 | 20.365 |

No tuning on the target. Corpus-specific spelling, genre and normalization conventions confound this comparison. On Meyer dev, the hybrid changed 159 of 172 selected surface occurrences in a whitespace-based probe. This includes changes in punctuation or case. A spelling change cannot establish a semantic error. Check technical meaning before H1.

The local research coordinator retains private outputs. SHA-256 values follow.

```text
577367d79e44aa56393151e7d3af013a7b90730e2501ee424546b1cc13537bda  ridges-train.tsv
6d1c1df327c9c3a8f684b868d25fee50ee0eccb8d801a52bd0b7ff58132a0cee  ridges-dev.tsv
38f920c88f7ebf05b1b049e79524278cff1cf0e422c70725a3bcf2ab4e67b9fc  model.pt
e7753b766df37034fce1dd68829b4ec07738904977bffdb647353bc37d9e916d  dev.json
c33eabde1eb30b4ae0cc71345892638adbf2c9cd257718fd7b6e412444bd1236  transfer.json
```

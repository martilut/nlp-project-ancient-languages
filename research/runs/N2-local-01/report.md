# N2-local-01 · Anselm spelling normalization

N2 · local transfer · 23 December 2026 · exploratory, complete · awaiting independent review

Can a learned fallback improve on exact dictionary lookup? Primary endpoint is word accuracy on the full development partition. Secondary endpoint is mean per-word CER. No test targets, ReF, translation supervision or paid services were used. Base data code at 0c019b7. See the [data cards](../../../data/phase1.md) and [expanded inventory](../../../data/expanded.md) for exclusions, overlap and rights.

## Model and reproduction

Train on 233,937 historical/normalized pairs. Align characters with minimum edit distance, then classify edits with three width-five convolutions, 64 channels and five adjacent characters from each neighbor. Copy is an explicit label. The dictionary uses the most frequent label and first observation to break ties. The combined method uses CNN predictions only for unseen source forms. Empty CNN outputs fall back to source spelling.

One seed (42), six epochs, AdamW at 0.004, batch 256, 102,398 parameters. PyTorch 2.16.0+cpu, Python 3.12, CPU, four threads, FP32. Observed 366.5 seconds including development inference and the term probe. Local limit was 15 minutes. No GPU use. Peak RAM was not captured. The commands document this run. Other workers choose their own resources. Restart from scratch with a new run ID.

```bash
python normalization/train.py --corpus anselm --threads 4 --run N2-local-01
python normalization/transfer.py data/local/N2-local-01/model.pt --target ridges
```

## In-domain development results · 45,996 of 45,996

| System | Accuracy % | Mean word CER % |
|---|---:|---:|
| Identity | 30.163 | 28.554 |
| Dictionary | 83.409 | 6.546 |
| CNN | 80.235 | 6.219 |
| Dictionary + CNN | 85.786 | 4.766 |

Combined minus dictionary accuracy was +2.376 percentage points. All IDs retained. This single seed does not measure variance across training runs. Confirm across seeds before selecting a final system. These are development results, with no published-record claim.

## Transfer to RIDGES · 11,329 development pairs

| System trained only on source | Accuracy % | Mean word CER % |
|---|---:|---:|
| cnn | 52.185 | 26.594 |
| dictionary_cnn | 51.911 | 27.180 |

No tuning on the target. Corpus-specific spelling, genre and normalization conventions confound this comparison. On Meyer dev, the hybrid changed 149 of 172 selected surface occurrences in a whitespace-based probe. This includes changes in punctuation or case. A spelling change cannot establish a semantic error. Check technical meaning before H1.

The local research coordinator retains private outputs. SHA-256 values follow.

```text
52a71eb74c9cfff3aa04ce2b7b4ec8055c67fc9d424bbe313557d6f561b7d740  anselm-train.tsv
26fbb0fac34fa7b66c668de08366d9d5ae14eb75a384f8cca848fdda1493bba7  anselm-dev.tsv
09b03d8f4b4ecad318a782d9236278017072b602335ab7fec67074eb68c799c0  model.pt
62d40a5699309b6158576dbff93a57f25caab1a5a3bc60ee465bfb1221d94667  dev.json
87c142fa6c5198b3126b6c83cea4bae6377dbd2c2bd0ab4961fa9096346c80dc  transfer.json
```

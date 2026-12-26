# N3 · Independent BiLSTM reproduction on RIDGES

N3 · RIDGES dictionary + BiLSTM at seed 42 scored 85.1355% vs 85.1355% reported. Three-seed range 85.109–85.224%. Transfer to Anselm at seed 42 was 47.732%. Exploratory dev replication on 26 December 2026. Main 3b654b2. Independent human review pending.

| Seed | Hybrid accuracy % | Mean word CER % | Unseen accuracy % | Difference vs same-seed CNN hybrid, pp [95%] | Anselm accuracy % | Fit and dev seconds |
|---|---:|---:|---:|---:|---:|---:|
| 42 | 85.1355 | 3.8928 | 36.81 | -0.265 [-0.576, +0.019] | 47.732 | 166.3 |
| 7 | 85.1090 | 3.8942 | 36.63 | -0.327 [-0.622, -0.063] | 47.682 | 157.5 |
| 123 | 85.2238 | 3.8685 | 37.43 | -0.071 [-0.381, +0.227] | 47.224 | 154.9 |

Pair each run with the independently reproduced CNN from N1-Op26. The original seed-42 hybrid accuracy reproduced. Training threads changed from three to four. Inspect the paired intervals before making a ranking claim. All 11,329 development pairs retained, including 1,619 unseen occurrences. The lookup covers exact forms, breaking ties by first observation. Use the neural model only for unseen forms. The comparison uses 10,000 paired resamples of historical spelling types at seed 42, grouping repeated instances. Intervals describe lexical variation within a seed. Document dependence and variation between seeds remain. Transfer results use the source checkpoint with no target fitting. Low transfer cautions against using normalization accuracy alone to predict translation quality.

## Reproduction

Use [project data](../../../data/phase1.md) and [expanded credits](../../../data/expanded.md). Only train and dev are needed. The aggregate [evidence](results.json) records digests, measured CPU times, term counts, neural-only baselines, hybrid results and transfer. No test access, GPU or new spend. Python 3.12, torch 2.16.0+cpu, NumPy 2.3.5. Stop after six epochs or 900 seconds per training command. FP32, batch 256, AdamW 0.004, 48,987 source training pairs. Keep all model files and outputs under ignored private data. Run from a clean checkout after preparing the TSVs and the frozen Meyer development file. Prepare N1-Op26 first.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 PYTHONPATH=data
for s in 42 7 123; do
  name=N3-op26
  if [ "$s" != 42 ] || [ "N3" = N3 ]; then name="$name-$s"; fi
  ref=""
  if [ "N3" = N3 ]; then ref=N1-op26; if [ "$s" != 42 ]; then ref="$ref-$s"; fi; fi
  timeout 900 python3 normalization/train.py --corpus ridges --device cpu --threads 4 --run "$name" --seed "$s" --arch bilstm
  python3 normalization/transfer.py "data/local/$name/model.pt" --target anselm >"data/local/$name/transfer.json"
  python3 research/runs/N3-Op26/stats.py data/local "$name" $ref
done
```

Board conditions: N3-Op26-42-neural, N3-Op26-42-hybrid, N3-Op26-42-transfer-neural, N3-Op26-42-transfer-hybrid, N3-Op26-7-neural, N3-Op26-7-hybrid, N3-Op26-7-transfer-neural, N3-Op26-7-transfer-hybrid, N3-Op26-123-neural, N3-Op26-123-hybrid, N3-Op26-123-transfer-neural, N3-Op26-123-transfer-hybrid

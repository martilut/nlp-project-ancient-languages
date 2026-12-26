# N1 · Independent CNN reproduction on RIDGES

N1 · RIDGES dictionary + CNN at seed 42 scored 85.4003% vs 85.3826% reported. Three-seed range 85.294–85.436%. Transfer to Anselm at seed 42 was 47.226%. Exploratory dev replication on 26 December 2026. Main 3b654b2. Independent human review pending.

| Seed | Hybrid accuracy % | Mean word CER % | Unseen accuracy % | Difference vs dictionary with identity fallback, pp [95%] | Anselm accuracy % | Fit and dev seconds |
|---|---:|---:|---:|---:|---:|---:|
| 42 | 85.4003 | 3.8876 | 38.67 | +2.992 [+2.292, +3.836] | 47.226 | 61.9 |
| 7 | 85.4356 | 3.8547 | 38.91 | +3.028 [+2.325, +3.865] | 47.487 | 73.2 |
| 123 | 85.2944 | 3.9058 | 37.92 | +2.886 [+2.209, +3.697] | 46.569 | 68.2 |

Both frozen files match. Seed 42 yielded two more correct tokens than the original. The prediction file digest differs. The independent replica changed 159 of 172 monitored Meyer occurrences, counting punctuation and case. Freeze this replica separately. All 11,329 development pairs retained, including 1,619 unseen occurrences. The lookup covers exact forms, breaking ties by first observation. Use the neural model only for unseen forms. The comparison uses 10,000 paired resamples of historical spelling types at seed 42, grouping repeated instances. Intervals describe lexical variation within a seed. Document dependence and variation between seeds remain. Transfer results use the source checkpoint with no target fitting. Low transfer cautions against using normalization accuracy alone to predict translation quality.

## Reproduction

Use [project data](../../../data/phase1.md) and [expanded credits](../../../data/expanded.md). Only train and dev are needed. The aggregate [evidence](results.json) records digests, measured CPU times, term counts, neural-only baselines, hybrid results and transfer. No test access, GPU or new spend. Python 3.12, torch 2.16.0+cpu, NumPy 2.3.5. Stop after six epochs or 900 seconds per training command. FP32, batch 256, AdamW 0.004, 48,987 source training pairs. Keep all model files and outputs under ignored private data. Run from a clean checkout after preparing the TSVs and the frozen Meyer development file.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 PYTHONPATH=data
for s in 42 7 123; do
  name=N1-op26
  if [ "$s" != 42 ] || [ "N1" = N3 ]; then name="$name-$s"; fi
  ref=""
  if [ "N1" = N3 ]; then ref=N1-op26; if [ "$s" != 42 ]; then ref="$ref-$s"; fi; fi
  timeout 900 python3 normalization/train.py --corpus ridges --device cpu --threads 4 --run "$name" --seed "$s" --arch cnn
  python3 normalization/transfer.py "data/local/$name/model.pt" --target anselm >"data/local/$name/transfer.json"
  python3 research/runs/N1-Op26/stats.py data/local "$name" $ref
done
```

Board conditions: N1-Op26-42-neural, N1-Op26-42-hybrid, N1-Op26-42-transfer-neural, N1-Op26-42-transfer-hybrid, N1-Op26-7-neural, N1-Op26-7-hybrid, N1-Op26-7-transfer-neural, N1-Op26-7-transfer-hybrid, N1-Op26-123-neural, N1-Op26-123-hybrid, N1-Op26-123-transfer-neural, N1-Op26-123-transfer-hybrid

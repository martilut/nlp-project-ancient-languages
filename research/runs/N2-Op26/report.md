# N2 · Independent CNN reproduction on Anselm

N2 · Anselm dictionary + CNN at seed 42 scored 85.7618% vs 85.7857% reported. Transfer to RIDGES at seed 42 was 52.352%. Exploratory dev replication on 26 December 2026. Main 3b654b2. Independent human review pending.

| Seed | Hybrid accuracy % | Mean word CER % | Unseen accuracy % | Difference vs dictionary with identity fallback, pp [95%] | RIDGES accuracy % | Fit and dev seconds |
|---|---:|---:|---:|---:|---:|---:|
| 42 | 85.7618 | 4.7525 | 27.78 | +2.352 [+1.968, +2.786] | 52.352 | 347.1 |

The split is fixed. Infer the transfer target using the source dictionary and source-trained neural model without further fitting. All 45,996 development pairs retained, including 5,082 unseen occurrences. The lookup covers exact forms, breaking ties by first observation. Use the neural model only for unseen forms. The comparison uses 10,000 paired resamples of historical spelling types at seed 42, grouping repeated instances. Intervals describe lexical variation within a seed. Document dependence and variation between seeds remain. Transfer results use the source checkpoint with no target fitting. Low transfer cautions against using normalization accuracy alone to predict translation quality.

## Reproduction

Use [project data](../../../data/phase1.md) and [expanded credits](../../../data/expanded.md). Only train and dev are needed. The aggregate [evidence](results.json) records digests, measured CPU times, term counts, neural-only baselines, hybrid results and transfer. No test access, GPU or new spend. Python 3.12, torch 2.16.0+cpu, NumPy 2.3.5. Stop after six epochs or 900 seconds per training command. FP32, batch 256, AdamW 0.004, 233,937 source training pairs. Keep all model files and outputs under ignored private data. Run from a clean checkout after preparing the TSVs and the frozen Meyer development file.

```bash
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=4 PYTHONPATH=data
for s in 42; do
  name=N2-op26
  if [ "$s" != 42 ] || [ "N2" = N3 ]; then name="$name-$s"; fi
  ref=""
  if [ "N2" = N3 ]; then ref=N1-op26; if [ "$s" != 42 ]; then ref="$ref-$s"; fi; fi
  timeout 900 python3 normalization/train.py --corpus anselm --device cpu --threads 4 --run "$name" --seed "$s" --arch cnn
  python3 normalization/transfer.py "data/local/$name/model.pt" --target ridges >"data/local/$name/transfer.json"
  python3 research/runs/N2-Op26/stats.py data/local "$name" $ref
done
```

Board conditions: N2-Op26-42-neural, N2-Op26-42-hybrid, N2-Op26-42-transfer-neural, N2-Op26-42-transfer-hybrid

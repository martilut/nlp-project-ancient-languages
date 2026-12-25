# Reproduce the Qwen arm of S4

Use the repository root and the [QDUEL environment and frozen train/dev setup](../QDUEL-01/REPRODUCE.md). Check out this PR revision. Original jobs used Python 3.12.11, PyTorch 2.14.0+cu130, CUDA 13, Transformers 4.57.6, PEFT 0.18.0, bitsandbytes 0.49.2 and SacreBLEU 2.5.1. No test files enter the workspace.

## Inspect without training

```bash
d=research/runs/S4-AngrySigma-20261225-01
python research/registry.py
python "$d/check_public.py"
```

These checks use the Python standard library. They verify the public arithmetic, endpoint, input digests and registry agreement. Recomputing bootstrap intervals requires private outputs or new training.

## Train only with authorized GPU time

Reproduce the 100% endpoint using the [QDUEL-01 instructions](../QDUEL-01/REPRODUCE.md) in a separate workspace or use its existing fit directory. The private S4 workspace must be fresh. It uses QDUEL staging to reconstruct the environment and scorer. The S4 runner uses raw inputs only. It never reads the generated glossary or retrieval files.

```bash
umask 077
python "$d/stage_s4.py" s4-replay
work="$PWD/data/local/s4-replay"
for pct in 10 25 50 75; do
  bash "$work/launch.sh" "S4-Q42-$pct" || exit 1
done
```

Use one visible H100 with native BF16 per job and enforce 90 minutes including setup and return. Original trials ran in isolated copies of the same workspace. Each command starts a new process and loads the original base. The runner checks the hash of all sorted dev ID/prediction pairs before training. If even one control output differs it stops. Preserve the logs and diagnose environment or numerical differences. Do not mix different controls into this series.

## Rescore

Set FULL to the QDUEL-01 directory containing its own SHA256SUMS, and FITS to the parent directory of the four S4-Q42-* runs. For fresh runs FITS is `$work/data/local/fits`. Use a Python 3.11+ CPU environment with the evaluation dependencies and the two frozen train/dev files at the repository root.

```bash
python "$d/score_curve.py" "$FULL" "$FITS"
# Original archives only
python "$d/score_curve.py" "$FULL" "$FITS" --published > "$FITS/replayed.json"
diff -u "$d/curve.json" "$FITS/replayed.json"
```

The scorer validates actual files, subset membership digests, recipe and learning-rate records before comparing the settings. It allows only the expected script, run ID, percentage, subset and warmup differences. It recomputes scores and paired intervals from the two CSVs at every size. Missing fractional manifests yield a partial series without an area estimate. Published mode additionally requires all original file digests and all fractions. GPU reruns may change weights, timings or outputs. Keep texts, predictions, logs and weights private.

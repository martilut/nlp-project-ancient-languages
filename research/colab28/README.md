# Private Colab runs

[Design](PLAN.md) · [matched deletion code](../runs/TERM-FT-AngrySigma-20261227-01/design.py) · [edit generator](../cpu26/cpu03.py)

The runner uses the stock model revisions in models.py. OPUS uses FP32, 2,048 sinusoidal positions, AdamW at 1e-5 and one update per pair. Qwen uses FP16 frozen weights on a T4, FP32 trainable parameters with rank-8 Q/V LoRA, alpha 16, no dropout, and AdamW at 1e-4. Accumulate four pairs with target-token weighting, including the final short group. The German-only prompt follows H7 with thinking disabled. Merge adapters for generation. Both train for one epoch from scratch with respect to the adapter or task updates. Gradient norm cap 1. No test access. Generated synthetic inputs are scored separately from normal development passages.

## Replay

From the repository root, use an authorized private directory with frozen Meyer inputs and the CPU-03-replay edit bank. Use SciPy for matching and sacrebleu for scoring. Keep this directory outside tracked paths. Create a fresh private directory per independent attempt. The preparation step verifies input hashes and strips development English before upload.

```bash
umask 077
D="$PWD/data/local"
mkdir -p "$D/colab28"
python research/colab28/prepare.py "$D"
```

With a fresh, authorized Colab GPU session, set SESSION to its name and MODEL to opus or qwen. Execute separately for each model. Install google-colab-cli locally. The first command below runs in a subshell. Use the same CLI session configuration throughout.

```bash
(
  cd research/colab28
  echo "$MODEL" > "$D/colab28/modes.txt"
  python -m zipfile -c "$D/colab28/trial.zip" setup.py models.py run.py lengths.py trial.py "$D/colab28/input.json" "$D/colab28/modes.txt"
  colab upload -s "$SESSION" "$D/colab28/trial.zip" /content/trial.zip
  colab exec -s "$SESSION" -f launch.py
)
colab exec -s "$SESSION" -f research/colab28/status.py --timeout 155
```

Monitor until DONE and check the balance frequently. Keep private outputs in separate model folders. The runtime captures package versions, progress, per-example losses and predictions. A model interrupted mid-fit must restart that arm from stock. Never pool partial generations with an independently retrained adapter. Use a fresh session if a trial fails.

```bash
colab exec -s "$SESSION" -f research/colab28/collect.py
colab download -s "$SESSION" /content/return.zip "$D/colab28/$MODEL.zip"
python -m zipfile -t "$D/colab28/$MODEL.zip"
python -m zipfile -e "$D/colab28/$MODEL.zip" "$D/colab28/$MODEL"
cp "$D/colab28/$MODEL"/"$MODEL"-*.json "$D/colab28/"
python research/colab28/score.py "$D"
python research/colab28/paired.py "$D" "$MODEL"
colab stop -s "$SESSION"
```

Only publish aggregate measures. The archive, raw predictions, adapters, training losses, edits, logs and trial zip remain private. Report uncertainty at the source or chapter level. A cue anywhere in a passage can match the wrong action.

## Actual run history

A T4 ran each model separately. OPUS, the Qwen baseline and full fit predate the corrected length tracking. Those original private rows contain decoded output and a legacy flag only. A forced EOS in the last slot can hide a boundary hit. Their true counts are unknown. Updated generation saves an additional token count through the first generated EOS inclusive, omitting the decoder start and later padding. Treat a length of 896 as reaching the boundary, even if it ended naturally. Retain all outputs.

The initial Qwen exclusion fit ran out of memory during backward propagation after the 200-passage checkpoint. No predictions from this attempt were used. Both deletion arms start fresh with expandable CUDA segments and target-only output projection. Set PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True for those arms. DELETIONS_ONLY=1 requires completed base and full files. Input context, training targets, loss normalization and optimization schedule are unchanged. The last masked position is retained to predict the first English token. A synthetic loss and gradient test checks this alignment. Floating-point results need not be bit-identical.

Run the fixture tests from the repository root with PyTorch and SciPy installed.

```bash
python -m unittest research.colab28.test_protocol
```

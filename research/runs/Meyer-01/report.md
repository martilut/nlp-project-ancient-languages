# Meyer-01 · Full-data adaptation of Qwen and OPUS-MT

F1 and F3 · local-coordinator · 24 December 2026 UTC · exploratory development · complete · evaluation base 4893fca

## Question and design

Does one epoch on all 484 Meyer training pairs improve each system over its own untuned control? Evaluate identical raw German inputs on all 98 frozen development passages, using only the Garber translation. [Meyer credits, rights and split](../../../data/phase1.md). No test input or held-out translation was used. No new reference panel. No model selection by development score. Stop after one pass or four hours per trial. Each trial starts from the original base and uses one passage per AdamW update, seed 42, gradient clipping at 1, greedy generation and at most 896 new tokens. Keep capped generations.

| System | chrF before → after | Paired gain [95% interval] | BLEU before → after | Flagged passages before → after |
|---|---:|---:|---:|---:|
| Qwen3-4B · NF4 with rank-8 adapters | 44.73 → 57.73 | +13.00 [10.60, 14.34] | 14.93 → 30.17 | 5 → 1 |
| OPUS-MT de-en · full FP32 | 27.37 → 47.92 | +20.55 [15.98, 24.13] | 3.69 → 20.72 | 16 → 4 |

**OPUS-MT gained more points, Qwen finished higher.** The tuned Qwen minus tuned OPUS difference was +9.82 chrF [5.35, 15.01]. With strict eight-word training matches excluded, 89 passages remain and gains were +12.83 and +20.00 respectively. With ten-word matches excluded, 97 remain and gains were +12.97 and +20.37. Each interval resamples seven whole chapters jointly 10,000 times at seed 42. See [results](results.json) for all leave-one-chapter comparisons, input and checkpoint hashes, hyperparameters and metric details. The checker recomputed all four scores from private CSVs and verified both sets of 484 finite training steps.

OPUS generation caps fell from 11 to 1 and repetition alerts from 16 to 4. Qwen had no cap hits. Inspect flagged passages with an expert. A flag can reflect legitimate repeated terms. These figures measure a specific recipe on one book, translator and seed. They cannot establish semantic fidelity, architecture effects, transfer or a published benchmark record. Earlier direct results used different inference settings. Compare only to the controls here. Next test independent translator references and repeat smaller S4 fractions with matched controls.

## Implementation and failures

- Qwen3-4B uses NF4 double quantization and PEFT QLoRA on query and value projections with alpha 16, dropout 0.05, 2,949,120 trainable parameters and learning rate 0.00005. The recorded dtype is `auto`. The runner chooses BF16 or FP16 at runtime and the released configuration does not establish which was used. The fixed non-thinking chat prompt in fit.py masks prompt tokens during training. Control includes the initial zero-update adapter.
- Helsinki-NLP/opus-mt-de-en uses learning rate 0.00001. Long passages exceed 512 positions. Loading the checkpoint directly at 2,048 failed on stored tables. The corrected run first loads native weights, extends the fixed sinusoidal tables to 2,048 and checks all original positions. Both control and tuned model use the extension. No passage truncation. Extrapolation beyond native positions is a limitation.
- An initial L4 allocation timed out. The first T4 session disappeared during Qwen baseline generation. The completed trials started over on a replacement T4. No partial results entered the comparison. GPU process peaks were 10.01 GiB for Qwen and 2.44 GiB for OPUS. Measured trial times covering transfer to GPU, base generation, training, saving and tuned generation were 6,330 and 258 seconds respectively. Model downloads and final scoring excluded. The meter initially showed 3.07 units at shutdown. The later reading was 3.18 units including retries (71.55 to 68.37), with zero active assignments. No purchases.
- The coordinator holds private prediction CSVs, loss histories, Qwen adapter and OPUS checkpoint. No weights or source text are redistributed. Independent review pending.

## Reproduction

Use an isolated checkout with the frozen [data](../../../data/phase1.md). The successful Colab run used Python 3.13, torch 2.14.1+cu130, Transformers 4.57.6, PEFT 0.18.0, bitsandbytes 0.49.2, Accelerate 1.16.0, SentencePiece 0.2.3, sacremoses, SciPy 1.16.3 and SacreBLEU 2.5.1. GPU operations may vary. These scripts preserve the trial implementation and immutable model revisions. The staging commands avoid modifying the general runner. Only reproduce on authorized resources. Use fresh output directories after failures.

```bash
set -eu
d="$PWD/research/runs/Meyer-01"
(cd "$d" && sha256sum -c SHA256SUMS)
stage=$(mktemp -d "$PWD/data/local/replay-XXXXXX")
mkdir -p "$stage/translation" "$stage/data/local"
cp "$d/fit.py" "$stage/translation/"
touch "$stage/translation/__init__.py"
cp -r evaluation "$stage/"
cp data/local/meyer-{train,dev}.jsonl "$stage/data/local/"
(cd "$stage" && python "$d/start.py" F3 F1)
PYTHONPATH=. python "$d/verify.py" --replay "$stage/data/local/fits" > "$stage/aggregate.json"
```

For the **original** run, skip training. From the repository root, point the
verifier at the private directory containing F1 and F3. The default checks
the inventory against the file hashes in `results.json`. Use `--replay` only
for a fresh run of the same recipe. Its files can differ from the original,
so compare metrics and intervals separately from run-dependent hashes and timing.

```bash
PYTHONPATH=. python "$d/verify.py" "$PRIVATE_FITS"
# Synthetic checks only, no private artifacts required
python -m unittest discover -s "$d" -p test_verify.py
```

Both modes check the local checksums, required adapter or checkpoint files,
configuration, train and development digests, ordered subset digest, one
epoch of 484 finite loss entries and scores recomputed from both CSVs.
The checks run even under `python -O`. They validate recorded evidence and
do not load the weights or attest to how the predictions were generated.

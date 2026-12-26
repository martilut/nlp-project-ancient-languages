# Methods · Matched Meyer development comparisons

Shared replay for F2, S4, H4, S2, C1, B1, H1, H2 and H6. 26 December UTC. Exploratory, independent verification pending. No new model condition is registered on this methods page. See each task report for its own rows. Main `3b654b20ec321212f77495286b72706e420e2a26`.

## Design and source limits

[Initial analysis plan](prior.md) and [extension adding matched adapted Qwen](extension.md). These are private working plans recorded before the corresponding measurements. There is no independent timestamp or external preregistration. The earlier published Qwen scores were already known. The incremental diagnostics on role wording, subgroup composition, censoring and human review logistics are post hoc.

Use only pinned train and development files in [the data card](../../../data/phase1.md). Joachim Meyer, 1570. German transcription by Michael Chidester, English by Rebecca L. R. Garber. Preserve the project's attribution and restrictions. For H4 see [the separate sources and conditions](../../../data/expanded.md). No held-out data, external model APIs or new purchases. The original C1 notebook is [here](../../../translation/notebooks/01_translation_baselines.ipynb). Qwen adapter and subset provenance come from [QDUEL-01](../QDUEL-01/report.md) and [the partial fits](../S4-AngrySigma-20261225-01/report.md). Treat each checkpoint's terms separately. This package distributes no data or model.

| Folder | Base and tokenizer | Revision |
|---|---|---|
| nllb | [facebook/nllb-200-distilled-600M](https://huggingface.co/facebook/nllb-200-distilled-600M/tree/f8d333a098d19b4fd9a8b18f94170487ad3f821d) | `f8d333a098d19b4fd9a8b18f94170487ad3f821d` |
| opus | [Helsinki-NLP/opus-mt-de-en](https://huggingface.co/Helsinki-NLP/opus-mt-de-en/tree/1a922f3b32a8e809e17a47d4b32142d8105924e5) | `1a922f3b32a8e809e17a47d4b32142d8105924e5` |
| q06 | [Qwen/Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B/tree/c1899de289a04d12100db370d81485cdf75e47ca) | `c1899de289a04d12100db370d81485cdf75e47ca` |
| q17 | [Qwen/Qwen3-1.7B](https://huggingface.co/Qwen/Qwen3-1.7B/tree/70d244cc86ccca08cf5af4e1e306ecf908b1ad5e) | `70d244cc86ccca08cf5af4e1e306ecf908b1ad5e` |
| q8 | [Qwen/Qwen3-8B](https://huggingface.co/Qwen/Qwen3-8B/tree/b968826d9c46dd6066d109eabc6255188de91218) | `b968826d9c46dd6066d109eabc6255188de91218` |
| q4 | [Qwen/Qwen3-4B](https://huggingface.co/Qwen/Qwen3-4B/tree/1cfa9a7208912126459214e8b04321603b3df60c) | `1cfa9a7208912126459214e8b04321603b3df60c` |

All translations use one example at a time and greedy generation. Controls and adapted outputs share their own precision, source rules and generation limits. Decoder details and special tokens are in [trial.py](replay/trial.py), [the direct prompt](replay/c1.py) and [the matched adapter replay](replay/qnorm.py). The archived Qwen uses NF4 double quantization, BF16 computation and a shorter instruction. Direct Qwen uses FP16 computation, a different prompt and a larger cap. Keep these baselines separate. Experimental fits never paired development English with loss computation.

Both MT recipes retain every example. Extend the fixed sinusoidal tables to 2,048 positions and verify the original prefix. NLLB uses attention and feed-forward LoRA with rank 16, scaling parameter 32, dropout 0.05. OPUS tunes all 73,886,208 parameters. Constant rates 0.0001 and 0.00001 respectively, PyTorch AdamW defaults, gradient clipping at norm 1, FP32 tensors, one step per passage for one epoch with no selection. AdamW restarts before the final pass in both H4 warm starts. Fresh bases per fraction and seed. One full matched base per MT family applies to its curve. The previous Qwen runs each regenerated the base. The S4 analysis checks that the reference control is the same. Paired comparisons concern recipes under matched example counts. They cannot isolate model architecture.

## Compute and failures

The prespecified upper bound was 12 simultaneous single-H100 trials, 120 allocated minutes each and 24 GPU-hours total. Effective scheduler limit per submitted job was 115 minutes, weight 1. Workflow retries were disabled. The cloud scheduler replaced a lost 8B worker within the same operation. The initial worker disappeared from its node during staging after 411.52 seconds and produced no scores. Every allocation counts toward the total. Peak simultaneous allocations were 8. [Resource ledger](resources.json) records 3.8458 new GPU-hours across all attempts, including failed setup and the worker with no output. No repeated run was selected on quality. M1, M5 and M7 were replaced after offline dependency repair. D7 and D4 used a corrected timer import. Q4 stopped before allocation. For D8 the staging stream was interrupted. The already written prefix was verified against a reconstructed byte stream before appending the balance, verifying the full archive and starting one workflow. Jobs serving multiple analyses are counted once. This ledger excludes historical QDUEL and S4 time, CPU work and time queued before allocation.

| Job | Recipe | GPU min | Observations or stop reason |
|---|---|---:|---|
| D06 | Q06 | 20.429 | q6-base |
| D17 | Q17 | 14.537 | q17-base |
| D4 | Q4 | 23.384 | q4-base, q4-base_norm |
| D7 | M7 | 7.436 | nllb-base, nllb-base_norm |
| D8 | Q8 | 27.215 | q8-base |
| M1 | – | 3.269 | offline installer lacked cloudpickle, stopped before model load |
| M2 | M2 | 10.064 | nllb-10, nllb-25 |
| M3 | M3 | 10.260 | nllb-50, nllb-75 |
| M4 | M4 | 12.010 | nllb-s123, nllb-s7 |
| M5 | – | 2.523 | offline installer lacked cloudpickle, stopped before model load |
| M6 | M6 | 7.786 | opus-letters, opus-replay, opus-s123, opus-s7 |
| M7 | – | 2.532 | offline installer lacked cloudpickle, stopped before model load |
| Q4 | – | 0.000 | canceled during input staging to fix timing import, GPU skipped |
| QN | QN | 52.734 | q4fit-alternate, q4fit-tuned, q4fit-tuned_norm |
| R1 | M1 | 15.896 | nllb-100, nllb-control, nllb-norm |
| R5 | M5 | 11.726 | opus-10, opus-100, opus-25, opus-50, opus-75, opus-control, opus-norm |
| R7 | – | 8.949 | timing import missing before first prediction, stop requested during failure return |

## Offline reproduction

Use a fresh private workspace on a compatible single H100. Inputs, results and caches must stay outside tracked paths. Prepare the indicated base files and native tokenizers from the fixed revisions, subject to project permissions. Use Python 3.12.11, CUDA 13.0 PyTorch 2.14.0 and the matching [MT](replay/mt.txt) or [Qwen](replay/qwen.txt) package list. The scoring CPU environment uses Python 3.12, NumPy 2.3.5, SciPy 1.16.3, SacreBLEU 2.5.1 and safetensors. No remote model code. Use authorized local copies only.

Each job directory needs the [replay](replay) files and an empty result/ folder. Under data/ place the verified Meyer train and dev JSONL, plus meyer-normalized.jsonl from the seed-42 N1-Op26 replica. Only the latter file's ID and German fields are accepted. For M6 add bullinger-synthetic-train.jsonl. In models/ use the short directory names above except for q4, which uses hub/models--Qwen--Qwen3-4B/snapshots/ followed by the revision. For QN place the two original QDUEL-01 adapter files under adapter/. Their digests are checked. Run only a selected successful recipe under an approved compute budget. The driver expects PYTHONPATH to include the checked-out project and the replay directory. The working directory must be writable and private.

```bash
umask 077
export HF_HUB_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1 TRANSFORMERS_OFFLINE=1 TOKENIZERS_PARALLELISM=false
set -eu
mkdir result
case "$RECIPE" in
 M6) python inputs.py data models/opus
     python trial.py M6 ;;
 QN) python qnorm.py ;;
 M1|M2|M3|M4|M5|M7|Q06|Q17|Q4|Q8) python trial.py "$RECIPE" ;;
 *) exit 2 ;;
esac
echo exit=0 >result/status
```

With a successful result/status file containing an exit=0 line and intact per-run checksums, score from a separate CPU process. REPO is the clean pinned checkout, CODE is the absolute replay directory. The list of successful job directories must exclude setup failures and duplicates. Use the original private archives for the last two flags when available. They are essential for full S4 reproduction.

```bash
export PYTHONPATH="$REPO:$CODE" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python "$CODE/score.py" "$DATA" scores --job "$@" --qduel "$QDUEL" --s4 "$S4"
python "$CODE/compare.py" "$DATA" scores comparisons.json
python "$CODE/diagnose.py" "$DATA" scores diagnostics "$@"
```

These CPU commands create private arrays and review packets, never publication material. The screen in relations.py uses the word and slot routines from [CPU-03, PR 30](https://github.com/martilut/nlp-project-ancient-languages/blob/595854c049532cdff6fcd99f9c12ec9447e26295/research/cpu26/cpu03.py). It counts unique reference tuples per passage, including 93 side and 29 edge tuples but only two action tuples. Interpret it as wording evidence. The 24-item panel draws one per chapter then fills eight per weapon in deterministic hash order. Presentation order is randomized and the key is retained separately. Keep every generated artifact private except approved aggregates.

Board conditions: study

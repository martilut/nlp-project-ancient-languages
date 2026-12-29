# Q38-AS-20261229-01 · Qwen3.8-27B on Meyer

Q38 · AngrySigma · 29 Dec 2026 UTC · exploratory · complete

**The tuned model scored 70.5874 chrF, up 3.1695 over the archived 14B fit.** The paired 95% chapter interval was [+2.4278, +3.6636]. Omitting any one chapter retained a gain of 2.92–3.45 points. Excluding nine passages with an eight-word German training match left 70.2438 versus 66.9313 on 89 passages, a difference of +3.3124 [+2.7891, +3.7265].

| System | chrF | chrF++ | BLEU | Matched cues / 140 | Cue F1 |
|---|---:|---:|---:|---:|---:|
| REMATCH8 | 65.9484 | 64.7676 | 40.7528 | 128 | .9143 |
| SIZE14 | 67.4179 | 66.2218 | 42.1781 | 125 | .9025 |
| Qwen3.8-27B base | 52.6379 | 50.8635 | 22.2806 | 121 | .7961 |
| Qwen3.8-27B tuned | **70.5874** | **69.4802** | **47.1741** | 129 | .9314 |

The change from its own base was +17.9494 [+15.5249, +19.8603]. The gain over 8B was +4.6390 [+4.2027, +4.9891]. The untuned 27B trailed the tuned 14B by 14.7800. In the aggregate JSON, 42 denotes REMATCH8 and 14B denotes SIZE14.

Of 137 detected cues, 129 matched. The model matched 87 of 93 side cues and 28 of 29 edges. Only two of four detected actions matched the two reference slots. Inspect 953 for missed and added cues, 1441 for a recovered match and 1455 for four matches despite lower sentence chrF. These are exploratory examples.

## Model and attempts

The text path uses Qwen3_5ForCausalLM, double NF4 and BF16 compute. LoRA targets 12 projection types including the linear attention projections in [qport.py](worker/qport.py). There were 116,727,808 trainable parameters in 992 tensors. Pre-clipping gradient norms exceeded one on 481 of 484 steps. Peak allocated memory was 37,588,413,440 bytes.

| Attempt | GPU seconds | Outcome |
|---|---:|---|
| H100 | 1169.627145 | Offline kernel unavailable at load |
| H200 recovery 1 | 273.017786 | Worker went offline |
| H200 recovery 2 | 14.160750 | Container layer unpack ended early |
| H200 recovery 3 | 2527.725283 | Completed one fit and both evaluations |

The first three attempts produced no usable predictions. Recovery disabled optional hub kernels, retained the native text template, fixed dictionary access for prompt width and excluded failed hosts. The successful worker spent 436.053 s loading and scoring the base, 603.816 s training and saving, and 411.145 s evaluating the adapter. Including setup, return and losses, usage was 3984.530964 of 14,400 authorized GPU seconds.

## Design and limits

Before allocation we fixed the primary contrast against [SIZE14](../SIZE14-AS-20261229-01/report.md), own-base and [REMATCH8](../REMATCH8-AS-20261228-01/report.md) comparisons, seed 42, data, schedule and stopping rule. Registration on the public board is retrospective. The source snapshot was [f559ae7](https://github.com/martilut/nlp-project-ancient-languages/tree/f559ae7d836ce177920fcb6294ec6e06b3eb5193). The [data card](../../../data/phase1.md) describes provenance and rights. Only the 484 Meyer training pairs supplied supervision. Development inputs on the worker contained German and ID only. We locked outputs before scoring against Garber locally. Test stayed sealed. The ordered development ID SHA-256 is `d35a10d99dd57109cddba138de58e8fc58426e45929ec7c53f5e30a4deb1c943` using Python default JSON encoding of the integer list.

We used one fit, LoRA rank 16, alpha 32, dropout .05 and 484 single-pair AdamW updates. Only the answer and EOS contributed to loss. Warm up over 24 steps to 5e-5, then decay by cosine to 5e-6. Clip global gradient norm at one. Use the same translation instruction before and after tuning, native thinking disabled, left padding in batches of 16 and greedy decoding up to 896 new tokens. The approved setup recoveries expanded the original retry allowance after failures. Each preserved the single-fit budget and stopped after a completed result. No score-based retries.

Every system scored all 98 passages. Both new arms had 98 stops, zero empty outputs, zero caps and zero reasoning markers. The only automatic warning was repetition on tuned ID 1427. The tuned model matched **one of three negation cues**. The lexical detector can miss valid alternatives and count unrelated words. Blinded human checks of action roles and negation are still needed.

[Aggregate scores](aggregate.json) include metric signatures, relation counts, chapter omissions and paired percentile intervals from 10,000 resamples of the seven chapters with replacement, seed 42. Each draw uses the same chapters for both systems and recomputes corpus chrF. These estimates condition on one training seed and one English reference. Repeated dev use, possible pretraining exposure and reference style limit generalization. Architecture, tokenizer, template, adapter targets, precision and runtime vary across systems. Parameter count alone cannot explain the difference.

## Reproduction

[Inventory](inventory.json) pins inputs, model files, outputs and adapter hashes. AngrySigma retains the restricted texts, predictions, token traces, checkpoints and logs privately. The public [worker](worker/driver29.py) uses the successful driver, loader and evaluator plus three unchanged modules from the SIZE14 snapshot, all checked by [prepare.py](prepare.py).

From the repository root, use absolute paths. Set DEV and TRAIN to the authorized frozen JSONL files. ARCHIVE contains the two archived files q14-42/tuned.csv and q8-42/tuned.csv. OUTPUT holds the original base.csv, tuned.csv, base.trace and tuned.trace for this study. CPU replay uses Python 3.12 with SacreBLEU 2.5.1, NumPy and SciPy. Run in Bash.

```bash
set -eo pipefail
r=research/runs/Q38-AS-20261229-01
(cd "$r" && shasum -a 256 -c SHA256SUMS && python -B -m unittest test_replay)
python "$r/replay.py" "$DEV" "$ARCHIVE" "$OUTPUT" | cmp "$r/aggregate.json" -
python "$r/check_traces.py" "$DEV" "$OUTPUT" | cmp "$r/coverage.json" -
```

For a new fit, use one H200, a clean Python 3.12.11 environment with CUDA 13.0 and the [pinned packages](requirements.txt). Set WORK to a new private directory outside the repository. Prepare on the trusted host and give only the staged directory to the offline worker. Keep the archived comparators fixed. The fresh scoring flag relaxes only the two new prediction hashes. The trace audit above checks the original artifacts.

```bash
umask 077
python -m pip install -r "$r/requirements.txt"
python "$r/prepare.py" "$DEV" "$TRAIN" "$WORK"
hf download Qwen/Qwen3.8-27B --revision 37561816e66b5b9153b1b64c10968c18c1e6f4a0 --local-dir "$WORK/model"
(cd "$WORK" && sha256sum -c model.sha256 && USE_HUB_KERNELS=0 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false python -B driver29.py)
python "$r/replay.py" "$DEV" "$ARCHIVE" "$WORK/results/q27-42" --fresh > "$WORK/fresh.json"
```

## Review

Independent review pending. Please check the comparison against the archived controls, output coverage, recovery history and interpretation of the technical cues.

Board conditions: Q38-AS-20261229-01-kernel, Q38-AS-20261229-01-offline, Q38-AS-20261229-01-layer, Q38-AS-20261229-01-base, Q38-AS-20261229-01-tuned

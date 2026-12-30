# Q4MOE-AS-20261229-01 · Qwen4-35B-A3B on Meyer

Q4MOE · AngrySigma · 29 Dec 2026 UTC · exploratory · complete

**Qwen4 scored 65.6802 chrF after tuning.** Its difference from SIZE14 was −1.7377 [95% paired chapter interval −2.7222, −0.9395]. All seven chapter omissions favored SIZE14. Excluding nine passages with an eight-word German training match left 65.2218 versus 66.9313 on 89 passages, a difference of −1.7095 [−2.7446, −0.9522].

| System | chrF | chrF++ | BLEU | Matched cues / 140 | Cue F1 |
|---|---:|---:|---:|---:|---:|
| REMATCH8 | 65.9484 | 64.7676 | 40.7528 | 128 | .9143 |
| SIZE14 | 67.4179 | 66.2218 | 42.1781 | 125 | .9025 |
| Qwen4 base | 49.9986 | 48.1850 | 17.9094 | 102 | .7234 |
| Qwen4 tuned | **65.6802** | **64.5797** | **40.4546** | 124 | .8857 |

Tuning gained +15.6815 [+13.1562, +17.0560] over its own base. Against 8B, the difference was −0.2682 [−1.1121, +0.1896]. The interval spans zero. The A3B mixture activates about 3B parameters per token. These results give no estimate of equal-compute efficiency or the effect of routing in isolation.

Of 140 detected cues, 124 matched. The model matched 85 of 93 side cues and 27 of 29 edges. Both reference action slots matched, but the detector found nine actions. Check for spurious additions and false positives before interpreting this as action fidelity.

## Model and attempts

The [text loader](worker/qport.py) retained the frozen router and all 256 BF16 experts with top-eight routing. It joined 128 lexical slices in numeric order for BF16 n-gram lookup on CPU. Dense attention and shared feed-forward projections used double NF4 with BF16 compute. The compatibility tokenizer supplied the native template with reasoning effort off. The worker used chunked response loss, non-reentrant checkpointing and 21,166,080 trainable parameters in 620 tensors. Gradient norms exceeded one on all 484 steps. Peak allocated GPU memory was 73,010,064,896 bytes. Thirty cached weight shards matched the pinned revision byte for byte. All 33 were verified.

| Attempt | GPU seconds | Outcome |
|---|---:|---|
| H100 request | 0 | Withdrawn before allocation |
| H200 request | 0 | Incompatible scheduler options |
| H200 first worker | 1689.281420 | Prompt width used attribute access on a dictionary before any predictions or updates |
| H200 setup | 0.689373 | Artifact fetch failed across nine short setup allocations, charged conservatively |
| H200 final worker | 3108.297422 | Completed one fit and both evaluations |

The corrected evaluator reads the input dictionary by key. The archived driver includes the H200 guard applied before launch. The final placement excluded failed hosts. Base loading and evaluation took 501.272 s, training and saving 557.662 s and tuned evaluation 380.655 s. Including setup, return and losses, usage was 4798.268215 of 28,800 authorized GPU seconds.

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
r=research/runs/Q4MOE-AS-20261229-01
(cd "$r" && shasum -a 256 -c SHA256SUMS && python -B -m unittest test_replay)
python "$r/replay.py" "$DEV" "$ARCHIVE" "$OUTPUT" | cmp "$r/aggregate.json" -
python "$r/check_traces.py" "$DEV" "$OUTPUT" | cmp "$r/coverage.json" -
```

For a new fit, use one H200, a clean Python 3.12.11 environment with CUDA 13.0 and the [pinned packages](requirements.txt). Set WORK to a new private directory outside the repository. Prepare on the trusted host and give only the staged directory to the offline worker. Keep the archived comparators fixed. The fresh scoring flag relaxes only the two new prediction hashes. The trace audit above checks the original artifacts.

```bash
umask 077
python -m pip install -r "$r/requirements.txt"
python "$r/prepare.py" "$DEV" "$TRAIN" "$WORK"
hf download Qwen/Qwen4-35B-A3B --revision c93e56b88723044caa5fb44d752795e41f7a0cc8 --local-dir "$WORK/model"
(cd "$WORK" && sha256sum -c model.sha256 && PYTORCH_ALLOC_CONF=expandable_segments:True OMP_NUM_THREADS=6 HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false python -B driver29.py)
python "$r/replay.py" "$DEV" "$ARCHIVE" "$WORK/results/q4-42" --fresh > "$WORK/fresh.json"
```

## Review

Independent review pending. Please check the comparison against the archived controls, output coverage, recovery history and interpretation of the technical cues.

Board conditions: Q4MOE-AS-20261229-01-withdrawn, Q4MOE-AS-20261229-01-scheduler, Q4MOE-AS-20261229-01-decode, Q4MOE-AS-20261229-01-setup, Q4MOE-AS-20261229-01-base, Q4MOE-AS-20261229-01-tuned

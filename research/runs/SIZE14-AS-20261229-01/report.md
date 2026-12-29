# SIZE14 · Qwen3-14B improved Meyer chrF while matching fewer explicit relations

SIZE14-AS-20261229-01 · AngrySigma · 29 Dec 2026 UTC · exploratory · complete

**Qwen3-14B gained 1.470 chrF over the matched 8B fit** on 98 Meyer development passages. The paired 95% chapter interval was [+0.974, +1.984]. The gain persisted in every leave-one-chapter-out comparison and after removing nine passages with eight-word German training overlap. The automated relation check moved in the opposite direction.

## Results

| System | chrF | chrF++ | BLEU | Relation F1 | chrF on 89 |
|---|---:|---:|---:|---:|---:|
| 14B before training | 48.74138 | 46.91338 | 18.38994 | 0.6474 | 48.72602 |
| 8B seed 42, matched | 65.94837 | 64.76755 | 40.75284 | 0.9143 | 65.49120 |
| 8B seed 7, best of three | 66.37023 | 65.17170 | 41.06158 | 0.9149 | 66.01690 |
| 14B seed 42, tuned | 67.41791 | 66.22183 | 42.17805 | 0.9025 | 66.93135 |

| Tuned 14B minus comparator | 98 passages, chrF [95%] | 89 passages, chrF [95%] |
|---|---:|---:|
| 8B seed 42, primary | +1.470 [+0.974, +1.984] | +1.440 [+0.993, +1.917] |
| Own base | +18.677 [+15.877, +20.683] | +18.205 [+15.572, +19.966] |
| 8B seed 7 | +1.048 [+0.508, +1.353] | +0.914 [+0.333, +1.311] |

The primary gain ranged from +1.299 to +1.723 when dropping one chapter. The [relation detector](../Meyer-Op26/replay/relations.py) matched 125 of 140 reference slots for 14B and 128 for the matched 8B. Inspect IDs 955, 1445 and 1447 for the three lost matches. The detector depends on explicit wording and can miss valid paraphrases. Only two action slots were present in the reference under its rules. Human action review is pending. The repetition screen flagged one tuned output and no base outputs. Neither system triggered a possible German flag. All 196 new generations reached EOS, with no empty, missing or capped outputs.

## Design and cost

The question was whether scaling the Qwen3 checkpoint improves translation under the same seed-42 recipe. Compare with the archived [REMATCH8](https://github.com/martilut/nlp-project-ancient-languages/pull/68) seed 42. The seed 7 comparison is secondary and reflects selection on development data. Only one 14B fit was run. Model width also changes the number of trainable adapter parameters. There is no estimate of between-seed variability for 14B.

Start from Qwen/Qwen3-14B revision `40c069824f4251a91eefaf281ebe4c544efd3e18`. Measure the initial base, fit one pass on 484 training pairs, save the adapter and evaluate it once. Use seed 42, the archived membership and shuffle, answer-only loss including EOS, AdamW, rank 16 LoRA with alpha 32 and dropout 0.05 on all seven attention and MLP projections. The 40 layers produced 560 tensors with 64,225,280 trainable parameters. Warm up for 24 single-example updates to 5e-5 then decay by cosine to 5e-6. All 484 steps were finite. Before clipping, 480 gradient norms exceeded 1.0. See the [training summary](training.json).

One H100 80 GB used 1,921.079 allocated seconds of a 9,000-second cap. Scheduler time was 1,925.381 seconds. Base measurement took 318.406 seconds and the tuned arm took 564.922 including 284.039 for training and saving. Peak allocated memory was 23,908,168,192 bytes. One attempt, no failures or retries. Billing unavailable. The table and registry use the same dev panel throughout.

## Evaluation and limitations

The plan and membership were fixed privately before allocation. The board entry is retrospective. The source was [f559ae7](https://github.com/martilut/nlp-project-ancient-languages/tree/f559ae7d836ce177920fcb6294ec6e06b3eb5193). Use the [phase-one data card](../../../data/phase1.md) for rights, provenance and split construction. This experiment uses the Garber reference only. The ordered development ID digest is `d35a10d99dd57109cddba138de58e8fc58426e45929ec7c53f5e30a4deb1c943` using SHA256 of Python's default JSON serialization of the integer list. The worker received German-only evaluation inputs. No test access. Exposure during pretraining and the effects of fixed reference wording remain unknown.

Use the original translation prompt with thinking off, left padding in batches of 16, double NF4 quantization with BF16 compute, greedy generation and a limit of 896 new tokens. [Coverage](coverage.json) uses the first stop token inclusive from private traces. The CSV limit flag is a legacy diagnostic. Intervals use the paired percentile distribution of corpus chrF differences over 10,000 chapter draws with replacement, seed 42. They condition on these models and seven chapters. [Aggregate evidence](aggregate.json) includes chapter omissions, both panels, automatic flags, metric signatures and relation counts. Interpret the relation proxy cautiously. No blinded technical validation was performed.

## Reproduction

The [inventory](inventory.json) lists worker input and output digests, model files, package pins and timings. Use Python 3.12.11, PyTorch 2.14.0 with CUDA 13.0 and the listed packages. The [worker code](worker/driver29.py) is preserved byte for byte, including its import layout. Keep the staging folder outside the repository. Use a fresh directory for every attempt. Stop after the frozen run, retain failed evidence separately and never select a replacement based on scores.

From the repository root, set `WORK` to an unused private directory, `DEV` to the authorized Meyer development JSONL and `ARCHIVE` to the private REMATCH8 results directory with the original q8-42 and q8-7 subdirectories. Set `TRAIN` to the authorized frozen 484-pair training JSONL. The worker checks its tokenized shuffle against the recorded seed-42 order.

```bash
r=research/runs/SIZE14-AS-20261229-01
(cd "$r" && shasum -c -a 256 SHA256SUMS && python -m unittest test_replay)

python "$r/prepare.py" "$DEV" "$WORK" --train "$TRAIN"
hf download Qwen/Qwen3-14B --revision 40c069824f4251a91eefaf281ebe4c544efd3e18 --local-dir "$WORK/model"
(cd "$WORK" && HF_HUB_OFFLINE=1 python -B driver29.py)
python "$r/replay.py" "$DEV" "$ARCHIVE" "$WORK/results/q14-42" --fresh > "$WORK/new.json"
```

For archived scoring alone, set `OUTPUT` to the directory containing the recorded base.csv and tuned.csv. This needs the pinned private CSV files, the dev file, the repository evaluator and SacreBLEU 2.5.1, NumPy and SciPy. It does not need GPU access.

```bash
python "$r/replay.py" "$DEV" "$ARCHIVE" "$OUTPUT" > replayed.json
cmp "$r/aggregate.json" replayed.json
```

The default scorer checks prediction hashes. The explicit fresh mode permits new challenger predictions while keeping all comparator hashes fixed. Traces require separate private verification. AngrySigma retains text, predictions, checkpoints, token traces and logs. Only aggregate evidence, code and hashes are included here.

## Review

Independent review pending. Please check the controls, reference separation, coverage, paired chapter analysis and the limits of the technical interpretation.

Board conditions: SIZE14-AS-20261229-01-base, SIZE14-AS-20261229-01-tuned

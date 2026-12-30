# TOKEN8 · Token averaging did not clearly improve on a single Qwen3-8B adapter

TOKEN8-AS-20261229-01 · AngrySigma · 29 Dec 2026 UTC · exploratory · complete after one setup recovery

**Equal-weight next-token averaging reached 66.278 chrF**, down 0.092 from the strongest archived seed on 98 Meyer development passages. The paired 95% chapter interval was [−0.241, +0.088]. This run gives no clear reason to pay for three adapter passes per generated token on this panel.

## Results

| System | chrF | chrF++ | BLEU | Relation F1 | chrF on 89 |
|---|---:|---:|---:|---:|---:|
| Seed 7, best archived single | 66.37023 | 65.17170 | 41.06158 | 0.9149 | 66.01690 |
| Sentence agreement | 66.30451 | 65.12020 | 41.15649 | 0.9071 | 65.82391 |
| Seed 42 | 65.94837 | 64.76755 | 40.75284 | 0.9143 | 65.49120 |
| Token averaging | 66.27804 | 65.11100 | 41.04892 | 0.9143 | 65.84747 |

| Token averaging minus comparator | 98 passages, chrF [95%] | 89 passages, chrF [95%] |
|---|---:|---:|
| Seed 7, primary | −0.092 [−0.241, +0.088] | −0.169 [−0.372, +0.066] |
| Sentence agreement | −0.026 [−0.190, +0.310] | +0.024 [−0.122, +0.338] |
| Seed 42 | +0.330 [−0.041, +0.875] | +0.356 [−0.026, +0.968] |

The primary difference stayed negative in all seven chapter omissions, from −0.129 to −0.028. The 89-passage sensitivity screen excludes eight-word German training overlap. All 98 new translations reached EOS. No empty, missing or capped outputs. One repetition flag and no possible German flags. The [relation detector](../Meyer-Op26/replay/relations.py) matched 128 of 140 reference slots versus 129 for seed 7. Check the hand target on dev ID 1441. Explicit wording affects this proxy. Human action review remains pending.

## Design and cost

Load the three frozen [REMATCH8](https://github.com/martilut/nlp-project-ancient-languages/pull/68) adapters in order 42, 7, 123 on the same Qwen/Qwen3-8B checkpoint `b968826d9c46dd6066d109eabc6255188de91218`. No new training. For each token, condition each adapter on the same prefix with its own KV cache, average the three FP32 softmax distributions equally and take greedy argmax, breaking exact ties by lowest token ID. Sentence agreement instead selects among three finished translations using symmetric sentence chrF. Both methods operate without English references. Seed 7 was chosen as the comparator after its earlier win on this same dev set.

The [controls](controls.json) found distinct adapter logits and matching top predictions for the cached and full-prefix checks. All 252 LoRA B tensors per adapter had nonzero elements. Two archived seed 7 prompts were also decoded alone in a smaller batch at the original padded width. One matched exactly. The other omitted one token at position 59, returning 154 tokens including EOS versus 155 previously. The cause is unresolved. The original seed 7 predictions remained fixed for the primary comparison. Interpret small differences cautiously.

The first package lacked translation.run_environment and stopped during import before model loading. It used 584.573 H100 seconds. One recovery added the missing dependency and returned the complete panel in 1,445.887 allocated seconds. The successful program took 806.991 seconds including controls. Peak allocation was 31,648,074,240 bytes. Total allocation on one H100 80 GB was 2,030.460 seconds of a 7,200-second cap, including the loss. Total scheduler time was 2,043.321 seconds. Billing unavailable. Both attempts are registered.

## Evaluation and limitations

The plan and membership were fixed privately before allocation. The board entry is retrospective. The source was [f559ae7](https://github.com/martilut/nlp-project-ancient-languages/tree/f559ae7d836ce177920fcb6294ec6e06b3eb5193). Use the [phase-one data card](../../../data/phase1.md) for rights, provenance and split construction. This experiment uses the Garber reference only. The ordered development ID digest is `d35a10d99dd57109cddba138de58e8fc58426e45929ec7c53f5e30a4deb1c943` using SHA256 of Python's default JSON serialization of the integer list. The worker received German-only evaluation inputs. No test access. Exposure during pretraining and the effects of fixed reference wording remain unknown.

Use the original translation prompt with thinking off, left padding in batches of 16, double NF4 quantization with BF16 compute, greedy generation and a limit of 896 new tokens. [Coverage](coverage.json) uses the first stop token inclusive from private traces. The CSV limit flag is a legacy diagnostic. Intervals use the paired percentile distribution of corpus chrF differences over 10,000 chapter draws with replacement, seed 42. They condition on these models and seven chapters. [Aggregate evidence](aggregate.json) includes chapter omissions, both panels, automatic flags, metric signatures and relation counts. Interpret the relation proxy cautiously. No blinded technical validation was performed.

## Reproduction

The [inventory](inventory.json) lists worker input and output digests, model files, package pins and timings. Use Python 3.12.11, PyTorch 2.14.0 with CUDA 13.0 and the listed packages. The [worker code](worker/driver29.py) is preserved byte for byte, including its import layout. Keep the staging folder outside the repository. Use a fresh directory for every attempt. Stop after the frozen run, retain failed evidence separately and never select a replacement based on scores.

From the repository root, set `WORK` to an unused private directory, `DEV` to the authorized Meyer development JSONL and `ARCHIVE` to the private REMATCH8 results directory with the original q8-42 and q8-7 subdirectories. Include consensus.csv in the archive. Set `ADAPTERS` to the authorized directory with the three REMATCH8 adapter subdirectories named 42, 7 and 123, each holding adapter_config.json and adapter_model.safetensors.

```bash
r=research/runs/TOKEN8-AS-20261229-01
(cd "$r" && shasum -c -a 256 SHA256SUMS && python -m unittest test_replay)
PYTHONPATH="$r/worker" python "$r/test_mixture.py"
python "$r/prepare.py" "$DEV" "$WORK" --adapters "$ADAPTERS"
hf download Qwen/Qwen3-8B --revision b968826d9c46dd6066d109eabc6255188de91218 --local-dir "$WORK/model"
(cd "$WORK" && HF_HUB_OFFLINE=1 python -B driver29.py)
python "$r/replay.py" "$DEV" "$ARCHIVE" "$WORK/results/token8" --fresh > "$WORK/new.json"
```

For archived scoring alone, set `OUTPUT` to the directory containing the recorded mixture.csv. This needs the pinned private CSV files, the dev file, the repository evaluator and SacreBLEU 2.5.1, NumPy and SciPy. It does not need GPU access.

```bash
python "$r/replay.py" "$DEV" "$ARCHIVE" "$OUTPUT" > replayed.json
cmp "$r/aggregate.json" replayed.json
```

The default scorer checks prediction hashes. The explicit fresh mode permits new challenger predictions while keeping all comparator hashes fixed. Traces require separate private verification. AngrySigma retains text, predictions, checkpoints, token traces and logs. Only aggregate evidence, code and hashes are included here.

## Review

Independent review pending. Please check the controls, reference separation, coverage, paired chapter analysis and the limits of the technical interpretation.

Board conditions: TOKEN8-AS-20261229-01-setup, TOKEN8-AS-20261229-01-mixture

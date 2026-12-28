# REMATCH8 · Three Qwen3-8B fits and sentence agreement on Meyer

REMATCH8-AS-20261228-01 · AngrySigma · 28 Dec 2026 UTC · exploratory replication · complete after one infrastructure recovery

**The planned seed-42 replication scored 65.9484 chrF, within 0.0034 of the [earlier 65.9518 result](../LARGE-FT-senmour-01/report.md).** Across three seeds the mean was 65.9818 (sample SD 0.3728). Seed 7 led on chrF and the agreement rule led on BLEU. The best of three is a selection on development data. The evidence supports reproducibility of the earlier score, with meaningful variation across seeds.

## Results

All scores use the same Garber reference and 98 raw German passages in seven chapters. Each fresh base generated identical predictions. The last column excludes nine passages with eight-word German training overlap.

| Condition | chrF | chrF++ | BLEU | Gap to earlier chrF | chrF on 89 |
|---|---:|---:|---:|---:|---:|
| Fresh base × 3 | 46.8482 | 45.1484 | 17.4329 | −19.1036 | 46.8371 |
| Seed 42, primary | 65.9484 | 64.7676 | 40.7528 | −0.0034 | 65.4912 |
| Seed 7, recovered | 66.3702 | 65.1717 | 41.0616 | +0.4185 | 66.0169 |
| Seed 123 | 65.6268 | 64.4085 | 39.9520 | −0.3250 | 65.2024 |
| Agreement | 66.3045 | 65.1202 | 41.1565 | +0.3528 | 65.8239 |

Historical gaps use the published aggregate only. We lack the earlier per-passage predictions for a paired comparison. All 588 generated rows ended with EOS, with zero empty or capped outputs. The automatic screen flagged one repetition per tuned system and one in the consensus, with no possible German flags. Blinded action review remains pending.

| Paired difference | 98 passages, chrF [95%] | 89 passages, chrF [95%] |
|---|---:|---:|
| Agreement minus 42 | +0.356 [+0.075, +0.712] | +0.333 [+0.053, +0.745] |
| Agreement minus 7 | −0.066 [−0.292, +0.035] | −0.193 [−0.465, −0.023] |
| Agreement minus 123 | +0.678 [+0.459, +0.861] | +0.621 [+0.459, +0.741] |

The paired percentile intervals draw seven chapters with replacement 10,000 times at seed 42. They condition on these trained models and a single reference. See [all metrics, paired base contrasts and chapter omissions](aggregate.json). Selection maximizes mean symmetric sentence chrF against the other two hypotheses. It uses no English reference, with fixed tie priority 42, 7, 123. The rule chose 29, 41 and 28 predictions respectively, with five ties. Agreement requires three generations per passage.

For manual review, check dev IDs 953 (figure orientation and omitted bind), 1441 (hand target) and 1455 (thrust versus cut). Agreement and seed 7 differ on 55 passages. The project's [relation detector](../Meyer-Op26/replay/relations.py) changed its extracted sets on only these three. A shared error can escape detection, as can changes in word order. Check fidelity before recommending a system for use.

## Design, cost and deviations

The plan and selection code were fixed privately before the first allocation. This board submission is retrospective. The source was [8d80a0f](https://github.com/martilut/nlp-project-ancient-languages/tree/8d80a0f04b4342adfe7ba51875acb1ccafcf16a1), based on 5c2001d. The [data card](../../../data/phase1.md) gives provenance and rights. Only the 484 training pairs and German dev prompts reached the compute worker. No held-out test data, alternative checkpoints or outcome-dependent tuning. Generic pretraining exposure remains possible.

| Attempt in order | Scheduler seconds | H100 seconds | Outcome |
|---|---:|---:|---|
| 42 | 1182.880386 | 1170.406789 | Complete |
| 7 | 132.016422 | 117.627406 | Lost output, no verified fit |
| 123 | 1262.506070 | 1259.378358 | Complete |
| 7 recovery | 1263.471090 | 1260.302653 | Complete |

The scheduler lost the first seed-7 job and started a replacement that the monitor stopped. Both allocations count in the failed attempt. No usable output returned. A single manual recovery was authorized before the requesting reviewer saw any scores. The other two fits were scored before the new seed-7 fit returned. No existing fit was replaced. Inputs and scoring stayed fixed. All seeds had a 90-minute allocation limit including losses, 270 minutes total. One H100 80 GB at a time used 3,807.715206 allocated seconds (1.058 hours). Scheduler time was 3,840.873968 seconds. Each completed fit shares its allocation across base and tuned evaluation. Provider billing unavailable.

The worker used Python 3.12.11. [Package versions](versions.json) differ from the original in Torch, Accelerate, NumPy and SciPy. Quantization, Transformers, PEFT and SacreBLEU versions match. The wider private manifest included a final summary rewritten after hashing. All 18 frozen results passed their checksums. Independent local scoring reproduced the selection digest, metrics and intervals from the archived CSVs.

## Reproduction

Use an isolated checkout, the frozen [baseline](../../../translation/qduel_repeat.py), [QDUEL recipe](../QDUEL-01/replay/baseline.py) and the worker versions above. Install a CUDA-compatible Torch build. Place authorized Meyer JSONL files in data/local. Train SHA256 is `9dba1e0e085f51e9d2cd086a930dffa276508e58b11a7b27a1f7b6f2901d9d4d`. The development hash and the ordered selection digest are in aggregate.json. Use the raw, non-thinking prompt, seed-42 membership and a separate shuffle and initialization per seed. Use double NF4 with BF16 compute, all seven LoRA projections, rank 16, alpha 32, dropout 0.05, gradient norm limit 1, AdamW and the original warmup and cosine schedule. Fit one pass of 484 single-example updates. Decode greedily before and after tuning with batches of 16, left padding and a cap of 896 new tokens.

For a fresh reproduction in an authorized local environment run the following from the repository root. The private worker separated scoring and collected token traces. This equivalent local wrapper scores inline. Expect numerical variation. Use fresh output directories and retain interrupted evidence separately.

```bash
hf download Qwen/Qwen3-8B --revision b968826d9c46dd6066d109eabc6255188de91218 --local-dir model
sed 's/(8,42)\]/(8,42),(8,7),(8,123)]/' translation/qduel_repeat.py > repeat8.py
for seed in 42 7 123; do python repeat8.py "$seed" 8 || break; done
```

For the recorded replay, use the archived results folder with q8-42, q8-7 and q8-123, each containing base.csv and tuned.csv. The digest check deliberately rejects a new run under the archived identity. To score fresh files, use the explicit fresh mode below, which computes separate input digests. Never replace the archive.

```bash
r=research/runs/REMATCH8-AS-20261228-01
(cd "$r" && shasum -a 256 -c SHA256SUMS && python -m unittest test_replay)
python "$r/replay.py" data/local/meyer-dev.jsonl results > replayed.json
cmp "$r/aggregate.json" replayed.json
# Fresh runs only, with distinct results and separate output
python "$r/replay.py" data/local/meyer-dev.jsonl results --fresh > new-run.json
```

AngrySigma retains the private adapters, inputs, logs, traces and predictions. [Artifact hashes](inventory.json) and [coverage](coverage.json) support an authorized audit. The public tests check aggregate consistency and synthetic selection. Raw texts and model weights are excluded.

## Review

Independent review pending. Please check the recovery, seed labels, reference isolation, uncertainty and limits on historical comparisons. A fixed token-level ensemble could test whether averaging predictions before word choice helps with shared errors.

Board conditions: REMATCH8-AS-20261228-01-base-42, REMATCH8-AS-20261228-01-tuned-42, REMATCH8-AS-20261228-01-lost-7, REMATCH8-AS-20261228-01-base-123, REMATCH8-AS-20261228-01-tuned-123, REMATCH8-AS-20261228-01-base-7, REMATCH8-AS-20261228-01-tuned-7, REMATCH8-AS-20261228-01-consensus

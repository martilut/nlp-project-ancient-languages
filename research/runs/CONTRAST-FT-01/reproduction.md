# Reproduction and evidence

This exploratory comparison uses the [phase-one data card](../../../data/phase1.md), [QDUEL-01 recipe](../QDUEL-01/configs.json), [schedule and prompt implementation](../QDUEL-01/replay/baseline.py) and [edit evaluator](../../colab28/score.py). The archived source revision is `2ac8a8666aac7adf50824b76ff7bd26bcc5ae76c`. Run from the repository root with Python and NumPy installed.

```bash
r=research/runs/CONTRAST-FT-01
(cd "$r" && sha256sum -c evidence.sha256)
python3 "$r/checks.py"
python3 "$r/verify.py"
python3 research/registry.py
python3 -m evaluation.leaderboard
```

The public tests reproduce the passage weighting, chapter interval, study gate and registry reconciliation from aggregate evidence. Full replay needs authorized access to the frozen inputs, development edit generator, token traces, adapters and private scorer held by the run owner. Predictions and individual passages stay private. The public checker has no model or network dependency.

## Replay the training edits

With PyTorch installed, run `python3 "$r/test_contrast.py"` for synthetic alignment and gradient tests. With the frozen train file, run `python3 "$r/contrast.py" /path/to/meyer-train.jsonl` and compare the ordered edit digest below. The private worker wrapper also checks the stock snapshot and assembles the generation inputs. In the linked baseline, the essential training change per unpadded example is

```python
import contrast
encode = lambda text: tokenizer.encode(text, add_special_tokens=False)
triples = contrast.positions(row, encode, encode(row["en"]))
out = model(input_ids=input_ids, labels=labels)
loss = out.loss + contrast.objective(out.logits, labels, triples, strength)
```

Include the final EOS in the labels and mask only the prompt with −100. Keep full logits. Use strength 0 for control and 2 for contrast.

## Reconstruct the frozen experiment in a private environment

Use the [original GPU requirements](../QDUEL-01/replay/requirements.txt) with the pinned stock snapshot `1cfa9a7208912126459214e8b04321603b3df60c`. The [data card](../../../data/phase1.md) credits the transcription and the modern translation. Preserve spelling and punctuation. Apply the following checks before allocation.

| Item | SHA256 |
|---|---|
| Train | `9dba1e0e085f51e9d2cd086a930dffa276508e58b11a7b27a1f7b6f2901d9d4d` |
| Development | `f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72` |
| Ordered IDs, before shuffle | `98bd83866514c57877fd937b4c9db629d20b83267181cae411c9df893b9b2706` |
| Original baseline script | `6f333cea61e971aaffc6f72d0fa7f35eedb5fca53eab484cb40026929bf9a915` |
| Frozen loss and edit implementation | `f64f7d3b7ddf23266301b759c26ee61a2210142dcd3669a5b5dacec207c2ad6c` |
| Ordered edit decisions | `30105ac45a8d04ce517f004d48d6e7294678127ae44bfb0c8df1aae5758e5962` |
| Aligned index in update order | `2386355743e1615ddc54f0b8368cb1b27ae37ed1fd68169416cc4087b6aec46e` |
| Development edit bank | `3e86094a65774a35869456f3d4c23e5b8c596c8f7d43750a6f23620c4e99eb15` |
| Shared fit and generation code | `6a45c57db9a0a79a94e0ec938ef2c70aa560c148337e1663fa01266c47297d39` |

1. Validate all 484 training pairs, 98 development IDs, 443 edited inputs and original offsets. Build only the raw German prompt from the baseline. Tokenize the training answer without added special tokens, append EOS and mask all prompt labels. Follow its seed-42 member order. Compute training foil positions on the answer alone before shuffling each entire tuple with Python Random(42). The posted ID digest precedes the permutation.
2. Select at most one permitted substitution per category and training passage by minimum SHA256 of the colon-delimited seed, ID, category and character offset. There are 441 affected passages. For each edit use the first token mismatch at the shared prefix, deduplicating by offset and true and alternative token IDs. Count unique triples by first class. At the causal logit immediately before the differing token, use FP32 softplus of one plus the alternative logit minus the gold logit. Sum over retained triples, multiply by strength, divide by the number of unmasked labels including EOS and add this term to the model's passage mean CE. No negative sequence forward pass. Omit training references at inference.
3. For each arm reload stock offline, use double-quantized NF4 with BF16 compute, prepare for k-bit training with non-reentrant checkpointing, LoRA rank 16, alpha 32, dropout .05 across q, k, v, o, gate, up and down projections. Both arms use seed 42, AdamW defaults except learning rate, gradient norm clip 1, one passage per update. Use the existing rate function for all 484 updates, 24 warmup steps to 5e-5 then cosine decay to 5e-6. Strengths in order are 0 and 2. Check stock and adapter initialization, RNG states, learning rates, gradients, steps and finite optimizer state. Save the final adapter once.
4. Greedy one beam, no sampling, eight per fixed left-padded batch, 896 generated tokens maximum. Decode the 98 unchanged inputs first then the 443 edits in their archived order. Exclude input and padding after the first EOS, include EOS in length, and flag every length 896. Retain all rows and failures. Seal both returns before opening for paired scoring.
5. Apply [paired direction counts](../../colab28/paired.py) with the original offset, assign each edit to its original source, average within each source then average source rates. Use [chapter resampling](../../../evaluation/statistical_tests.py) on seven paired chapters with multiplicity and recalculate passage denominators on each draw. Recompute translation scores with the [repository evaluator](../../../evaluation/translation_metrics.py) and its German train-overlap filter. Score unchanged sources against the single Garber reference. The synthetic rows have no translation reference.

The runs are independent stock starts. There is no initial decode before fitting. Generation uses the adapter in place, grouped batches and offline source projections. These choices match both arms. Earlier generation scores are contextual only. CUDA reductions and quantization may vary on other hardware. Development choices informed the study and the study tests a single seed. Private human adjudication remains pending.

## Execution details

GPU code used the worker lock in the original requirements and stock snapshot. CPU assessment ran Python 3.12.3, NumPy 2.3.5, SciPy 1.16.3 and SacreBLEU 2.5.1. Read the exact metric signatures and each leave-out in [aggregate.json](aggregate.json). Each chapter entry stores only the number of eligible sources and the sum of within-source rates for each model, in the evaluator's sorted chapter order. Public replay checks the resulting difference and interval. Independent recounting and reference scoring require permissioned source and return files.

Use the included [loss and lexical editor](contrast.py) byte-for-byte. The lexical editor validates the frozen training hash before creating any edits. Synthetic alternatives are training signals. They carry no human preference. A saved projection contains training pairs plus German-only generation data, including stable indices, with training triples aligned on the worker. The two manifests differ only in the arm selector. One separate encrypted receipt per arm includes optimizer traces, adapter checks and the ordered prediction rows. The fit and original-development return points were saved in the worker scratch area before edited generation. Transfer to private custody occurred after each operation.

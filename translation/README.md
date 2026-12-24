# Meyer adaptation trials · F1, F3 and S4

Claim the specific run on the [board](../docs/PROTOCOL.md). Coordinate model family, revision, seed, stopping rule, memory and time ceiling before starting. Use any framework or device. This optional reference implementation uses full AdamW, one passage per update and greedy generation. It needs enough memory for optimizer states. Prefer stable FP32 for this simple optimizer. A separate mixed-precision, sharded or adapter implementation is welcome. Identify changes explicitly.

## Protocol

1. Rebuild [Meyer](../data/phase1.md) privately. Verify both file hashes with the manifest command below. No other texts, examples or evaluation references in training. Each trial starts from the original base and tokenizer at an immutable revision. Check the model license. Use a fresh run name for every attempt.
2. F1 can use a causal LLM, F3 a bilingual German to English specialist. Coordinate multilingual MT with F2. Run the full 484 pairs first. Compare each tuned model with its **own** raw-source control on all 98 dev IDs. No test access. Use one fixed epoch budget across fractions per family. Log steps, tokens, precision and measured compute separately because these differ across architectures.
3. S4 reuses compatible full runs. At each seed train fresh on nested 10, 25, 50, 75 and 100 percent prefixes sorted by SHA256 of decimal seed, colon and decimal ID. Round counts to nearest, halves up. Hash the ordered ID list as Python json.dumps UTF-8. [Seed 42 manifest](../research/runs/DEV-02/subsets.json). Predeclare further seeds before results. Repeated seeds measure training and sampling variability. Do not select the best seed.
4. Primary response is paired corpus chrF gain over the matched untuned control. Compare absolute tuned scores too. Use trapezoidal area divided by 90 percentage points over the nominal 10–100 range. Compare only complete curves with common fractions and seeds. Report missing runs and failures. Analyze seed variation separately from paired chapter uncertainty. Keep Garber single-reference results separate from any later MR4 panel.

Keep both prediction CSVs in every run directory. The curve command recomputes
chrF on the frozen IDs and checks it against each logged score. It also checks
that every fraction has the same untuned predictions, including empty outputs.
The reported `base_sha256` hashes the ID and prediction pairs in numeric ID
order. File order does not matter. If controls differ, investigate the runs
separately before computing a matched curve. Incomplete series list missing
fractions and omit both areas.

## Reference runner

Tested with Python 3.12, Transformers 4.57.6, torch 2.16.0+cpu, SacreBLEU 2.5.1 and SciPy 1.18.1. Install the torch build suitable for your environment and model-specific tokenizer dependencies such as sentencepiece. Run from repository root. Set the shell variables below for your chosen model and approved budget. FAMILY is llm, bilingual or multilingual. REV is the full checkpoint commit SHA. Use an external job time limit.

```bash
python -m translation.fit --manifest --seed 42
python -m unittest translation.test_fit
python -m translation.fit --run "$RUN" --model "$MODEL" --revision "$REV" \
  --family "$FAMILY" --device "$DEVICE" --dtype "$DTYPE" --epochs "$EPOCHS" \
  --lr "$LR" --tokens "$MAX_NEW" --seed 42 --pct 100
dir=data/local/fits/$RUN
python -m evaluation.translation_metrics "$RUN" "$dir/tuned.csv" --baseline "$dir/base.csv"
# After independent fits, pass the run directories for one family and seed
python -m translation.curve data/local/fits/"$SERIES"-*
```

For NLLB append `--source deu_Latn --target eng_Latn`. For Marian, if a passage exceeds native context, explicitly register a larger sinusoidal table via `--marian-positions N` for **both** conditions. Extrapolation may degrade quality. The reference runner rejects detected context overflow without splitting or truncating. Choose a sufficient output budget and inspect hit_limit (conservative, includes EOS at the cap). For LLMs this is a fixed plain completion prompt with prompt labels masked. Chat templates require a separately registered control.

Keep the run folder private. It contains configuration, loss, predictions, fit checkpoint, metrics and hashes or a failure log. Timing covers device transfer through tuned generation and checkpoint writing, excluding model download and scoring. CUDA peak is allocator memory for the process. Record hardware, full job costs, non-CUDA peaks and scheduler failures separately in [RUN](../research/RUN.md). Verify hashes before reuse. No mid-run resume. Rerun interrupted trials under new IDs. Review the [diagnostic findings](../research/runs/DEV-02/report.md) and report all failures even for a winning model.

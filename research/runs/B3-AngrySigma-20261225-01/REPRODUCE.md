# Reproduce B3

Start at the repository root at this PR revision. Original base dd69727. Preparation and scoring used Python 3.12.13, NumPy 2.5.5 and SacreBLEU 2.5.1. The public report contains no prompt bodies from Meyer or translations. AngrySigma holds the private outputs. No model access is required for the consistency checks.

## Check the public files

```bash
d=research/runs/B3-AngrySigma-20261225-01
python3 research/registry.py
python3 "$d/check_public.py"
```

With the two scoring dependencies installed, run the synthetic tests below. They exercise example separation, prompt handling, missing outputs, tool rejection, contrast direction and phrase matching.

```bash
python3 "$d/test_b3.py"
```

## Verify the examples locally

Use the [Phase 1 data instructions and credits](../../../data/phase1.md). Supply only the two frozen files meyer-train.jsonl and meyer-dev.jsonl in data/local. The runner checks both file digests. No test file is needed. The selection step reads the training file and [A1 overlap table](../A1-yaiiov-20261223-01/results/overlap.csv). It uses the predefined strict eight-word screen and no development translations. Check the exact selected IDs, word totals, byte totals and demonstration hashes before inference.

```bash
umask 077
python3 "$d/experiment.py" plan > data/local/b3-plan.json
diff -u "$d/examples.json" data/local/b3-plan.json
```

## Optional fresh generation

Only run with permission to send German development passages and bilingual training examples to the configured ChatGPT service and consume the account quota. Confirm access to the requested alias and inspect the CLI options before starting. Use Codex CLI 0.179.0 with a fresh process for every request. See [client.py](client.py) for the developer instruction and exact switches. [experiment.py](experiment.py) builds the user message, renders demonstrations and alternates A/B submission order. A shared pair of workers can run concurrently. No cross-request history is passed. The CLI's own context, service-side cache and backend can vary.

Use a fresh checkout for a new attempt. The pilot creates a private outputs directory and refuses to replace an old one.

```bash
python3 "$d/experiment.py" pilot
```

Inspect the four private JSON records in the run's private/outputs directory. Require nonempty translation-only responses, the expected high-reasoning command, correctly matched inputs and no tools. The complete run includes those four pilot attempts.

```bash
python3 "$d/experiment.py" finish
```

The two-hour deadline includes pilot review. Each call has a 180-second ceiling. Empty output and timeouts count as blank predictions. An unexpected event, infrastructure error or partially written record stops the run. Preserve failures and diagnose them before any separately authorized retry. Finish validates existing records before skipping them. The serving alias, tokenizer, hardware, precision, seed, decoding details and backend reasoning implementation cannot be pinned. New outputs may differ.

## Offline scoring

Set ZERO to the private astra.csv from [the zero-shot comparison](https://github.com/martilut/nlp-project-ancient-languages/pull/25). The scorer verifies its checksum and all 98 IDs. Use the same frozen inputs and a scoring environment with the pinned packages. Score the two complete arms together.

```bash
out="$d/private/outputs"
python3 "$d/score.py" "$out" "$ZERO" > "$d/private/replayed.json"
```

For the original archive only, set QWEN to the private QDUEL-01 tuned.csv and add the digest and aggregate checks. The optional Qwen comparison verifies the checksum against the [original manifest](../QDUEL-01/artifacts.sha256).

```bash
python3 "$d/score.py" "$out" "$ZERO" --qwen "$QWEN" --published > "$d/private/verified.json"
diff -u "$d/results.json" "$d/private/verified.json"
```

The scorer takes the arithmetic mean of two **corpus** chrF scores inside each bootstrap draw. It never concatenates the two translations or selects a stronger example set. The paired statistic uses the same resampled chapters for A, B and zero-shot. The diagnostic pronoun mapping matches [S2](https://github.com/martilut/nlp-project-ancient-languages/pull/26). A supplementary screen records IDs where the English output shares a contiguous sequence of eight case-folded words with any single English demonstration in that arm. Its baseline uses the same three demonstrations for comparison. Shared stock phrases alone cannot establish copying.

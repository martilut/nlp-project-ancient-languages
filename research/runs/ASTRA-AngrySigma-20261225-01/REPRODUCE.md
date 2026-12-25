# Reproduce the Astra development comparison

Use the repository root at this PR revision. Original project base `dd69727`, local scoring with Python 3.12.13, NumPy 2.5.5 and SacreBLEU 2.5.1. Use [the data card](../../../data/phase1.md) for attribution and split preparation. Only `data/local/meyer-dev.jsonl` is needed. The runner checks its SHA-256 before building any request.

## Offline checks

```bash
d=research/runs/ASTRA-AngrySigma-20261225-01
python3 research/registry.py
python3 "$d/check_public.py"
```

These standard-library checks need no account or private corpus. They check the registered numbers, arithmetic and runner behavior using synthetic responses. Full rescoring needs private predictions. The original CLI launcher and scorer used machine-specific paths. The included versions replace these paths, strengthen validation and omit the scheduler. No new generations were made to test this packaging.

## Fresh run with authorized account access

Only proceed with permission to send German development text to the configured ChatGPT service and consume the account quota. Use Codex CLI 0.179.0 with access to `gpt-6.3-astra`. Verify the login, available model and CLI options first. Use an isolated environment without additional instructions, hooks or connected tools. Do not supply private references or test inputs. A serving alias may change and identical outputs are not guaranteed.

```bash
umask 077
python3 -m venv data/local/astra-env
source data/local/astra-env/bin/activate
python -m pip install numpy==2.5.5 sacrebleu==2.5.1
work=data/local/astra-high
python "$d/translate.py" pilot "$work" --authorized
```

Inspect the three private JSON records in `$work/outputs`. Check the prompt settings, event sequence and translation-only format. With an intact pilot, continue in the same folder.

```bash
python "$d/translate.py" finish "$work" --authorized
python "$d/score.py" "$work/outputs" > "$work/astra-only.json"
```

The runner passes the German field through stdin and uses the CLI's JSON events. The pilot counts toward the 98. A second finish invocation validates and skips saved attempts. Empty or timed-out translations count as blanks. Unexpected events, invalid records or service errors stop execution. Preserve partial records and diagnose them before any separately authorized retry. Keep all private files outside Git. The auxiliary 48 calls are excluded from this benchmark recipe. Their original edit key and responses remain private pending blind review.

## Replay archived results

For exact comparison use the private Astra outputs, QDUEL results archive containing `QDUEL-results/fits/QDUEL-01/{base,tuned}.csv` and B2 first-pass `predictions-glm.csv`. Set OUTPUTS, QDUEL and GLM to their paths. The scorer reads only the two required tar members and verifies all three comparator digests. Omit `--published` for newly generated Astra records. Omit either comparator flag if its archive is unavailable.

```bash
python "$d/score.py" "$OUTPUTS" --qduel "$QDUEL" --glm "$GLM" --published > data/local/replayed.json
diff -u "$d/scores.json" data/local/replayed.json
```

Published mode checks all 98 original record digests and compares the complete aggregate result. The public scores file adds the post hoc paired subset to the original private scores file, so those two files have different hashes. The CLI event inventory can screen for recorded tools. It cannot verify server internals or prove an absence of pretraining overlap.

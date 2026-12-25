# Reproduce S2

Run at the repository root. This is a secondary analysis of existing conditions. Original base dd69727. No new leaderboard rows.

## Public checks

```bash
d=research/runs/S2-AngrySigma-20261225-01
python3 research/registry.py
python3 "$d/check_public.py"
```

Check counts, arithmetic, direction of differences, subset coverage, B2 agreement, private digest inventory and chart against public aggregates. To regenerate the SVG, run `python3 "$d/chart.py"`.

## Authorized private replay

Use Python 3.12.13 with NumPy 2.5.5 and SacreBLEU 2.5.1. AngrySigma holds the private evidence. Replaying requires the files in [the manifest](artifacts.sha256) in a private folder. The script checks each digest first. It writes aggregate JSON to stdout and makes no service calls.

```bash
python3 "$d/replay.py" "$d/private" > "$d/private/replayed.json"
diff -u "$d/results.json" "$d/private/replayed.json"
```

- dev.jsonl is the frozen Meyer development file. base.csv and tuned.csv are [QDUEL-01](../QDUEL-01/report.md). q10, q25, q50 and q75 are the four S4 tuned CSVs. glm.csv is the archived B2 first attempt with seven empty outputs. astra.csv holds all 98 original Astra translations.
- requests.zip and key.json are the original B2 synthetic diagnostic inputs and assignment key. responses contains only the 48 diagnostic records needed from the Astra archive. The script checks the prompt, original source, one-token changes, IDs, event sequence and matching observations. blind.jsonl is the shuffled worksheet using Python Random(127023) on the request order. astra.tsv records item, job and reading with no header.
- To reconstruct the second worksheet, iterate the original entries in key.json in file order. For each, append Qwen, Astra and GLM in that order. Shuffle the resulting 72 entries with Python Random(729038). mapping.jsonl records item, model and ID. panel.jsonl contains only item, slot and translation. Both use one-based numbering. panel.tsv records item and reading without a header. Accept listed synonyms and number-word equivalents. Missing, ambiguous or omitted concepts fail. The checksum record documents the readings used for this analysis. Independent readers should record their own judgments before seeing these results.
- In results.json, original and edit are correctness indicators for the two fresh Astra outputs. paired requires both. identical compares the fresh original with the archived one. glm_paired comes from B2. Capitalized model keys in cases refer to the unedited development outputs. All indicators are binary. The chart and intervals use corpus chrF. Per-case chrF uses SacreBLEU sentence scoring.

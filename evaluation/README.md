# Comparable outputs across workers

**Primary objective · [Multi-reference evaluation](multi-reference.md).** Test whether model rankings and adaptation gains hold across independent modern English translations of the same ENHG fencing passages. Preserve Garber-only scores as a separate baseline. A second independent reference is still needed.

Choose any training or inference stack. Run the evaluator separately wherever the private development data is authorized. The reference implementation uses SacreBLEU 2.5.1, NumPy and SciPy. Install these in an environment of your choice. Use the root directory for the commands below.

The [MR3 evaluator](multi-reference.md#run-the-evaluator) compares a pair of systems against one or two translations. Run `python -m evaluation.multi_reference demo --demo` for an invented example and an offline HTML report. Keep these results separate from the single-reference registry. The original C4 interface below remains available.

## Translation

Provide a UTF-8 CSV with a header and exactly one row for each of the 98 Meyer development IDs. Required columns are `id,prediction`. Retain an empty prediction when a generation fails. Optional fields are `chapter,hit_limit,empty_part,split_pct`. Use true/false booleans. Compute split_pct for every row or omit it throughout. Use fragmentation.measure with a callable returning token IDs without special tokens. The earlier Colab CSV already satisfies this contract.

```bash
python -m evaluation.translation_metrics MY-RUN path/to/candidate.csv --baseline path/to/control.csv --blind
python -m unittest evaluation.test_metrics evaluation.test_paired
python -m evaluation.leaderboard
```

Use unique column names, decimal IDs and one cell per header. Quote predictions containing commas, line breaks or double quotes with a CSV writer. The reader accepts extra named columns. An empty prediction cell counts as a failed generation. A missing cell, duplicate header or invalid boolean raises an error. For hit_limit and empty_part, use true or false (case insensitive). Legacy 1 and 0 also work.

The [C4 validation report](../research/runs/C4-AngrySigma-20261223-01/report.md) explains how to check the metrics and chapter resampling offline with synthetic examples.

The evaluator validates the development digest, ID uniqueness and coverage. Results go to data/local/evaluation/MY-RUN. Reuse a run ID only for reading. The report includes chrF, chrF++, SacreBLEU, optional fragmentation correlation and two A1 sensitivity subsets. With a control, the primary paired delta is candidate minus control. Resample seven whole chapters 10,000 times at seed 42. The small number of chapters limits interpretation. Check leave-one-out estimates. A direct model comparison does not isolate a training effect unless its comparator is matched.

The private flags file lists possible copying, language mismatches, odd lengths and repeated four-grams. Inspect before calling these errors. The optional blind file omits model names. Keep the mapping with the coordinator. Review actor, action, direction, timing, technical sense, evidence and editorial corrections before adjudication. Treat all CSV text as untrusted plain text. Disable spreadsheet formula evaluation on import.

## Normalization

Use the unchanged local training and development pairs described in the data cards. Calculate case-sensitive exact word accuracy and the mean of edit distance divided by gold word length, both in percent. Compare against `python3 data/ridges_dev.py ridges anselm`. For an example trainable baseline run `python normalization/train.py --corpus ridges --run MY-ID` with PyTorch. Choose your own device or implementation. To test transfer, use `python normalization/transfer.py data/local/MY-ID/model.pt --target anselm`. Load only trusted checkpoints. Use target-language references only for scoring.

## Registration

Use research/RUN.md and one new entry in docs/experiments.json per condition. Include the run ID, model and revision in the report, training data, configuration, hardware actually used, resource use when known, sample count, split, aggregate metrics and repo-relative evidence path. Include failure or partial status when appropriate. The leaderboard ranks only full, comparable development runs within one corpus. A reported score is provisional. Independent reviewers verify metrics and update status. Published results on a different protocol require a separate table. Use docs/findings.json for reviewed conclusions, decisions and open questions.

No external service, particular GPU, cloud environment or notebook is required. Never publish per-example outputs, raw data or checkpoint files. The held-out test is reserved for C5.

## Primary rankings

Use `"analysis": "secondary"` in the registry for sensitivity analyses such as selective retries. Omitted values default to primary. The CLI and Pages rankings exclude secondary runs. The full registry retains them and their evidence links. Run `python -m unittest evaluation.test_rankings` with Playwright and Chromium available for the browser check.

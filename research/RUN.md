# Run ID and short title

Task ID · owner · UTC dates · exploratory, confirmatory or replication · complete, partial, failed or blocked

## Before running

- What claim is at stake? What result would change our view?
- Translation runs record reference panel, translator lineage, eligible ID digest and coverage. Keep single-reference results separate.
- Comparator, primary metric, eligible sample, stopping rule and approved compute limit
- Source commit, data versions, split and manifest hashes, exclusions, rights and leakage checks
- Model and tokenizer revisions, prompt version, training mixture, decoding, precision, seeds, environment and hardware

## Reproduction

Provide exact commands, configuration, restart policy and expected files. Identify the private artifact custodian and checksums without disclosing private paths or access tokens.

## Results

| Condition | Eligible / scored | Primary metric | Paired difference and uncertainty | Failures | Measured resources and cost |
|---|---|---|---|---|---|

Report secondary metrics, deviations, subgroup sensitivity and specific row IDs for manual review. Include failed trials. Explain what remains unresolved and which experiment should follow.

## Review

Reviewer, date, independently checked evidence, limitations, decision and integrated commit.

## Board publication

Board conditions: replace-with-all-comma-separated-registry-IDs

For diagnostics, pilots or other studies without rankable model runs, replace the value with `study`. Register all attempted benchmark conditions in docs/experiments.json, including baselines, secondary analyses, partial runs and failures. Run `python3 research/registry.py --write` and commit the updated index with the evidence. Submit the public aggregate result to the task board immediately when the PR opens.

# B2 · Local reproduction notes

Run from the repository root with Python 3.12. Inputs and outputs contain restricted text. Use a fresh checkout, keep all private files ignored, and leave the frozen run intact. Supply three locations in the environment. A1 contains the authorized development export, PILOT points to the earlier full-translation pilot root with its verified 12 rows and manifests, and MT contains the two pinned checkpoints. The operator needs only the new source archive.

## Prepare and extend

The measured environment used the pilot virtual environment with its 4.40.2 compatibility directory first on PYTHONPATH. The effective packages are in requirements-mt.txt. This setup uses neither the broken WMT19 4.57.6 run nor its translations. Check the original SHA256SUMS and full.sha256 in the original pilot checkout. Confirm the model versions and file hashes before loading. For a fresh model cache, fetch_models.py defaults to data/local/mt in the checkout.

```sh
umask 077
export RUN=B2-AngrySigma-20261223-01
export WORK="research/runs/$RUN"
mkdir -p data/local "$WORK/private"
(
  cd "$WORK"
  python setup_data.py "$A1/meyer-dev.jsonl" "$PILOT/private"
  shasum -a 256 -c frozen.sha256
  python handoff.py "$PILOT/private/Meyer-GLM-full-translation-12.zip"
  export PYTHONPATH="$PWD/../../..:$PYTHONPATH"
  for model in opus-mt-de-en wmt19-de-en; do
    python local_mt.py "$MT" "$model"
    python assemble.py "$model" "$PILOT" "$MT"
  done
  python -m unittest -v test_extension
)
```

For the archived GLM analysis use the verified operator ZIP and its two files, translations.jsonl and run-note.txt, in private/glm86. From the work directory run `python verify_return.py "$PILOT"`. This checks the archived return digest, deployment equality and exact pilot complement. It produces separate private CSVs for the reconstructed first attempts and the delivered retries. Only the original seven empty texts are reconstructed. The evidence inventory lists hashes for authorized reviewers. No network request is needed for scoring.

## Official scoring

Use a separate evaluation environment with SacreBLEU 2.5.1, SciPy 1.18.1 and NumPy 2.5.5. Use unique evaluation directories. The two local evaluations below precede the GLM import.

```sh
python -m unittest -v evaluation.test_metrics
python -m evaluation.translation_metrics "$RUN-opus" "$WORK/private/predictions-opus-mt-de-en.csv"
python -m evaluation.translation_metrics "$RUN-wmt" "$WORK/private/predictions-wmt19-de-en.csv" --baseline "$WORK/private/predictions-opus-mt-de-en.csv" --blind
(
  cd "$WORK"
  export PYTHONPATH="$PWD/../../..:$PYTHONPATH"
  python breakdown.py "$RUN-wmt"
  python reader.py "$RUN-wmt"
)
```

Evaluate GLM against WMT19 under both policies. Render the combined reader after producing both summaries.

```sh
for condition in glm glm-retry; do
  python -m evaluation.translation_metrics "$RUN-$condition" "$WORK/private/predictions-$condition.csv" --baseline "$WORK/private/predictions-wmt19-de-en.csv" --blind
  (cd "$WORK" && PYTHONPATH="$PWD/../../.." python breakdown.py "$RUN-$condition")
done
(cd "$WORK" && python reader.py "$RUN-glm")
```

The HTML reader contains model names and the reference. Only send the blinded worksheet to authorized independent reviewers. Keep the mapping with the coordinator. Public aggregate checks run independently of the private cache with `python -m unittest -v test_public` in the work directory.

## Overlap and source sensitivity

From this run directory, the public checks need only Python 3.12 and the repository. The checksums cover public files in this directory. The earlier frozen.sha256 also needs the private development export and sources.

```sh
shasum -a 256 -c SHA256SUMS
python -m unittest -v test_public
python diagnostics.py
```

[Source plan](source-plan.md) records the follow-up design. In [source-checks.csv](source-checks.csv), original and edited mark correct readings at the selected location. Paired requires both. Reverted means the control was correct and the edit kept the original reading. Stable_detail compares that location in the fresh control with the archived B2 answer. Unchanged_text compares those same two complete translations for exact equality. All flags use 1 for yes. The public file permits recounting and checking the sample against the split manifest. Semantic reassessment requires the protected text.

Authorized reviewers can verify the [digests](artifacts.md) and run `python diagnostics.py --private` with SacreBLEU 2.5.1. Use the dev export, the three first-pass prediction CSVs in private/ and both 48-request ZIPs, key.json, blind.jsonl, observations.tsv and prior.tsv in private/source-check/. This reads existing results offline, recomputes English overlap and filtered chrF, checks request order, single-token edits, answers and supporting spans, then compares the recorded readings with the key. It checks consistency of the judgments. Independent linguistic review is still needed.

To replicate the sampling procedure with authorized material, apply the substitutions in private/source-check/edits.csv at their unique anchors in file order. Use handoff.request on each full passage. The original Python generator used random.Random(23122026) to choose 4 side, 5 target and 3 detail pairs for edit-first presentation with sample in that category order. Shuffle the 24 indices, copy and reshuffle the copy until every second position is at least nine places after its mate in the combined list. Assign 48 IDs with sample(range(10000000, 100000000), 48). Shuffle the resulting order with a new random.Random(127023) for scoring. Keep the condition key hidden from the scorer until readings are fixed. Any new generation is a separate run.

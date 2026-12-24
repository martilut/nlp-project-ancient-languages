# Reproduce QDUEL-01 through QDUEL-04

Start at the repository root on this revision. The [comparison](comparison.md) describes the design, failures and limitations. All four models start independently from the same public checkpoint. No original adapter or private run bundle is needed to train them.

## 1. Check public evidence

These commands need Python only. They check the eight registry entries, training file digests, aggregate metrics and paired intervals against the published score table. They cannot establish prediction quality or training provenance.

```bash
d=research/runs/QDUEL-01
python3 "$d/check_public.py"
python3 -m evaluation.leaderboard
```

The [four recipe configurations](configs.json) record the fixed arguments and settings. Each aggregate file has the measured token counts, runtime, memory and scores for its control and tuned model.

## 2. Rebuild inputs

Use Linux with Bash, GNU coreutils, Python 3.12 and an isolated environment. The original jobs used Python 3.12.11 and PyTorch 2.14.0+cu130 on H100. Install the appropriate CUDA build of PyTorch first. Record any version changes. The requirements file pins the other principal GPU job dependencies. For CPU-only input generation and rescoring, NumPy, SciPy and SacreBLEU from that file suffice.

```bash
umask 077
python -m pip install -r "$d/replay/requirements.txt"
# Skip the next command if the frozen train and dev files are already available.
bash data/fetch.sh
python "$d/stage.py" qduel-replay
work="$PWD/data/local/qduel-replay"
```

The [data card](../../../data/phase1.md) gives source credits, rights and extraction details. The project fetcher prepares all phase 1 splits. Only meyer-train.jsonl and meyer-dev.jsonl enter the workspace. Leave test inputs and references sealed. Use a fresh name after an interrupted attempt. Keep the entire workspace private.

[stage.py](stage.py) copies the scorer, extracts F1 settings and comparison scores from [Meyer-01](../Meyer-01/results.json), checks the 484/98 file hashes and limits the overlap table to train/dev. It builds the views in seed-42 manifest order, checks all seven [input hashes](replay/views.sha256) and writes a local integrity manifest. Keep the two original training scripts byte-identical to their reported digests. The common launcher and staging layout are new, so the workspace manifest differs from the original bundles.

## 3. Optional CPU checks before allocating a GPU

Download only the pinned tokenizer files or point validate.py at a local copy. The validator rebuilds all views with dev English removed and checks equality, retrieval exclusions, prompt masking, context lengths and weighted spans. The smoke tests use a tiny random Qwen model and synthetic text. Run with assertions enabled.

```bash
python -c 'from huggingface_hub import snapshot_download; import sys; snapshot_download("Qwen/Qwen3-4B", revision="1cfa9a7208912126459214e8b04321603b3df60c", allow_patterns=["tokenizer.json","tokenizer_config.json"], local_dir=sys.argv[1])' "$work/tokenizer"
python "$work/validate.py" "$work/tokenizer"
for id in QDUEL-01 QDUEL-02 QDUEL-03 QDUEL-04; do
  python "$work/smoke.py" "$id" || exit 1
done
```

Expected totals are 228,000, 319,238 and 210,441 training input tokens for 02, 03 and 04. There are 8,063 upweighted tokens in 04. No model selection or gradient update uses dev English.

## 4. Train on authorized hardware

Set one visible CUDA device per run. Each command consumes one GPU for up to four hours. Use a scheduler limit covering setup too. Execute only approved runs. No scheduler or payment is configured here. Training on the H100s used BF16 computation. A GPU without native BF16 support uses FP16. Numerical variation, including greedy token choices, can alter the final scores.

```bash
bash "$work/launch.sh" QDUEL-01
bash "$work/launch.sh" QDUEL-02
bash "$work/launch.sh" QDUEL-03
bash "$work/launch.sh" QDUEL-04
```

The launcher checks the staged files, refuses reused run names and saves each log under `$work/data/local/fits`. Each run writes base.csv, tuned.csv, fit/, config.json, loss.csv, tokens.json, metrics.json and SHA256SUMS. Retain all failures and capped outputs. No training resumes automatically.

| ID | Code and intervention |
|---|---|
| 01 | [baseline.py](replay/baseline.py) uses the raw-source non-thinking prompt and 484 updates. |
| 02 | [fit.py](replay/fit.py) adds weapon and up to eight optional hints from a hand-selected term list. Require at least four eligible training passages and 90% English co-occurrence after exclusions. |
| 03 | Same as 02 plus up to two same-weapon examples within 160 whitespace words combined across both languages. |
| 04 | Original 01 prompt. Weight selected target tokens by 1.5, sum losses over four passages and divide by their total token weight. This gives 121 updates and six warmup steps. |

[prepare.py](replay/prepare.py) fits IDF on German train only and ranks by cosine with binary word 1–3 grams and character four-grams weighted by 0.45. Require cosine at least 0.035 plus a shared trigram, two bigrams or a qualifying hint. Reject self, a shared eight-word sequence, four-gram containment of at least 55% or cosine of at least 0.8. The same exclusions apply to glossary counts. Co-occurrence can still give a misleading translation. The length ordering file is unused. All trials shuffle with seed 42, train once and decode greedily with a cap of 896 new tokens.

## 5. Recompute the table

After all four runs, keep the same frozen dev file at the repository root under data/local. This step requires no GPU. The audit reports the 03 versus 02 contrast and the 01 versus 04 control check on stderr. It writes the score table to stdout.

```bash
python "$d/audit.py" "$work/data/local/fits" > "$work/recomputed.csv"
diff -u "$d/scores.csv" "$work/recomputed.csv"
```

Fresh runs can differ from [scores.csv](scores.csv). Compare coverage, deltas and uncertainty. For authorized reviewers with the original private exports, set RESULTS and ADAPTERS to the respective extracted roots containing fits/. The first command checks original non-weight file digests and the 24 published rows. The second additionally checks all archived fit files. These checks are optional for a new training run.

```bash
python "$d/audit.py" "$RESULTS/fits" --published
python "$d/audit.py" "$RESULTS/fits" --published --adapters "$ADAPTERS/fits"
```

Do not commit the generated workspace, predictions, logs or weights. The unblinded technical observations in the report require a separate expert review.

# C4 · Can we trust the paired evaluator?

C4-AngrySigma-20261223-01 · AngrySigma · 23 December 2026 UTC · Local validation complete · Independent review pending

**The scoring and chapter calculations passed.** The input reader could silently shorten or replace predictions. We tightened validation and replayed all four B2 development runs. All 14 saved files matched byte for byte.

[Plan](protocol.md) · [Controlled tests](../../../evaluation/test_paired.py) · [Input format](../../../evaluation/README.md) · [Checksums](SHA256SUMS)

## What changed

An unquoted comma in a two-column CSV could turn a prediction such as “Move, then stop.” into “Move”. A second prediction column silently replaced the first. Both cases could pass an ID coverage check. The new reader rejects duplicate headers, inconsistent field counts and malformed quoting. It still accepts quoted commas, embedded newlines, escaped quotes, a UTF-8 byte order mark and additional columns.

On the base revision, six malformed CSV fixtures passed unexpectedly. Alongside the two examples above, the reader accepted an unterminated quoted field, an ID containing an underscore, an invalid limit flag and a missing trailing field. A missing ID header raised a KeyError. All 14 negative CSV cases now raise ValueError. An explicitly empty prediction remains a scored failure. Bootstrap draws must be a positive integer. The old code accepted True as one draw and failed inside NumPy for zero or fractional draws.

## Controlled comparison

The fixture uses seven invented rows in four interleaved chapters of sizes 1, 2, 3 and 1. Baseline and candidate files have different row orders. The CLI test uses a temporary fixture and digest, runs both inputs through the evaluator and matches all 14 blinded entries to their original ID, system and prediction. It includes a missing translation represented by an empty cell. The production digest check is unchanged.

| Invented condition | Rows | chrF | chrF++ | BLEU |
|---|---:|---:|---:|---:|
| Baseline | 7 | 69.533027 | 69.444445 | 58.864042 |
| Candidate | 7 | 79.388798 | 79.935830 | 73.895647 |

The six scores match the standalone SacreBLEU 2.5.1 CLI within 1e-9 points. Sentence chrF gives five wins, one tie and one loss. The candidate gains **9.855770** corpus chrF. Reversing the comparison negates the gain and reverses the interval endpoints.

The optimized routine sums chapter statistics. The test replays the seeded multinomial counts, repeats the underlying rows for each chapter copy and calls the public corpus scorer on both expanded systems. It caches identical chapter multisets. It sorts scores and linearly interpolates percentiles independently. The 10,000 draws at seed 42 visited all 35 possible chapter count vectors. A second check uses 43 draws at seed 17. Both intervals, the full gain and every omitted-chapter estimate matched within 1e-9 points.

| Check | Candidate minus baseline chrF |
|---|---:|
| 95% chapter bootstrap, 10,000 draws | −38.736457 to +39.529714 |
| Omit A | +6.830514 |
| Omit B | +34.301846 |
| Omit C | −16.803515 |
| Omit D | +8.401273 |

Omitting C reverses the sign. This is a useful check on chapter weighting. These synthetic scores have no bearing on model rankings. Both paths use the same SacreBLEU library and random count generator. The check validates the integration and resampling calculation. It cannot establish statistical coverage with few chapters or verify historical meaning.

## Reproduce without private data

Use Python 3.12.13, SacreBLEU 2.5.1, NumPy 2.5.5 and SciPy 1.18.1. From the repository root in an isolated environment, run

```sh
python -m pip install sacrebleu==2.5.1 numpy==2.5.5 scipy==1.18.1
shasum -a 256 -c research/runs/C4-AngrySigma-20261223-01/SHA256SUMS
python -m unittest -v evaluation.test_metrics evaluation.test_paired
python -m unittest discover -s research
```

All ten evaluator tests and three board tests passed. The evaluator suite took about 0.12 seconds on an Apple M4 Pro CPU. To regenerate the independent CLI values from the fixture, run

```sh
python - <<'PY'
from evaluation.test_paired import REFS, BASE, CAND
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
with TemporaryDirectory() as d:
    ref, hyp = Path(d)/"ref", Path(d)/"hyp"
    ref.write_text("\n".join(REFS)+"\n", encoding="utf-8")
    for rows in (BASE, CAND):
        hyp.write_text("\n".join(rows)+"\n", encoding="utf-8")
        for order in ("0", "2"):
            run(["sacrebleu", ref, "-i", hyp, "-m", "chrf", "bleu",
                 "--chrf-word-order", order, "--tokenize", "13a", "-w", "12"], check=True)
PY
```

## Optional private compatibility check

AngrySigma retains the archived [B2 inputs and prediction digests](https://github.com/martilut/nlp-project-ancient-languages/blob/ada3250a47acaeebd80370c363e202f7c26e6748/research/runs/B2-AngrySigma-20261223-01/artifacts.md). The frozen Meyer dev SHA-256 is `f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72`. No test passages were read. No new generation, GPU allocation or external service was needed.

Authorized reviewers can verify the B2 hashes, set B2_ROOT to the original B2 checkout and run `bash research/runs/C4-AngrySigma-20261223-01/replay.sh` from a fresh C4 checkout in the same environment. The [script](replay.sh) keeps the dev copy and outputs in ignored data/local. Use a new checkout for a rerun. It compares all four 98-row summaries and flag files plus the three paired worksheets and their keys against the originals. All matched in about six seconds. This is a replay of saved predictions, with no new leaderboard entry.

Reviewers should check the CSV compatibility boundary and the independent chapter calculation. Task acceptance remains with a separate reviewer.

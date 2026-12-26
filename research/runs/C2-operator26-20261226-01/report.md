# C2-operator26-20261226-01 · What can the published counts establish?

26 December 2026 UTC · independent review of [CPU-01](../CPU-01/sources.md) · base 3b654b20ec321212f77495286b72706e420e2a26 · train and development only

## Decision

**The CPU-01 RIDGES figures reproduce. Direct comparison with the published benchmark still fails.** This meets the [C2](../../../docs/tasks.json) fallback of documenting why. During this check I found two extra constraints. Removing 11 arbitrary training rows cannot recover the earlier published statistics. Matching the development set size also fails to establish that the pairs are equivalent.

## Trace and conventions

I verified the four train/dev hashes against HistNorm [0eac179](https://github.com/coastalcph/histnorm/tree/0eac17927d3a3fa5cc4e2472d57f3acca41c6655), the earlier RIDGES files at [d20398e](https://github.com/coastalcph/histnorm/tree/d20398eb726f1cfcd9c5c48d37ab70de5ad4c400/datasets/german) and Anselm at [f6e183d](https://github.com/coastalcph/histnorm/tree/f6e183d7c842fae1c95cf47f32e6dd2c075f55cb/datasets/historical/german). Each historical copy matches its current counterpart byte for byte. The [NAACL 2019 software supplement](https://aclanthology.org/attachments/N19-1389.Software.zip) also contains the same preprocessing script as the pin. This establishes continuity across the inspected releases. The original experimental input hashes are still unknown.

[HistNorm](https://github.com/coastalcph/histnorm/tree/0eac17927d3a3fa5cc4e2472d57f3acca41c6655/scripts) recommends `preprocess.py --all`. In execution order the script strips trailing whitespace, drops empty lines and rows with fewer than two fields, then drops a row if any nonempty field is entirely Unicode punctuation. It applies NFC, lowercase, conditional digit replacement and substitutes ÷ for internal ASCII spaces. Digit replacement requires an ASCII digit in the first field and equality of the complete fields at that stage. [Bollmann 2019, Appendix A.1](https://aclanthology.org/N19-1389.pdf) describes the sequence more loosely. The implementation determines this replay.

| RIDGES | Physical | Blank | Short | Punctuation both | Source only | Target only | Retained | Published |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Train | 51,908 | 2,920 | 1 | 6,964 | 10 | 145 | 41,868 | 41,857 |
| Dev | 11,999 | 670 | 0 | 1,596 | 1 | 20 | 9,712 | 9,712 |

The sole short train record is physical line 16413. Another 22 train and 2 dev pairs have right whitespace trimmed. The [project card](../../../data/phase1.md) and [preparation code](../../../data/prepare.py) record three fields on held-out lines 8257 and 10671. These two observations are secondhand. I did not open either record or evaluate any held-out data. A synthetic upstream fixture showed that a plain three-field row survives, a three-field row with a punctuation-only field drops, and an empty first column can survive. No prediction about the two real lines follows. If a surviving row still has three fields after stripping, evaluator unpacking fails. A short prediction file can silently truncate paired scoring through zip. Reject bad shapes and unequal lengths before evaluation.

## Baselines

Exact word accuracy and mean word CER in percent on dev. CER averages Levenshtein distance divided by the gold token's length, including correct words as zero. A majority dictionary selects the first observed training target among tied maxima per historical form and copies unseen forms. The upstream memorizer matched each prediction of an independent implementation after full preprocessing. An independent Python scorer checks lengths and implements [the upstream metric](https://github.com/coastalcph/histnorm/blob/0eac17927d3a3fa5cc4e2472d57f3acca41c6655/scripts/evaluate.py) without StringDist. The middle row isolates filtering and whitespace trimming before conversion.

| Protocol | Train | Dev | Identity correct | Accuracy / CER | Dictionary correct | Accuracy / CER |
|---|---:|---:|---:|---:|---:|---:|
| RIDGES project raw | 48,987 | 11,329 | 5,279 | 46.597 / 19.107 | 9,336 | 82.408 / 5.620 |
| RIDGES filtered only | 41,868 | 9,712 | 3,703 | 38.128 / 21.875 | 7,725 | 79.541 / 6.520 |
| RIDGES full | 41,868 | 9,712 | 4,233 | 43.585 / 19.106 | 8,001 | 82.383 / 5.393 |
| Anselm all three | 233,937 | 45,996 | 13,874 | 30.163 / 28.554 | 38,365 | 83.409 / 6.546 |

The raw and full RIDGES majority rates are within 0.03 points by coincidence. Filtering changes the denominator and lowers this accuracy by 2.87 points. Conversion adds 276 correct outputs on the newly fixed denominator. Keep raw N3 and any official-style retraining in separate tables.

## What the discrepancies rule out

[Bollmann et al. 2018, Table 1](https://aclanthology.org/W18-3403.pdf), [Bollmann 2019, Table 1](https://aclanthology.org/N19-1389.pdf) and [Sukhareva 2020, Table 1](https://aclanthology.org/2020.coling-main.89.pdf) report the same split sizes. [Bollmann's 2018 dissertation](https://www.linguistics.rub.de/forschung/arbeitsberichte/22.pdf) supplies additional constraints on that earlier version. Its tables do **not** establish the exact inputs used in the later papers.

1. Switching from Python's current Unicode punctuation categories to the [Unicode 10](https://www.unicode.org/Public/10.0.0/ucd/UnicodeData.txt) or [11](https://www.unicode.org/Public/11.0.0/ucd/UnicodeData.txt) tables changes zero keep/drop decisions. Substituting ASCII `string.punctuation` as described in dissertation §3.2 note 17 yields 42,068 train and 9,762 dev. All other parsing is held fixed in this sensitivity check.
2. The current RIDGES training vocabulary contains 9,700 historical and 7,204 normalized types. Dissertation Table 3.2 lists 9,698 and 7,210. Deleting any rows can only preserve or shrink a vocabulary. On Anselm, even the raw input has 233,937 rows vs 233,947 published. Adding ten rows could add at most ten historical types, yet the difference is 23 (24,892 vs 24,915).
3. Sum the largest pair count for each training source. On RIDGES this gives 40,011. Removing eleven rows can reduce that sum by at most eleven, leaving at least 40,000. Table 3.3 reports 95.55%, at most 39,996 matches if rounded to two decimals on 41,857 rows.
4. The same calculation **on dev gold alone** gives the oracle ceiling for a deterministic one-form lookup. It is 9,365/9,712 (96.43%). Table 7.1 reports 96.41%, which implies 9,363 at conventional rounding. This difference is independent of training or tie order. By contrast Table 7.1's actual Norma mapper accuracy of 82.51% is inside the current train-tie sensitivity bounds. There are 65 tied forms covering 95 dev tokens. Allowing a fixed choice among each form's top targets yields between 7,969 and 8,044 matches. These oracle diagnostics do not enter model selection or scoring.

These inconsistencies rule out a count-only repair against the dissertation under fixed representations and ordinary rounding. Possible changes to data, representations or reporting remain unresolved. Obtain source-confirmed processed split hashes, row rules and the exact scorer before a published-score claim. Any held-out validation requires separate authorization.

## Reproduce

Review [pins](sources.json), [fetcher](fetch.py) and [audit](c2_audit.py) before use. From the repository root, use a fresh private directory and CPython 3.12. The optional network step reads only listed public sources and extracts one named preprocessing script from the software archive. Keep inputs private under the [project data terms](../../../data/phase1.md). Execution uses only the two hash-checked upstream scripts in a temporary directory, alongside the local audit. Python 3.12 warns about the upstream regex escape. The warning does not affect output.

```bash
umask 077
p=research/runs/C2-operator26-20261226-01
d=data/local/c2-review
python3 -B "$p/fetch.py" "$d"
python3 -B "$p/c2_audit.py" "$d" > "$d/replay.json"
cmp "$p/stats.json" "$d/replay.json"
python3 -B -m unittest discover -s "$p"
```

Board conditions: study

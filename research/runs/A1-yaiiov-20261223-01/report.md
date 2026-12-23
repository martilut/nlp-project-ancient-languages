# A1 · Does the Meyer split keep repeated passages apart?

A1-yaiiov-20261223-01 · yaiiov · 23 December 2026 UTC · Exploratory audit · Ready for independent review

**Keep the frozen 484/98/118 split.** Of 118 test passages, 18 share at least eight consecutive German words with a training passage. Only two share ten and none share twelve. These counts measure repeated wording. They cannot establish how much a model benefited from it.

**Preserve the translator’s notes for error analysis.** In development row 1455, a reference correction changes a body part. A model that follows the printed text can therefore disagree with the reference. Reviewers should record both readings before assigning an action error.

## What was checked

The [course inventory](../../../data/phase1.md) already screens for near-duplicate passages by four-word containment. This audit asks whether shorter sequences recur across chapters and whether the paired cells refer to the same part of the book. A displaced passage would warrant manual boundary review. A recurring phrase warrants a sensitivity check before drawing conclusions about transfer.

The extraction reproduces the ordered bilingual digest and the IDs, chapters, pages, word and letter counts of all 742 candidates. At this revision, adding two to the API row number recovers the full HTML row ID. The 42 exclusions cover 40 introductory items and duplicate rows 1126–1127. No course data changed.

- **Source placement.** Of 853 retained German fragments, 848 matched their section or whole page after ignoring punctuation, spaces and case. The other five occur on the cited page. Rows 1038 and 1298 point to numbered sections on pages without parsed sections. Rows 1173, 1212 and 1507 have inconsistent section endings. These are locator flags. The page transcriptions are related to the comparison table and cannot independently establish transcription accuracy.
- **Pair boundaries.** A second parser agreed on German cells and all non-test English cells. The screen flagged 12 of 582 train/dev pairs for numbering gaps, English/German word ratios outside 0.8–1.5 or at least two unmatched body or direction categories. [Triage by ID](review.csv) accounts for both numbering gaps and finds no clear shift in the two length outliers. Compounds and non-directional adjectives can trigger false alarms. Full semantic alignment remains unverified.
- **Editorial decisions.** The 162 note links span 98 training and 32 development rows. The [15 selected examples](results/interpretations.csv) illustrate interpretive choices. They are a purposive sample and cannot estimate an error rate.

### Three cases to inspect

| ID | Evidence | Consequence |
|---|---|---|
| 1455 · dev | The [print](https://www.digitale-sammlungen.de/en/view/bsb00024580?page=277) specifies an arm in a stepping instruction. [Note 443](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318#cite_note-443) explains the correction to a foot. | A word-presence check misses the change because the passage mentions an arm earlier. |
| 1159 · train | [Note 354](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318#cite_note-354) credits [Lund 26r.3](https://www.wiktenauer.com/index.php?title=Joachim_Meyer/Lund-1570_Comparison&oldid=164492) for a reading that differs from the [print](https://www.digitale-sammlungen.de/en/view/bsb00024580?page=130). | Preserve the witness identifier when reviewing the disputed clause. |
| 1126–1127 · excluded | The [print](https://www.digitale-sammlungen.de/en/view/bsb00024580?page=118) distinguishes two instructions. Row 1127 repeats section 6 in German while its label and English point to section 7. | The existing exclusion catches a genuine pairing defect. Keep both excluded. |

## How sensitive is reuse to the threshold?

Each target ID counts once if any training passage matches. Strict matching uses NFC, case folding and alphanumeric tokens. The spelling check also removes combining marks and maps v to u and j to i.

| Minimum words | Dev / 98 | Test / 118 | Dev with spelling changes | Test with spelling changes |
|---|---:|---:|---:|---:|
| 6 | 51 | 62 | 53 | 62 |
| 8 | 9 | 18 | 10 | 18 |
| 10 | 1 | 2 | 1 | 2 |
| 12 | 0 | 0 | 0 | 0 |

The longest train/test matches are 1406–1461 (11 tokens) and 1289–1317 (10). Two training IDs, 1054 and 1574, match the same dev ID 1450 at ten tokens. See [pair IDs and zero-based offsets](results/overlap.csv) for train versus dev/test at eight or more words in either mode and [all thresholds](results/sensitivity.csv) for aggregate counts. In the pair table, zero means below the six-token reporting threshold.

A second scan found no 20-token windows across core splits with three or fewer substitutions after spelling changes. With four disjoint five-token blocks, at least one must match exactly for such a window. Four training passages and one dev passage were too short. Insertions, deletions, paraphrases and pretraining exposure remain outside this check.

**Verse reuse.** Nested tables hide rows 1108 and 1208 from the original extraction. The Sword poem (1108) shares eight or more consecutive words with ten training passages. Neither nested row has a strict six-word hit against dev or test. Keep these out of training and retrieval along with the 219 additional dagger and polearm rows. The 71 candidate Lund links to training rows need witness review before historical use.

**Proposed sensitivity check.** The designated evaluator could report the paired normalized-minus-raw chrF difference again after setting aside the 18 test IDs at eight words, then the two at ten. Preserve pairs and report chapter counts because length and weapon mix may change. These thresholds are exploratory. This audit used no predictions and did no test scoring.

## Reproduction

Base commit [176e919](https://github.com/martilut/nlp-project-ancient-languages/commit/176e919d9485eb97d3b5d1d13fdc6d873feecb67). The code verifies the [split](../../../data/meyer-splits.csv) and [candidate](../../../data/meyer-candidates.csv) hashes, the ordered text digest from [prepare.py](../../../data/prepare.py) and [302 page revisions](results/page_revisions.csv). The run stops after one pass over the fixed inventory and comparison sets. CPU only, zero GPU hours, no model calls or paid services.

From the repository root with Python 3.12 and curl, run the following in a fresh virtual environment. Tested with Python 3.12.13 on macOS arm64.

```sh
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install lxml==5.2.1
cd research/runs/A1-yaiiov-20261223-01
python fetch.py
python audit.py
python -m unittest -v test_audit
shasum -a 256 -c SHA256SUMS
```

On Linux, use `sha256sum -c SHA256SUMS` if needed. Fetch resumes by reusing complete files in `private/raw/`. Later steps run offline. Keep assertions enabled. If a pinned page renders differently, investigate the mismatch before changing hashes. The scan links above are for manual inspection.

[Checksums](SHA256SUMS) cover the code, review log and all CSVs, including locally generated section, alignment, note, Lund, supplement, short-row and match tables in `results/`. The fine-grained tables stay out of Git. The near-match table has only a header when no windows qualify.

**Data handling.** yaiiov retains the private cache. The [Meyer table](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318) includes Michael Chidester’s transcription and Rebecca L. R. Garber’s translation. The Lund comparison credits Olivier Dupuis and Dierk Hagedorn. Some additional polearm rows include Jon Pellett’s draft. See the [course data card](../../../data/phase1.md) for attribution and scope. Keep all source text and derived JSONL private. The full table contains test English for integrity checks. The derived test file omits English prose, and the reuse scan uses German only.

## Review

Independent reproduction and historical review are pending. Check the five locators, the three cases above and whether the longest overlaps are routine formulas or shared instruction. No board assignment or acceptance is implied.

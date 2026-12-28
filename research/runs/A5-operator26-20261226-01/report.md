# A5-operator26-20261226-01 · Locating editorial changes in the English reference

A5 · operator26 · 26 December 2026 UTC · exploratory first pass · independent adjudication pending

**Flag 22 notes for closer review.** Of 162 train/dev links, one reader provisionally marked 18 as adopted textual changes, three as changes to depicted sides, and one as a reading explicitly imported from another witness. Every note in these three classes has a separate German source span. The labels describe the translator's choices. They cannot establish the historically correct motion, a reference error rate or model accuracy.

## Pilot and scope

The pilot asked whether a footnote marks local editorial intervention or merely explains wording. Two cases show why the distinction matters.

- At 1455, [note 443](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318#cite_note-443) identifies an anatomy change in the step instruction. The earlier arm target in the same passage is a separate occurrence. [Print locator](https://www.digitale-sammlungen.de/en/view/bsb00024580?page=277) from A1. Check both the literal body part and the proposed correction.
- At 1159, [note 354](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318#cite_note-354) explicitly draws on [Lund 26r](https://www.wiktenauer.com/index.php?oldid=150064) for an action in the second opening instruction. [Print locator](https://www.digitale-sammlungen.de/en/view/bsb00024580?page=130) from A1. A general lineage note elsewhere does not justify this label by itself.

The earlier [A1 selections](../A1-yaiiov-20261223-01/results/interpretations.csv) were visible during this pass. This was an exploratory extension by a model-assisted reader without independent blinding. It includes all 15 prior examples and flags seven additional candidates. Use the [rubric](rubric.md) before consulting either label sheet. Treat illustrated side, hand or weapon ownership, and opponent-relative direction as separate review questions.

## Coverage and limits

A single CPU pass checked every link against the training and development chapters bearing those notes, without opening test data. The [26 chapter revisions](revisions.json) were fetched separately and pinned. Chapter, section, note order, normalized rendered note and full normalized English text matched for all 130 passages. The checks casefold alphanumeric characters and ignore punctuation and spacing. For each note, the private worksheet stores the English footnote position and a punctuation-delimited context window. These windows approximate clause boundaries. One link is before the first word. The German focus spans for the 22 flagged notes were selected manually. The remaining links have English anchors only.

| Principal function | Train | Dev | Total |
|---|---:|---:|---:|
| Adopted textual change | 15 | 3 | 18 |
| Depicted side changed | 2 | 1 | 3 |
| Imported reading | 1 | 0 | 1 |
| Conjecture | 6 | 0 | 6 |
| Rewording | 3 | 1 | 4 |
| Lexical explanation | 57 | 27 | 84 |
| Citation | 16 | 3 | 19 |
| Variant | 8 | 1 | 9 |
| Figure discussion | 6 | 3 | 9 |
| Mechanics | 4 | 2 | 6 |
| Translation policy | 3 | 0 | 3 |
| **Links** | **121** | **41** | **162** |
| Distinct annotated passages | 98 | 32 | 130 |

The three flagged classes occupy 18 distinct training and four distinct development passages. Four notes concern ownership, two anatomy and two physical side. A conjectural change counts as adopted if the translator actually used that reading. The six other conjectures require a second look, especially where a proposed repair competes with the retained text. The [full counts](summary.json) are a census of one reading. Human disagreement is unmeasured. No confidence interval or accuracy claim is warranted. Keep the primary evaluation and frozen references unchanged.

## Reproduction and review

Base 3b654b20ec321212f77495286b72706e420e2a26. Python 3.12 standard library and curl. CPU-only, no paid services or model inference on the translation benchmark. Use the A1 custodian's approved private cache, the checksum-locked `results/notes.csv` and private storage for the new worksheets. Keep training, development and test sources separate. No full-book fetch is required.

```sh
# Set A1_PRIVATE and A1_LINKS to the authorized cache and notes.csv.
umask 077
python3 -B -m unittest -v test_audit
python3 -B fetch.py private/pages
python3 -B audit.py "$A1_PRIVATE" "$A1_LINKS" private/pages --blank private/second-reader.csv
sha256sum -c SHA256SUMS
# Only after independent annotation. FIRST and SECOND identify the two frozen sheets.
python3 -B audit.py "$A1_PRIVATE" "$A1_LINKS" private/pages --labels "$FIRST" | diff -u summary.json -
python3 -B audit.py "$A1_PRIVATE" "$A1_LINKS" private/pages --labels "$FIRST" --second "$SECOND" --conflicts private/conflicts.csv
```

The first-pass sheet SHA-256 is `1876d4f8a6e425c90c5bd56a9be25b08482eacbe4f482ec3a49038e4c386308b`. This study separates repeatable anchor checks from subjective coding. The project custodian holds the private sheet needed to reproduce the first reader's counts. A second reader should freeze an independent sheet, compare categorical agreement and spans, and seek human adjudication with dissent preserved. Keep all source text, per-note labels and conflicts private. Source credits are Michael Chidester (German transcription) and Rebecca L. R. Garber (English translation) via [Meyer revision 168318](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318). See the [course data card](../../../data/phase1.md). No rights to redistribute note text are assumed.

Board conditions: study

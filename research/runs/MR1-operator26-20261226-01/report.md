# MR1-operator26-20261226-01 · Translator lineage and two new sword locators

26 December 2026 UTC · independent desk check of [CPU-01](../CPU-01/sources.md) · base 3b654b20ec321212f77495286b72706e420e2a26 · shortfall documented

## Decision

**One current reference lineage, zero admitted alternatives, 0/98 IDs ready for a two-lineage panel.** I concur with the shortfall in CPU-01. The 35-ID sword ceiling is correct as a count of the development chapters in scope. It is not a passage match. Any sword-only study would still leave 25 dusack and 38 rapier passages uncovered. MR2 must stop here under [the panel protocol](../../../evaluation/multi-reference.md). No reference collection, scoring, outreach, private text release or spending took place.

## Independent checks

| Candidate | Source and accessible evidence | Decision |
|---|---|---|
| Rebecca L. R. Garber, edited by Michael Chidester | [HEMA Bookshelf](https://www.hemabookshelf.com/meyer-translation) lists three editions of the same translation of the 1570 print. Its reference volume includes Chidester's German transcription and editorial notes. | Keep one lineage. A draft, reading edition or alternate layout cannot contribute a second independent translator. Preserve the [dataset credits](../../../data/phase1.md). |
| Mike Rasmusson | [Translator's index](https://schielhau.org/Meyer.title.html) credits Kiermayer's transcription of the 1570 work, reports cessation of updates in 2003 and cautions about errors, especially preambles. It indexes the three sword chapters. A plate can span two faces. | Plausible secondary sword pilot. This pass verified the index and [chapter 6](https://schielhau.org/Meyer.p23.html) via web reading. Direct automated reads of the index and all seven candidate pages returned HTTP 403 here. I cannot reproduce the earlier 200 statuses. Record version and rights before collection. |
| Jeffrey L. Forgeng | [Publisher's 1570 listing](https://www.pen-and-sword.co.uk/The-%20Art-of-Combat-Paperback/p/18534) identifies *The Art of Combat*, ISBN 9781526771100. [Earlier edition](https://books.google.com/books/about/The_Art_of_Combat.html?id=-9OXQgAACAAJ) published in 2006. | Best lead for all three weapons. Check one authorized copy for exact source, dependencies, interventions and rights. Group printings conservatively. Exclude the similarly titled [1568 Lund work](https://www.casematepublishers.com/9781473876774/the-art-of-sword-combat/) even where its subject is closely related. |
| Michael G. Thomas | [Academy of Historical Fencing workbook v0.7](https://swordfight.uk/wp-content/uploads/2016/11/Meyer-Longsword-Worksbook-v0.7.pdf) credits Thomas with translation and notes, copyright 2014–16. Chapter 4 contains substantive entries for Krumphau and Kurtzhau among placeholders. Chapter 6 is a placeholder. | **New locator leads** on printed pp. 21 and 23 for development IDs 951 and 953 respectively, based on German heading matches. No alignment established. This is a pedagogical workbook. Inspect changes, full coverage, dependence on previous English versions and permissions. |
| More leads | An [AHF announcement](https://www.youtube.com/watch?v=gblMagoqOqs) describes a hybrid rapier guide with imported sections. An indexed [Fencers Guild listing](https://www.fencersguild.com/shop/detail/joachim-meyer-the-art-of-fencing-with-the-dusack-from-the-celebrated-printed-treatise-strasbourg-1570-85) advertises an English 1570 dusack book. | Discovery only. No qualifying file, full edition, exact chapter coverage, rights or independently established human translation lineage verified. A publicly visible listing or a free book alone supplies no project authorization. |

## Direct evidence of contact between editions

The pinned [Meyer apparatus](https://www.wiktenauer.com/index.php?oldid=168318#cite_note-318) discusses alternate decisions. I checked the [A1 evidence extractor](../A1-yaiiov-20261223-01/evidence.py) and the existing 162 training/development note links. Exact surname matches for Forgeng, Rasmusson, Rasmussen, Thomas and Kiermayer occur at two training IDs. Note 318 at 1057 names Forgeng and Rasmusson, and [note 329](https://www.wiktenauer.com/index.php?oldid=168318#cite_note-329) at 1082 names Rasmusson. None occur in 41 links across 32 development IDs. The other 66 IDs supply no linked notes in this extraction.

This establishes awareness within the apparatus. It cannot identify which editor consulted a translation, when, or whether the underlying English was revised as a result. Chronology alone cannot rule out influence on a later edition. Ask for the translator and editor's dependency history before certifying independence. Avoid declaring shared lineage solely from a citation.

## Admission checklist and fallback

1. Obtain permission for the specific use, including secure transcription, alignment, evaluation and aggregate reporting. Check whether a copy may be held by the reviewer. Record the 1570 edition, exact printing, version, translators, editors, prior translations consulted, and source folios. Exclude editorial commentary, imported examples and passages from different witnesses.
2. With no suitable published source, request human approval before contacting or commissioning a qualified ENHG translator. Supply only the frozen German spans with neutral ID and location, masking existing English, model output and suggestions. Require an independent work statement, permissions and a stable version. Request literal readings, alternatives, uncertain clauses and editorial interventions separately.
3. Before any scores, predeclare a metadata-based balanced pilot across all seven chapters. A second reader independently checks exact span, order, omissions, additions and editorial emendations. Record refusals. Preserve differing readings such as [1455](../A1-yaiiov-20261223-01/results/interpretations.csv) separately. Require one independent lineage covering every selected ID. Never fill gaps by mixing translators.

## Reproduction and limits

Question and stop rule were to check coverage and existing evidence of dependence using the available development metadata, notes and accessible edition records. No inference, GPU or test access. Use one Python 3.12 process with only the standard library. Point `D` at a private folder with the canonical C4 `meyer-dev.jsonl`, A1 `private/notes.jsonl` saved as `notes.jsonl` and A1 `results/notes.csv` saved as `notes.csv`. The latter two files exclude held-out rows. The [script](mr1_audit.py) pins each digest. Use the C4 development bytes because A1 exports may serialize fields differently.

```bash
p=research/runs/MR1-operator26-20261226-01
python3 "$p/mr1_audit.py" "$D" | diff -u "$p/stats.json" -
python3 -m unittest discover -s "$p"
```

[Counts](stats.json) reproduce the title probes, development coverage and note mentions. Admission decisions in the output reflect the manual review at the date above. Source records, provisional correspondences and bibliographic claims need independent rechecking. The targeted English search included publisher records, the Schielhau index, 1570 chapter translations and training workbooks. A missing clearance here does not establish that no authorized translation exists. Formal review, board decision and integration remain with the project.

Board conditions: study

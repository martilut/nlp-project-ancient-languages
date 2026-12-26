# P2-operator26-20261226-01 · Interrupted words and omissions across editions

26 December 2026 UTC · private preparation for P2 · partial exploratory review · base 3b654b20ec321212f77495286b72706e420e2a26

## Decision and scope

Keep the 19 Luther signatures and 16 GHDI units in the [DEV-02 review queue](../DEV-02/report.md) under quarantine. Zero admitted for training, retrieval or scoring. This diagnostic checks the pinned Oxford PDF, both GHDI pages and a scan of their cited English edition. It tests whether the unit boundaries survive a second extraction and whether missing material is present in the cited English print. No new model runs, test access or paid compute. All files remain private except code and metadata.

## Luther

The [Taylor edition](https://users.ox.ac.uk/~fmml2152/Reformation/Luther1530-Sendbrief.pdf) identifies the 1530 print ARCH. 8°.G.1530 (9), Taylor Institution Library, on PDF page 2. That page reserves rights and states permission requirements. Keep publication of excerpts, distribution of transformed texts and loading a retrieval system on hold. Consult the library before further use.

I extracted the body of PDF spreads 29–66 with PyMuPDF by font size and position, independently of the Poppler word-box heuristic. All 19 signature markers agree in order on each side. The two extractors disagree by a single whitespace token at three signatures per language. The comparison uses the previous public word counts, without claiming matching text.

| Side | DEV-02 words | Independent words | Independent minus DEV-02, changed signatures |
|---|---:|---:|---|
| German | 7,068 | 7,065 | a2v −1, a3r −1, b4v −1 |
| English | 7,139 | 7,138 | a2r −1, b1v −1, b2r +1 |

German markers **a3r, b2r, c1v, c2r** interrupt apparent words on PDF spreads **35, 48, 62, 65**. Three markers have letters directly on both sides. One follows a line-final hyphen. The same test flags zero English markers. Independent extraction finds 66 English letter–hyphen–line-break–letter sequences and zero German instances of that specific pattern. This count excludes a hyphen interrupted by a signature. Review each hyphen before joining. It could be lexical. Keep a continuous source stream with signature offsets and display both neighboring signatures to reviewers. Segment by clauses before allowing an aligned pair. Printed signatures alone do not define translation units. Possible glyph omissions remain open.

## Twelve Articles

GHDI's [German](https://germanhistorydocs.org/de/von-den-reformationen-bis-zum-dreissigjaehrigen-krieg-1500-1648/ghdi%3Adocument-4323) credits Günther Franz, WBG 1963, pp. 174–179. Its [English](https://germanhistorydocs.org/en/from-the-reformations-to-the-thirty-years-war-1500-1648/ghdi%3Adocument-4323) credits James Harvey Robinson, *Readings in European History* II, Ginn, pp. 94–99. The [English print](https://archive.org/details/readingsineurope02robiuoft/page/95/mode/2up) predates the 1963 German edition. The four preface divisions and twelve numbered article/conclusion counts match DEV-02. Modern introductions are excluded. The German heading before the preface and the transition heading before article 1 remain outside the four preface spans. The English transition is part of the fourth unit.

I inspected printed pp. 95–99 (PDF pages 133–137) against both GHDI language versions. The following German ranges use one-based, inclusive whitespace positions within each pinned German article including headings. They are conservative review windows, **not deletion labels**. Source-word counts alone cannot locate a translation gap.

| Article | DE/EN words | German review window | Observation and action |
|---|---:|---|---|
| 1 | 158/72 | 69–158 | Robinson pp. 95–96 and GHDI both end after the requirement for unaltered teaching. The German theological rationale continues. Also check a minor noun substitution in the opening petition between the print and GHDI. |
| 2 | 296/182 | 131–258 | Robinson p. 96 and GHDI move to small tithes without the extended German provisions about taxation, prior sales and redemption. Split before comparing the closing rule. |
| 4 | 179/189 | check the water-purchase clause | The bracketed German adverb in both English versions begins with a different vowel from the GHDI German. The English construction depends on that reading. Resolve the textual variant before judging polarity or agency. |
| 5 | 151/96 | 78–151 | Robinson p. 97 explicitly quantifies the price where GHDI English inserts an ellipsis. Both English texts end at household fuel, before the German discussion of construction timber and negotiated exceptions. Review the price separately from the missing tail. |
| 11 | 94/34 | 38–94 | The English on p. 98 and GHDI both end after the condemnation of dispossession. German examples and elaboration continue. |
| 12 | 138/159 | whole conclusion | Both languages reach the closing blessing. Robinson p. 99 then switches to editorial commentary. Keep that commentary excluded. Full semantic correspondence remains unverified. |

Articles 3 and 6–10 and the preface still need clause-level review. The [GHDI terms](https://germanhistorydocs.org/en/terms) differentiate individual sources from commissioned translations. The specific credit here is to a prior publication. Confirm the terms for each source and edition before reusing text. No rights determination or contact was made.

## Reproduce

Use Python 3.12 and PyMuPDF 1.26.7 in a private environment, one CPU process. Stop at any digest change. Use existing authorized copies in `data/local/expanded-raw` named `send.pdf`, `twelve`, `twelve-de` as identified in [the expanded source list](../../../data/expanded.sh). Only those three inputs from that list are needed. Do not fetch any held-out partitions. Use [the Robinson scan](https://archive.org/download/readingsineurope02robiuoft/readingsineurope02robiuoft.pdf) as `data/local/robinson.pdf`. The latter file is 34,612,375 bytes and includes an OCR layer. The five automatic anchors locate the inspected pages. Recheck the rendered scans to replicate the manual interpretation.

```bash
p=research/runs/P2-operator26-20261226-01
python3 "$p/p2_audit.py" data/local | diff -u "$p/stats.json" -
python3 -m unittest discover -s "$p"
```

[Counts and scan hash](stats.json) · [GHDI hashes](../DEV-02/locators.json) · [Luther hash](../../../data/expanded.sha256). A second reader should review the windows, both sides of each broken word, source-specific permissions and the original German print before accepting any unit. Independent checking and integration are pending.

Board conditions: study

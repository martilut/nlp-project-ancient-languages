# A2 · Phase 1 clean build and attribution audit

A2-AngrySigma-20261225-01 · AngrySigma · 25 December 2026 UTC · dd69727 · CPU only, pending review

A fresh Linux directory with an empty source cache exposed a download failure. The first request in data/fetch.sh returned HTTP 403 for the pinned full Meyer HTML. The [MediaWiki parse API](https://www.wiktenauer.com/api.php?action=parse&oldid=168318&prop=text%7Crevid&format=json) returned the same page title and revision. Using the A1 two-row offset and the project's cell normalization reproduced all 742 ordered bilingual candidates, every manifest ID, chapter and page locator and both model input hashes. The API response alone is not valid input to the full HTML parser.

| Private result | Rows | SHA-256 |
|---|---:|---|
| Meyer train | 484 | 9dba1e0e085f51e9d2cd086a930dffa276508e58b11a7b27a1f7b6f2901d9d4d |
| Meyer dev | 98 | f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72 |
| RIDGES train | 48,987 | 577367d79e44aa56393151e7d3af013a7b90730e2501ee424546b1cc13537bda |
| RIDGES dev | 11,329 | 6d1c1df327c9c3a8f684b868d25fee50ee0eccb8d801a52bd0b7ff58132a0cee |
| RIDGES test | 11,251 | 123440c506fcedb018f03370fef0ebcd52dfbe447a33bacb1443e5d2ccc6e599 |

RIDGES counts refer to usable pairs. All three raw files matched data/prepare.py. The prepared train and test files differ from upstream because the existing builder removes three malformed rows in total. The bilingual digest covers the entire Meyer inventory for integrity only. No Meyer test file was emitted by this alternate builder. There was no held-out scoring, training, model call or new spend. The clean directory shared the host's Python installation. The audited scope is [Phase 1](../../../data/phase1.md), excluding additional corpora.

## Reproduce from a fresh checkout

Try bash data/fetch.sh in a separate clean checkout to test the default route. For the API path on Linux with Python 3.12, use these commands from the repository root with a fresh data/local directory. Keep assertions enabled. Retain the data card with private files.

```bash
set -eu
umask 077
mkdir -p data/local/raw
curl -fsSL 'https://www.wiktenauer.com/api.php?action=parse&oldid=168318&prop=text%7Crevid&format=json' -o data/local/raw/meyer.json
python3 research/runs/A2-AngrySigma-20261225-01/rebuild.py data/local/raw/meyer.json data/local/rebuilt
for split in train dev test; do
  file=german-ridges.$split.txt
  curl -fsSL "https://raw.githubusercontent.com/coastalcph/histnorm/0eac17927d3a3fa5cc4e2472d57f3acca41c6655/datasets/historical/german/$file" -o "data/local/raw/$file"
done
(cd data && python3 -c 'from pathlib import Path; import prepare; prepare.ridges(Path("local/raw"))')
sha256sum data/local/ridges-*.tsv
```

## Source notices and limits

- [Meyer revision 168318](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318) credits the 1570 transcription to Michael Chidester and the English translation to Rebecca L. R. Garber, *Foundational Description of the Art of Fencing*, HEMA Bookshelf, 2023. Both rows show the same attribution badge. Despite the image filename CCBY30.png, the page notice and [linked policy at revision 140707](https://www.wiktenauer.com/index.php?title=Wiktenauer:Copyright_Policy&oldid=140707) point to CC BY 4.0. Preserve both credits and identify text extraction and normalization. No inference about images, other editions or witness layers.
- The [pinned HistNorm README](https://github.com/coastalcph/histnorm/blob/0eac17927d3a3fa5cc4e2472d57f3acca41c6655/README.md#L293-L295) labels RIDGES CC BY 3.0 but links to BY-SA 3.0. The label and target disagree. Confirm the applicable terms for the exported historical and normalized columns with the dataset maintainers before redistribution. No source material is included.

Board conditions: study

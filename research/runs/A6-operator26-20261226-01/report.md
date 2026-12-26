# A6-operator26-20261226-01 · Dagger and polearm coverage, rights and phrase reuse

A6 · operator26 · 26 December 2026 UTC · exploratory inventory complete · independent review pending

**Keep all 219 passages quarantined from training, retrieval and scoring.** Only the first staff table has English and the edition marks that draft as copyrighted. These passages expand weapon coverage within one work. They cannot establish transfer across authors or works.

## What was checked

The question was whether any supplemental section already supplies a documented, reusable parallel set with independent wording. This CPU-only audit checked the A1 outside inventory once against [section 2 of Meyer revision 168318](https://www.wiktenauer.com/api.php?action=parse&oldid=168318&section=2&prop=text&format=json), with no models or paid services. It compared all German and English fields after A1 markup removal, checked headers and excluded one image-only halberd row. All 219 rows matched. The two nested rows and three short items from A1 are separate.

| Section | German rows | German words | English rows | German rows sharing ≥8 words with any core split |
|---|---:|---:|---:|---:|
| Dagger | 80 | 6,284 | 0 | 6 |
| Staff | 58 | 7,160 | 58 | 11 |
| Halberd | 34 | 3,700 | 0 | 8 |
| Long staff, part I | 25 | 2,556 | 0 | 3 |
| Long staff, part II | 22 | 2,779 | 0 | 1 |
| Total | 219 | 22,479 | 58 | 29 |

Word counts use whitespace. The English draft contains 6,879 words. The 161 blank English cells describe this edition's tables. Published translations cover more material.

## Source decisions

The [credit table](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318#Copyright_and_License_Summary) and [site guide, revision 140707](https://www.wiktenauer.com/index.php?title=Wiktenauer:Copyright_Policy&oldid=140707) distinguish three cases.

- Michael Chidester's 1570 transcription carries the site's attribution label ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Retain the author, work, revision and markup changes. No images are included.
- Jon Pellett's staff translation carries the site's copyrighted label. The site's hosting permission gives us no documented redistribution grant. Seek specific authorization before reuse. No English passage is distributed here.
- The [Garber publisher catalogue](https://www.hemabookshelf.com/meyer-translation) lists dagger and polearms beginning on pages 307 and 331 of the Reference Edition, volume 1. Its sections on staff, halberd and long pike begin on 333, 357 and 369. The catalogue for [Forgeng's translation](https://www.academyofhistoricalarts.co.uk/shop/the-art-of-combat/) also lists those weapon classes. These are acquisition leads. No edition-level alignment, independence or text permissions were verified. Check each edition and secure permitted access before alignment. Garber is already the course translator.

## Phrase reuse

The [A1 audit](../A1-yaiiov-20261223-01/report.md) records longest contiguous German matches from six words upward. This study uses its checksum-locked metadata only for core comparisons. No held-out source or reference file was opened. We count each matching supplemental row once per column. The union removes duplicates across splits. Internal counts include both ends of supplemental pairs, including pairs across sections.

| Strict minimum | Train | Dev | Test | Any core | Internal |
|---|---:|---:|---:|---:|---:|
| 6 | 120 | 56 | 57 | 129 | 139 |
| 8 | 26 | 2 | 5 | 29 | 43 |
| 10 | 3 | 0 | 3 | 5 | 8 |
| 12 | 0 | 0 | 0 | 0 | 2 |

A1's strict comparison ignores punctuation and case. Folding diacritics and v/u and j/i yields 29 at eight words, with six matching test, up from five. Three of the 58 staff passages already match test at the strict eight-word threshold. A twelve-word check alone would miss this exposure. Exact reuse can reflect stock instructions. Neither full independence nor leakage follows from an isolated phrase. For any future extension, group connected formula and passage families before splitting and retain a separate documented permission decision per layer. See [all thresholds](summary.json).

## Reproduction and review

Base 3b654b20ec321212f77495286b72706e420e2a26. Python 3.12 with lxml 5.2.1. Use the private A1 custodian's existing `results` and `supplement.jsonl`. No new full-book extraction is needed. The script checks A1 inventory and match digests and the pinned section revisions. Authorized reviewers can reuse the local edition cache or obtain only the two sections and guide from the public API on an approved private machine. Keep this cache outside Git.

```sh
# Set A1_RESULTS, A1_SUPPLEMENT and CACHE to the three authorized locations.
for i in 2 3; do
  curl -fsSL "https://www.wiktenauer.com/api.php?action=parse&oldid=168318&section=$i&prop=wikitext%7Ctext%7Crevid&format=json&formatversion=2" -o "$CACHE/section$i.json"
done
curl -fsSL 'https://www.wiktenauer.com/api.php?action=parse&oldid=140707&prop=wikitext%7Crevid&format=json&formatversion=2' -o "$CACHE/policy.json"
python3 -B -m unittest -v test_audit
python3 -B audit.py "$A1_RESULTS" "$A1_SUPPLEMENT" "$CACHE" | diff -u summary.json -
sha256sum -c SHA256SUMS
```

Ask a second reader to verify the rights labels, the image-only row and the deduplicated counts. No public text, test predictions, release decision or change to the course split.

Board conditions: study

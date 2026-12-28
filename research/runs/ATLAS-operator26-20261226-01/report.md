# ATLAS-operator26-20261226-01 · German forms across time and language areas

ATLAS proposal · operator26 · 26 December 2026 UTC · exploratory lookup complete · historical review pending

**Winden occurs 42 times in 29 Meyer training rows and 53 times in 30 screened ReF documents** under normalized whole-word matching. Widening the search to *wind-* returns 94 and 506 hits respectively. Spelling search alone cannot identify a technique, and the ReF sample does not provide a second independent fencing witness. The private concordance lets a reader inspect each German occurrence against its local context and source metadata.

## Coverage and comparison

| Normalized word | Meyer hits | Meyer per 100k | ReF hits | ReF per 100k | ReF hit documents |
|---|---:|---:|---:|---:|---:|
| Ort | 130 | 205.07 | 542 | 16.88 | 98 |
| Sterck | 44 | 69.41 | 74 | 2.30 | 33 |
| Winden | 42 | 66.25 | 53 | 1.65 | 30 |
| Ochs | 3 | 4.73 | 7 | 0.22 | 5 |
| Schiessen | 3 | 4.73 | 62 | 1.93 | 28 |

Meyer has 63,393 indexed German tokens in 484 training rows from one book. ReF has 3,210,967 in 189 screened documents, with 3,212,354 diplomatic XML units. The index covers 4,110 and 276,092 normalized keys respectively. The denominator includes rows with zero matches. Each token begins with a Unicode letter or number and continues through letters, numbers, combining marks or zero-width joiners. Search keys use NFC and lower case, convert long s to s and drop joiners. Accents and ß remain distinct. The browser also supports literal case-sensitive surface forms, alternative spellings and prefixes.

[Counts](counts.csv) include deliberately broad prefix probes and sensitivity to removing the largest contributing source group. A group is a ReF ID or the entire Meyer book. Removing Meyer leaves no fencing evidence in this index. The largest ReF document for Winden supplies 8 of 53 hits. Unique context counts collapse identical normalized windows with the same center position. Shorter repeated phrases and near copies can still inflate counts. Group membership gives no guarantee of independent transmission.

[Exposure](exposure.csv) stratifies counts by medium, area and 50-year interval. Of 189 ReF records, 111 give bare years and 13 have simple ranges or alternatives wholly inside a bin. The 65 others retain 1,102,711 tokens in an unplaced category. The browser retains original date descriptions and separates bare years from ranges. Fifty-year bins start in years ending 01 or 51. A date may pertain to a particular copy. A regional label describes a catalogued language area. Meyer has a publication year of 1570 and no assigned area in this index. Date, genre, text preparation and authorship are confounded. These counts cannot establish a geographic origin or historical change of sense.

[Exploratory nearby forms](profiles.csv) record hit windows containing a specified normalized neighbor within six tokens either side, excluding the hit itself and staying inside the row. The neighbor list was chosen after inspection. In Meyer, 11 of 44 Sterck windows include *klingen*, 21 of 130 Ort windows include *gesicht*, and 4 of 42 Winden windows include *schneiden*. These cues can prioritize inspection. A neighboring word alone cannot establish grammatical roles, sequence or a proposed reading. Ochs expands from 3 hits to 36 with a prefix. Schiessen expands from 3 to 49 with the intentionally broad *schie-* probe. Neither prefix measures a lemma.

## Reproduction and safeguards

Base 3b654b20ec321212f77495286b72706e420e2a26. [Summary and pinned hashes](summary.json). The private custodian supplies only the screened ReF train and frozen Meyer train JSONL files. The builder checks their digests and the pinned metadata before parsing. It retains German only. It excludes F310, alternate duplicate layers, review pools, development and test materials. No training or inference was performed. A single CPU build took 9.33 seconds and 184,112 KiB peak RSS with Python 3.12.3. No paid resources were used.

Run from this directory. PRIVATE_TRAIN holds the two authorized input files. OUT names a new directory outside the repository. Never distribute the generated HTML, which contains the complete private German input, or the example CSV.

```sh
umask 077
sha256sum -c SHA256SUMS
python3 -B -m unittest -v test_atlas
python3 -B build.py "$PRIVATE_TRAIN" ../../../data/ref-sources.csv "$OUT"
for f in counts.csv exposure.csv profiles.csv summary.json; do cmp "$OUT/$f" "$f" || exit 1; done
node check.cjs "$OUT"
```

Open the generated index.html locally in a current browser with gzip DecompressionStream support. No server, package installation or external assets are needed. Node 24.22.1 verified all 3,274,360 token offsets, the 20 aggregate slices and interface operations in a minimal document tree. Chromium verified search and paging at 1280 and 390 CSS pixels on the offline build. Human review, family grouping and independent replication remain pending.

Sources are [ReF 1.0.2](https://zenodo.org/records/5793616), Halle and Bochum, and [Meyer revision 168318](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318), German transcription by Michael Chidester, HEMA Bookshelf. ReF archive attribution indicates CC BY-SA 4.0 with conflicting metadata. Meyer German text uses CC BY 4.0. Preserve the [expanded card](../../../data/expanded.md) and [phase 1 card](../../../data/phase1.md). This package contains code, a blank interface and aggregates only.

Board conditions: study

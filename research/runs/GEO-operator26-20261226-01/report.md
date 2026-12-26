# GEO-operator26-20261226-01 · Do date and language area help predict nearby words?

26 December 2026 UTC · exploratory ATLAS extension · base 3b654b20ec321212f77495286b72706e420e2a26 · screened ReF training only

**Keep the date and region filters for inspection. This pilot gives no reason to favor matching documents automatically.** Across 77 held source groups the mean Brier loss for predicting an exact neighboring word was 0.999667 using the target and medium and 0.999779 with added weight for matching region and period. Lower loss is better. The change was small, and a shuffled-label check did not distinguish the observed gain from chance variation under the specific shuffle scheme. Timing and place may still matter for meaning.

## What was predicted

Given an occurrence of one of five ATLAS forms, predict the identity of a word drawn uniformly from its three nearest tokens on either side. The center is hidden from the response but its identity is given to both predictors. Words are unordered within this window. This measures exact German lexical agreement. The outcome contains inflections, spelling variants, function words and unrelated senses. There are no translations, expert judgments, inferred dates or new geographic assignments.

[ReF 1.0.2](https://zenodo.org/records/5793616), [project provenance](../../../data/expanded.md) and [catalog](../../../data/ref-sources.csv). Use only the 189 screened Halle and Bochum documents, excluding F310 and alternate Potsdam layers. The archive indicates CC BY-SA 4.0 with a repository metadata discrepancy. Retain the source attribution and terms and keep all texts and caches private. No Meyer material entered this experiment.

- ATLAS token boundaries start with letters or numbers, continuing through those characters, combining marks or zero-width joiners. Use NFC, lowercase, long s → s and delete joiners. Preserve ß and accents. Match whole forms, including the literal key *schiessen*. The alternative H5 linguistic UTF stream changes boundaries and sometimes content. It is a sensitivity check on the same documents.
- Index 3,210,967 diplomatic tokens and 3,141,649 linguistic tokens, below the 6.8 million cap. Of 189 documents, 111 have a bare year and 13 have a simple range or alternative wholly within a 50-year bin starting in a year ending 01 or 51. The other 65 remain unplaced. Of 738 diplomatic hits, 640 have both usable metadata fields. One *Ort* hit lacked a complete window. The remaining 639 windows in 91 documents give 3,834 responses, within the 20,000-per-layer cap. The linguistic check uses 632 windows.
- Hold out one connected group at a time. Link document IDs in ten conservative title-based pools listed in [the code](geo.py) and link IDs sharing an identical centered five-word sequence after additional accent stripping, v → u and j → i on either layer. The duplicate screen uses unlabeled input across the corpus to define exclusions only. Eight distinct sequences linked multiple documents. Across all 189 documents this creates 154 proxy groups, 48 documents in multi-document groups, largest size nine. These precautionary blocks can merge unrelated works and miss real dependencies. They establish no genealogy.
- For each held document and target form, keep only donor documents with that form and the same medium (print or manuscript). Require two other groups. Pool all neighboring responses within each donor document and form, then mix their empirical distributions with equal weight per donor group, divided equally among its eligible documents. The augmented predictor multiplies each document weight by 1 plus 0.5 for matching language area and 0.5 for matching bin, then renormalizes. No tuning. This is a soft bonus. It does not require the two fields to match simultaneously.
- The multiclass Brier loss for observed word *w* and predicted probabilities *p* is 1 + Σ p² − 2p(w), on a 0–2 scale. An unseen word receives zero probability. Average within document-form, then within group, then equally across held groups. Positive gain is lower loss after adding metadata. Both arms share the same held outcomes in each comparison.

## Where evidence runs out

An observation here is one document-form pair. The two rightmost counts require **two distinct outside groups** each matching the same form, medium, region and period. The last column counts individual windows from such pairs. The effects by form use their own group weights.

| Form | Windows | Pairs | Held groups | Gain | Pairs with support | Windows with support |
|---|---:|---:|---:|---:|---:|---:|
| Ort | 494 | 78 | 65 | +0.000083 | 54 | 415 |
| Sterck | 52 | 25 | 25 | −0.000558 | 9 | 18 |
| Winden | 33 | 18 | 18 | −0.000558 | 3 | 6 |
| Ochs | 5 | 3 | 3 | −0.000391 | 0 | 0 |
| Schiessen | 55 | 22 | 20 | −0.000902 | 3 | 4 |
| Combined | 639 | 146 | 77 | −0.000112 | 69 | 443 |

*Ort* supplies 415 of 443 jointly supported windows. Without it only 28/145 remain. In particular, six *Winden* windows have two fully matching outside groups and *Ochs* has none. Hard filtering by both fields would discard most of the already scarce evidence outside *Ort*.

## Checks and interpretation

The [frozen plan](PLAN.md) required at least 20 held groups, 10 with changed weights, positive gain, a restricted placebo upper tail ≤0.05, and positive gain both without *Ort* and with the annotation collection matched. The support conditions passed. The performance conditions failed. Weights changed in 74 groups. Loss improved in 34, tied in 3 and worsened in 40.

Shuffle region and period jointly across singleton source IDs with windows within medium and annotation collection. Preserve every document's bundle of terms and fix all multi-document groups. Across 999 permutations at seed 42, 68 documents changed labels at least once. The mean placebo gain was −0.000381, with central 95% from −0.000947 to +0.000136. The plus-one upper-tail proportion was 0.168. Genre, date, place and transmission can violate exchangeability. This check is descriptive and its interval is a shuffled reference range.

| Prespecified variation | Scored groups | Windows | Gain |
|---|---:|---:|---:|
| Region bonus alone | 77 | 639 | −0.000132 |
| Period bonus alone | 77 | 639 | −0.000066 |
| Bare years only | 72 | 618 | −0.000111 |
| Require same annotation collection | 76 | 637 | −0.000243 |
| Omit Ort | 45 | 145 | −0.000409 |
| Linguistic UTF | 78 | 632 | −0.000414 |

The bare-year condition excluded one further donor-poor pair and the collection condition two. Each change of eligible population limits comparisons across rows.

**Additional checks after the primary result.** A second scoring implementation computed the squared errors directly for each sparse held distribution and agreed within 10⁻¹². Removing each held group in turn from both donors and queries kept the gain negative in all 77 recalculations, ranging from −0.000190 to −0.000069. Only 48.00% of held neighbor tokens had positive donor probability under the group-balanced average. Both predictors share this coverage. The metadata bonus increased twice the mean mass on observed words by 0.000078 but raised the sum-of-squares term by 0.000190. The added concentration outweighed that small gain. These checks do not address mechanisms of language change.

A useful follow-up would independently annotate sense or semantic role in sparse matched and mismatched windows, blind to area and period. Freeze spelling or lemma classes before scoring. Obtain additional independent witnesses if readers cannot distinguish meanings in context. This result is limited to five exact forms, these particular bonuses and this corpus.

## Reproduction

[Main output](stats.json) · [independent check](check.json) · [plan checksum](PLAN.sha256). Python 3.12.3, NumPy 2.3.5. Run from this directory. CORE is ref-core-train.jsonl. CACHE is the existing private H5 cache, using only the 189 F-numbered JSON files. If needed, use the separate H5 layers.py (SHA-256 `0dd8f5906b81ecd01ffb88d0fc0054adcb2a68a29f59768a8545c446253c55b2`) with the pinned ReF archive and a fresh directory. No H5 model or evaluation stage is needed. The script checks the cache digest and verifies every reconstructed diplomatic document against the frozen JSONL. The two programs each make one bounded pass. Initial single-threaded CPU runs took approximately 9 and 11 seconds, respectively. No remote inference or spending.

```bash
umask 077
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
sha256sum -c PLAN.sha256
python3 -B -m unittest -v test_geo
meta=../../../data/ref-sources.csv
out=$(mktemp -d)
python3 -B geo.py "$CORE" "$meta" "$CACHE" > "$out/stats.json"
python3 -B verify.py "$CORE" "$meta" "$CACHE" "$out/stats.json" > "$out/check.json"
diff -u stats.json "$out/stats.json"
diff -u check.json "$out/check.json"
```

Other numerical libraries can differ in trailing floating-point digits. Check support counts exactly and numeric values within 10⁻¹².

Board conditions: study

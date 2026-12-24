# DEV-02 · Meyer diagnostics and parallel source review

E1, A4 complete for two saved systems · P1, P2 partial · local-coordinator · 24 December 2026 UTC · exploratory · base 4893fca

## Does the lead depend on verbatim training phrases?

Replayed Qwen3-4B NF4 (53f6f6787d7d) and NLLB-600M FP16 (9dc497492781) against the single [Garber reference](../../../data/phase1.md). Each comparison uses identical development IDs for both systems. Differences are Qwen minus NLLB. C4 resamples seven whole chapters 10,000 times at seed 42. A1 strict source overlaps use Meyer train only.

| Included | n | Median source words | Qwen chrF | NLLB chrF | Difference [95% percentile interval] |
|---|---:|---:|---:|---:|---:|
| All | 98 | 97 | 44.81 | 33.55 | 11.26 [8.66, 13.70] |
| Exclude 8-word matches | 89 | 93 | 44.86 | 33.38 | 11.48 [8.86, 13.88] |
| Exclude 10-word matches | 97 | 97 | 44.81 | 33.59 | 11.22 [8.66, 13.70] |
| Neither system flagged | 62 | 81.5 | 43.63 | 34.95 | 8.68 [6.54, 11.38] |

Excluding eight-word matches removes three Sword Ch4, three Dusack Ch4, one Rapier Ch4 and two Rapier Ch5 passages (median 112 words). The ten-word exclusion removes one Rapier Ch5 passage (136 words). Dropping any single chapter leaves a full-set lead of 9.94–12.05. Strict reuse does not explain the ranking here. The small chapter count, possible pretraining exposure and single translator limit inference. These are direct systems with different decoding, architectures and precision. No causal tuning effect or general superiority claim follows.

## Failure triage

[Audit](audit.json) records input hashes, IDs, chapter mix and leave-one-out scores. Systems appear in table order. Use the existing C4 flags plus a screen for fewer than half as many alphanumeric words as the English reference. Counts overlap.

- Qwen flagged 2/98. Inspection of 1244 shows substantial untranslated German beyond a technical name. On 1427 repetition also triggers on the human reference. Retain the example for review of formulaic instructions.
- NLLB flagged 35/98. Repeated four-grams at least four times occur in 33, six are over twice source length and all ten generation caps coincide with repetition. Inspect 1035 and 1234 for possible omissions. Length alone cannot establish missing meaning.
- Removing the union selects substantially shorter passages (removed median 170.5). The smaller gap cannot be attributed solely to decoding failures. Keep all rows primary. Next, hold the model fixed and compare decoding policies with paired length and term-preservation checks. Automatic flags cannot adjudicate fencing semantics or hallucinations.

## P1 and P2 · review candidates only

[Locators](locators.json) contain metadata, lengths, links between related verses and private bundle digest. No new training or gold rows. The [data card](../../../data/expanded.md) and [credits](../../../data/README.md) apply.

- Ringeck revision 166314 and Pseudo-Danzig 168409 retain 16 Augsburg–Trosclair and 119 Kraków–Winslow rows. Keep both in one tradition group. Four provisional verse links use the existing inventory. Both English columns are composite. Obtain independent, blinded witness translations and adjudicate continuations before scoring.
- [Pseudo-Danzig tables](https://www.wiktenauer.com/index.php?oldid=168409#Mounted_fencing) explicitly label Stephen Cheney's 2018 draft as Rome only. MF (mounted fencing) gives 106/107 and SS (short sword) 109/113 rows with at least 50 letters on both sides. Append the numeric locator to MFRome and MFCheney or SSRome and SSCheney. These are **215 metadata leads**. Rome (Cod.44.A.8, 1452, Dierk Hagedorn) is marked copyrighted. No text exported. Verify rights, passage correspondence and independence before use. Do not pair this translation with Kraków by table position.
- Reassembled 38 Luther facing spreads as 19 matched printed signatures a1r–c2r, preserving both streams across spread boundaries. These replace the old units. Inspect the PDF for lost glyphs, headings, hyphenation and omissions. Matching signatures do not validate sentences.
- GHDI adds four preliminary preface pairs using the salutation and two argumentative transitions, excluding modern introductions. Retain 12 existing article/conclusion units. Article 5 has an explicit English omission. Articles 1 and 11 show 158/72 and 94/34 German/English whitespace words. Resolve edition differences, conclusion coverage and reuse terms before inclusion.
- The private replacement queue contains 170 units (135 + 19 + 16). Never concatenate with the old queue. All are ineligible pending review. Keep evaluation sources isolated from adaptation. No expert decisions or rights grants assumed.

## Reproduction and follow-up

From the repository root with the pinned expanded inputs and private CSVs held by the coordinator, run the following. Use the [training environment](../../../translation/README.md) and data cards. No new model inference or paid compute. CPU analysis runtime and peak memory were not measured.

```bash
python -m evaluation.dev_audit "$QWEN_CSV" "$NLLB_CSV" | diff - research/runs/DEV-02/audit.json
python data/review_expansion.py | diff - research/runs/DEV-02/locators.json
python data/inventory.py data/local/expanded-raw | cmp - data/candidates.csv
python -m translation.fit --manifest | diff - research/runs/DEV-02/subsets.json
python -m unittest translation.test_fit
```

F1/F3/S4 preparation only. Synthetic CPU tests perform one optimizer step, generation, save and reload for tiny GPT-2, Marian and BART architectures. These are software checks. Real adaptation and learning curves remain open. No held-out predictions or references accessed. Independent replication and expert review pending.

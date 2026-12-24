# Primary objective · Multi-reference evaluation

Does the estimated advantage of an adapted system over its untuned base survive changing the English translator? Do independent readers agree that the preferred output preserves the fencing action? Measure both. The existing Meyer scores use Garber alone. No second English translation has yet been verified for this benchmark.

## Phase 1 · Build and test the panel

1. **MR1 · Establish independence.** Inventory published translations and authorized access by translator, edition, source witness, coverage, dependencies and reuse terms. Check whether a version revises or copies Garber. If no independent rendering is usable, arrange a fresh translation directly from the German by a qualified reader blinded to existing English and system outputs. Obtain permission before sharing or commissioning work. Exclude machine outputs, paraphrases, revisions and translations of different witnesses from the independent panel.
2. **MR2 · Align by source.** Target the frozen 98 development IDs. Start with a chapter-balanced pilot across all three weapons selected from metadata before inspecting additional scores. Log every exclusion. For each passage store the original ID, chapter, source span and hash, reference ID, translator, version, rights, independence evidence, English text, alignment status, editorial intervention and reviewer decision privately. A second reader checks coverage and boundaries. Join split passages only when their spans match exactly. Preserve alternatives and note literal versus emended readings such as arm versus foot on 1455. Never silently correct either reference.
3. **MR3 · Implement scoring.** Test on invented examples while translations are collected. Require identical ordered source IDs across systems after joining by ID, one complete translation per independent lineage and the same frozen panel for every candidate. Reject duplicate, blank or misaligned references. Keep failed predictions empty. Verify single-reference parity and invariance to file order after canonicalization. Store panel and ID digests, counts, metric signatures and system hashes. Keep text and per-passage outputs private.
4. **MR4 · Compare frozen systems.** Freeze one pair of independent references, system contrast and eligible IDs before scoring. Use Garber and one independently verified translation for the primary panel. Treat additional translators as sensitivity analyses. Report corpus SacreBLEU chrF (0–100, default character order 6, beta 2, no word n-grams) with both reference streams together. Report chrF++ and BLEU secondarily. Reuse identical predictions. On exactly those IDs also score each translator alone. Report the paired candidate-minus-control gap under each condition, its change from Garber alone and any ranking reversals. For H1 use normalized minus raw. Adding references can mechanically increase overlap, so a higher absolute score alone cannot demonstrate model improvement.

### Ties and reference order

Freeze unique, stable translator lineage IDs before scoring. Reject duplicate keys before constructing a mapping. Different translators may agree verbatim on individual passages. Check independence by provenance. Sort the two streams by ascending lineage ID for every system, subgroup and resample. SacreBLEU 2.5.1 retains the first reference on a segment chrF tie. Empty outputs tie at zero, yet the chosen reference length can change the pooled corpus score. Keep every failure. Never select an order by observed performance.

For chrF and chrF++ report both canonical and reversed corpus scores, each single-translator score and the paired system gaps under each ordering. Report the change in the gap and flag any sign change or tie as order-sensitive or inconclusive. Require consistent direction across both orders and each translator before claiming a robust advantage. Report uncertainty separately. The [order helper](reference_order.py) assumes already aligned inputs. It does not check provenance, eligibility or ID joins. Run `python -m unittest evaluation.test_reference_order` for the synthetic tie regression.

Resample paired chapters 10,000 times at seed 42, reporting group counts, descriptive 95% intervals and leave-one-chapter-out estimates where possible. Have blinded readers independently judge disputed actions, actor, weapon, side, timing and supporting source spans before adjudication. Report disagreements separately from automatic scores.

## Phase 2 · Confirm and extend

Target all 118 held-out IDs only after human authorization and a frozen protocol, including panel eligibility. Keep references inaccessible to tuning, prompts, examples and retrieval. Keep the existing split. Treat limited coverage as a named subset, disclose coverage by weapon and chapter and retain full-split Garber results as a separate continuity baseline. Never mix panel sizes on a leaderboard. If no second independent reference qualifies, record the missing evidence and leave the primary question unresolved. Extend to other treatises only within matched witnesses.

## Run the evaluator

From the repository root with SacreBLEU 2.5.1, NumPy and SciPy installed, try the [synthetic example](../research/runs/MR3-AngrySigma-20261224-01/report.md). It exercises the CSV joins and deliberately includes an empty answer. No study data is required.

```bash
python -m evaluation.multi_reference demo --demo
python -m unittest evaluation.test_multi_reference
```

Open `data/local/multi-reference/demo/report.html` in a browser. Each run writes an offline report and `summary.json` under a new run ID. Keep private runs there. The example uses invented lineages alpha and beta. Never register its scores as model results.

### Private inputs for MR4

Use the digest-checked C4 development file for the German passages, chapter assignments and Garber translation. This command has no test mode or reference path override for Garber. Omit `--second` for the one-reference check.

```bash
python -m evaluation.multi_reference MY-RUN \
    --baseline private/base.csv --candidate private/adapted.csv \
    --second private/independent.csv
```

- Both [C4 prediction CSVs](README.md#translation) must cover exactly the selected IDs, including failures as empty predictions.
- Supply the reviewed second translation as UTF-8 CSV with exactly `id,chapter,source_sha256,lineage,version,reference`. Use a CSV writer. The source hash is the lowercase SHA-256 hex digest of the **exact** UTF-8 bytes of the development row's `de` string, without trimming or appending a newline. Require one nonblank translation per selected ID. Each row repeats the same edition version and stable lowercase lineage ID (letters, digits, hyphens and underscores, beginning with a letter or digit). Reserve `garber` for the existing reference.
- MR1 and MR2 reviewers establish independence, permissions and alignment before export. A matching hash checks the declared source, and cannot establish how the English text was produced. Independent translators may use the same wording.
- The default is all 98 development IDs. For partial coverage, freeze a selection **before scoring** and add `--subset private/selection.json`. Its format is `{"name":"pilot","ids":[11,31,32]}` with invented IDs here. Supply a proper subset of distinct integer development IDs spanning at least two chapters. Prepare all three CSVs on exactly those IDs. Extra or missing rows fail. Record exclusion reasons separately. Keep the full Garber baseline for continuity.

### Interpret the comparison

Each row ranks only the supplied pair. The gap is candidate minus baseline. Use the same metric and an identical `ranking_key` for comparisons across runs. This key includes the dataset, sorted ID digest, panel digest, reference order and metric signatures. The panel includes source hashes, chapter assignments, reference texts and editions in canonical ID order. System digests cover the ordered IDs and prediction texts. Raw CSV order does not affect the results.

The primary row uses ascending lineage IDs. The reversed row changes only the order. The first-reference anchor for `change_from_first` is always Garber on the same IDs in a development run, even if its ID sorts last. The reversed row also reports `gap_change` relative to the primary row. The sensitivity flags describe point estimates, with absolute gaps up to 1e-10 treated as ties.

Read the chrF intervals separately. Every condition uses the same chapter draws. For a change in gap, subtract the two gaps within each draw before taking the percentiles. The JSON includes each leave-one-chapter-out estimate. chrF++ and BLEU are secondary point estimates. Check failure diagnostics separately using the existing C4 workflow. Review aggregate reports for private identifiers before sharing.

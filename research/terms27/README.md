# Meyer terminology diagnostics · 27 December 2026

[Plan](PLAN.md) · [input digests](inputs.sha256) · local-coordinator · exploratory, no held-out test data or new training. The seven linked summaries contain aggregate counts only.

We used 484 Meyer training passages and 98 development passages with Garber as the sole English reference. Four archived Meyer-01 outputs cover the same 98 IDs each (F1 Qwen and F3 OPUS before and after tuning). These are available paired outputs, not the latest QDUEL winner. English wording agreement cannot establish what a fencer should do. Multiple references and independent expert judgments remain outstanding.

## What was measured

- [06](../runs/CPU-06/summary.json) counts each German family once per passage. Of 426 occurrences, 325 have a matching reference cue. Tuned Qwen and OPUS also emit cues on 20 and 19 unmatched cases respectively. Check these for valid alternatives. Nested seed-42 budget counts measure exposure only. Intermediate per-ID outputs are required for TERM-ARCHIVE.
- [07](../runs/CPU-07/summary.json) computes corpus chrF on both sides after mapping he/him/his to they/them/their, removing cue words, or both. The residual gap includes other translator preferences. Mapping may erase number or role distinctions.
- [08](../runs/CPU-08/summary.json) selects training pairs with identical spelling and differing English cues. Recurring neighbors prioritize review. A cue elsewhere in a passage can mislead.
- [09](../runs/CPU-09/summary.json) aligns casefolded word sequences from N1 and N2 against original German, reverting family tokens in equal-length replacement blocks. Spans of unequal length remain untouched. Restoration counts measure edits, without a correctness label.
- [10](../runs/CPU-10/summary.json) ranks synthetic German edits against spelling controls by TF-IDF cosine distance. Rules share the generator's categories. Case controls can expand ß. Several edits share a passage, so observations are dependent.
- [11](../runs/CPU-11/summary.json) compares masked four-word neighborhoods on each side by cosine, requiring three supporting records per source. Only 31 earlier and 80 later records enter the exact-year split at 1500. Genre, transmission and date are confounded.
- [12](../runs/CPU-12/summary.json) compares paired P3 style and technical edits against the original English by sentence metrics and multiset F1 of indicator words plus double-weighted slots. Vocabulary overlaps the mutation design. Actor edits yield 75 ties and one undefined score. On 91 jointly scoreable IDs Qwen moves from .621 to .827 and OPUS from .404 to .790. Keep this score diagnostic only. Next validate actor and patient roles independently.

## Private reproduction

Use a fresh authorized data directory with the relative paths in the digest list. P3 controls come from 7c5168e, CPU-03 and CPU-05 artifacts from 595854c. The earlier packet inputs are needed for the interface. Missing inputs must be obtained privately. Do not publish sources, predictions, item-level outputs or completed answers.

From research/terms27 with NumPy 2.5.5, scikit-learn 1.7.2, sacrebleu 2.5.1 and Playwright with Chromium for the browser check, run

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=../../data/local
python3 -m unittest test_study
python3 study.py "$D" CPU-27-replay
for i in 06 07 08 09 10 11 12; do
  cmp "$D/CPU-27-replay/CPU-$i.json" "../runs/CPU-$i/summary.json" || exit 1
done
python3 packet.py "$D"
python3 browser_check.py "$D/CPU-27-replay/review.html"
```

Two CPU runs produced byte-identical summaries. Replay took about 19 CPU seconds with peak RSS 260668 KiB. No model regeneration or independent replication took place.

Open review.html locally. Complete each section independently, record uncertainty, and export JSON before closing. Browser storage can be temporary. Import into the same packet version. Keep one export per reviewer in private storage. Compare disagreements before adjudication. The 107 items combine 95 previous prompts and 12 new contrasts. Interface tests cover section sizes, navigation, answer export and restoration at 390 and 1280 pixels.

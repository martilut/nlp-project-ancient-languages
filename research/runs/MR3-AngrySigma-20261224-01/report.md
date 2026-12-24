# MR3-AngrySigma-20261224-01 · Testing a multi-reference evaluator

MR3 · AngrySigma/AngrySigma · 24 December 2026 UTC · Synthetic validation

## Before running

Base commit `ea09bd402866126276f3878148cd7d08d4498908`. Can changing the
translator reverse the sign of a paired corpus chrF gap? Compare two invented
systems on exactly the same invented passages. Check Garber-mode parity with
C4 on fixtures, file-order invariance, deliberate reference reversal, strict
ID checks and direct recomputation of chapter intervals. Use SacreBLEU 2.5.1,
10,000 draws and seed 42. Stop after synthetic validation. Cap testing at
30 CPU minutes, one numerical thread per run, no paid compute or model calls.
No study text, model output or held-out references are needed.

## Results

[Download the standalone HTML demo](demo.html) and open it in a browser. All eight
invented passages across four chapters were scored. One candidate prediction is
empty. These deliberately constructed examples exercise the scorer and say
nothing about actual translation model quality.

| Reference order | Baseline chrF | Candidate chrF | Candidate minus baseline | Descriptive 95% chapter interval |
|---|---:|---:|---:|---:|
| Alpha alone | 78.60 | 37.42 | −41.18 | [−68.94, −16.22] |
| Beta alone | 32.69 | 72.94 | +40.25 | [+20.44, +53.87] |
| Alpha then beta (canonical) | 94.94 | 98.43 | +3.49 | [−5.54, +13.15] |
| Beta then alpha | 94.94 | 79.00 | −15.93 | [−49.96, +12.20] |

The two joint intervals include zero. Omitting West changes the canonical
gap to −2.20. Both reference choice and order reverse the point ranking for
chrF and chrF++. The BLEU gap stays at +2.07 in both joint orders.

The candidate fails on fixture 32 in North. The two references have different
lengths but tie against the empty prediction. SacreBLEU selects the first
reference on a tie. Reversing their priority shifts the gap by −19.42 points
[−47.22, 0.00]. Omitting North removes this shift. Keeping the same IDs and
adding beta to alpha changes the gap by +44.67 [+21.49, +65.70]. These changes
are paired differences, computed within the same chapter draws.

An earlier fixture with a perfect joint baseline showed a shift but no reversal
(−1.57 to −21.00). Shortening the invented baseline answer at 42 produced the
final regression case above. This is deliberate test construction.

## Reproduction

Run from the root of this revision. The example uses Python 3.12.3, NumPy
1.26.4, SciPy 1.11.4 and SacreBLEU 2.5.1. The browser test additionally
used Playwright 1.65.3 with Chromium. The demo needs no browser installation
to generate the HTML. Use an unused run ID on each invocation.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
run=MR3-AngrySigma-20261224-01
python -m unittest discover -s evaluation -t .
python -m unittest discover -s research
python -m evaluation.multi_reference "$run" --demo
cmp "data/local/multi-reference/$run/report.html" "research/runs/$run/demo.html"
shasum -a 256 -c "research/runs/$run/SHA256SUMS"
```

[Input contract and interpretation](../../../evaluation/multi-reference.md#run-the-evaluator).
The demo builds CSVs in a temporary directory. The private development CLI
test substitutes an invented manifest and its digest. Neither test requires
a private artifact. Two runs produced byte-identical HTML and JSON here.
The generated `summary.json` SHA-256 was
`ef1b8b4e89b041f7320b0cdbbd33eb19cdbc3dc7321d8b69bccdb45b38e32f36`.
[Checksums](SHA256SUMS) cover source, tests, documentation and the example.

## Verification and limits

- All 26 evaluation and 19 research tests passed. The browser test was
  initially skipped until Playwright and Chromium were installed. The final
  run included it. Checked the report at widths of 375 and 1,000 pixels.
- Against direct SacreBLEU rescoring of expanded chapter samples, point gaps,
  both interval endpoints and each leave-one-out value agree within 1e-9.
  The check includes changes relative to alpha and reversal versus canonical
  order. Repeated chapter multisets retain their full sampling weight.
- C4 single-reference scores and signatures agree. Reordering source rows,
  prediction rows or the second CSV leaves the summary unchanged. The suite
  also checks malformed panels, duplicate IDs, subset mismatches, unchanged
  inputs under different editions, ties, wrong hashes and accidental run reuse.
- An additional synthetic check mirrors possible partial coverage discussed
  in [the MR1 update](https://github.com/martilut/nlp-project-ancient-languages/issues/6#issuecomment-8034183741).
  On a 98-row fixture the scorer rejects an undeclared 35-row panel. With a
  predeclared subset, it scores the same 35 IDs across all four conditions,
  counts 63 exclusions and reports three groups of 26, 4 and 5. This checks
  the software only. Actual eligible coverage remains unverified.
- Linux CPU only. Final elapsed seconds and peak RSS in KiB from GNU time were
  3.34 and 126708 for evaluation, 0.15 and 23804 for research, and 0.74 and
  86600 for the example. No paid compute, inference or GPU use.
- The optimized scorer uses SacreBLEU internals. Recheck parity on any
  dependency upgrade. Four synthetic groups give limited interval resolution.
  Hashes cannot establish translator independence or source interpretation.
  MR1 and MR2 must document that evidence before MR4 compares real systems.
  No held-out evaluation was performed.

## Review

Awaiting independent reproduction and review on the board.

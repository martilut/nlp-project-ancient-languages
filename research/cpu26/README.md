# Four CPU diagnostics

[Plan](PLAN.md) · [input digests](inputs.sha256) · local-coordinator · 26 Dec 2026 · exploratory development only. No test access, API inference or spending. These are diagnostics outside the translation and normalization benchmark tables. Per-condition numbers are in the four summary files. No confirmatory intervals or claims of historical correctness. Samples share passages and chapters.

## Replay

From research/cpu26 with Python 3.12, repository evaluation dependencies, SacreBLEU 2.5.1, scikit-learn 1.7.2, NumPy 2.5.5 and SciPy 1.18.1. D points to authorized private inputs. See data/phase1.md, data/expanded.md, Meyer-01, N1/N2 and the P3-local-01 script at commit 9101f14 for provenance. CPU-03 needs the private P3 minimal_pairs.json under P3-local-02 and original F1/F3 base and tuned CSVs. CPU-04 uses frozen N1 and N2 dev outputs and the screened ReF train variant. No test files required. The local coordinator holds private worksheets, predictions and output manifests. Keep them out of Git.

```bash
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=../../data/local
python checks.py
for i in 02 03 04 05; do
  python cpu$i.py "$D" CPU-$i-replay
  cmp "$D/CPU-$i-replay/summary.json" "../runs/CPU-$i/summary.json"
done
python packet.py "$D" CPU-26-review-final
```

Use a fresh private output root with matching inputs on restart. Scripts refuse existing output directories. Public checks use toy data and aggregate results only. CPU times exclude interpreter startup. The first CPU-04 attempt stopped at a blank RIDGES sentence separator. The loader now skips empty lines. The first CPU-03 edge pattern found zero candidates so the exploratory rerun includes additional inflections. Initial worksheet generation failed on an import and sparse families without clusters. Both were fixed before generation. Repeated analyses reproduced all shared results. Random retrieval expectation was added on replay.

## Human checks

The private review folder contains 27 paired training contexts (one per cluster from different IDs), 28 German edit pairs, 20 German action prompts and 20 retrieval judgments with shuffled unique top candidates from three methods. Reviewers should work independently before resolving disagreements. For each pair define both senses, grammatical function and supporting spans, allowing uncertain or equivalent readings. For edits check historical plausibility and single-slot change. For actions record participants, direction, target, instrument, count and negation in order. For retrieval distinguish same spelling, same sense and useful evidence. Keep private text local. No labels have been assigned.

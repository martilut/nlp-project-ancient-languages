# Combining the December 26 development studies

These checks used main `3b654b2` and the six submitted revisions below. They describe a rehearsal. Every PR still needs its own review. Check the current heads before applying these counts.

| PR | Revision | Integration checks |
|---|---|---|
| #28 | `9101f14` | Keep P3's finding and regenerate the report index alongside #31. Distinguish lexical overlap from human action assessment. |
| #29 | `c1a694e` | Preserve the versioned CSS link. The board passed list and tree layout checks at 320, 375, 390, 720, 721 and 1280 pixels on snapshot data. |
| #30 | `595854c` | Retain four CPU studies and all four findings alongside #28. Keep the CPU-03 lexical proxy separate from expert judgments. |
| #31 | `14a5335` | Preserve both P5 reports, including the three secondary pilot records. Verify the screened 189-document pool. |
| #32 | `d449de0` | Keep both failed H7 records. Its translation helper is shared with #33. |
| #33 | `06ce9d0` | Preserve the pinned README for the English proxy. An improvement in token count alone cannot show retention. |

## Protect outputs before running P5, H7 or H3

Use a fresh owner-only checkout per run with `umask 077`. Their paths depend on the working directory. Start at the repository root. Check that the first command returns no tracked files and that the second lists every supplied path.

```bash
git ls-files -- private model data/local
git check-ignore --no-index private/metrics.json private/base.csv model/config.json data/local/continued.json
```

If either check fails, stop and resolve the discrepancy. Before staging model files, create a fresh root output directory with `mkdir -m 700 private`. If it already exists, use a separate checkout. Keep logs there. P5 can resume a named checkpoint and the other runners can reuse existing output folders. Verify checkpoint provenance before a deliberate resume. All can overwrite metrics. Git ignore patterns do not protect force-added files, tracked files or paths outside this layout.

## Preserve every observation

The dry combination of these six heads retained **58 experiment records, 29 indexed reports and 27 findings** before the new December 26 follow-ups. The same totals and contents were recovered under all 720 input orderings with the changes applied in numeric PR order. This checks the metadata combination. Ordinary Git merges can still conflict.

1. Union experiments by unique ID. Preserve distinct runs even when model and report links match. Treat a repeated ID with different content as a conflict. The combined fixture had 48 reported, six verified, one partial and three failed rows.
2. Keep each distinct finding. Check the evidence links for both P5 runs, H7 and H3. Verify that every new link points to its own report. Nine older findings predate the links.
3. At these revisions the two copies of `translation/h7.py` have the same digest, `1d4bb5d73e49a981f3af9eb1fa009989402fd9abc4bfa41de3715bf565eb8eff`. Keep one after verifying equality. The H3 README input digest is `17e3ddd2dfeba2b89efda5619b775dc3d47157ff44efa74de3e8b4f351071a2e`.
4. Regenerate the report index from the integrated tree with `python3 research/registry.py --write`, check it again without the flag, then inspect the diff. Recheck the board with the actual experiment list. Secondary, failed and partial rows belong in the registry and stay out of primary rankings.

# H5 · Separating spelling from token boundaries on Meyer

Exploratory tokenization study · 26 December 2026 · main 3b654b2 · 98 frozen German dev passages, 11,721 letter runs. All five byte BPE models round-tripped every passage. No English scoring or test access. Independent review pending.

**The ASCII training layer reduced fragmentation substantially. Linguistic UTF boundaries by themselves offered little evidence of a benefit.** The ASCII and linguistic UTF inputs have identical annotation counts but differ in representation for 992,946 source token groups. Only training data changed. Every evaluation used the same original UTF text.

| Training input | Meyer tokens | Pieces per word | Split % | Difference from diplomatic in percentage points [95%] |
|---|---:|---:|---:|---:|
| Diplomatic UTF | 19,777 | 1.532 | 34.468 | reference |
| Linguistic UTF | 19,933 | 1.547 | 34.784 | +0.316 [0.105, 0.479] |
| Linguistic ASCII | 17,605 | 1.349 | 24.273 | −10.195 [−11.714, −9.300] |
| Document mixture | 19,869 | 1.541 | 34.468 | 0.000 [−0.137, 0.106] |
| Boundary union | 19,935 | 1.547 | 34.630 | +0.162 [0.110, 0.260] |

Chapter intervals use 10,000 paired draws of seven chapters (seed 42), recomputing the pooled word rate. An isolated word is a maximal letter run with attached combining marks, encoded with one leading space. Whole-passage token counts use the input unchanged. The separate isolated punctuation diagnostic returned 1,705 pieces under every condition.

## Why the distinction matters

[ReF v1.0.2 and project provenance](../../../data/expanded.md) · 189 screened Halle and Bochum documents, 3,212,354 diplomatic units. Exclude F310 and alternate Potsdam layers. Of 3,101,257 enclosing XML tokens, 2,712,203 retained strings and boundaries. Where concatenated strings agreed, 249,671 split, 51,463 joined and 6,159 had both boundary operations. 219,688 splits touched Unicode punctuation, leaving 29,983 without punctuation. Only 579 joins touched punctuation. A punctuation-bearing token may also include letters. Another 80,937 groups changed content and 824 lacked a side. These are separate categories.

The union model uses both sets of boundaries whenever concatenated characters agree and otherwise keeps diplomatic forms. This inserts spaces as a boundary constraint during training. It cannot merge through those spaces. It does not impose gold annotations on unseen input. The mixture selects one layer per document by the parity of the first SHA-256 byte of 42 followed by a colon and the document ID, yielding 94 linguistic and 95 diplomatic documents. Equal document coverage and vocabulary do not equalize byte exposure. Layer-specific orthography, segmentation and chunk edges can interact. This experiment measures compression only. Translation benefit, faithfulness and generalization require a separate controlled trial.

## Reproduce

Use the project's verified archive and dev JSONL in private storage. Python 3.12, tokenizers 0.22.2 and NumPy 2.3.5. Run from this directory. Use a fresh cache. Keep all intermediate texts and tokenizers private under the original source terms.

```bash
python layers.py "$REF_TAR" "$CACHE"
RAYON_NUM_THREADS=5 python benchmark.py "$CACHE" "$MEYER_DEV"
python test_layers.py
```

Train once per layer on sorted documents in 512-unit chunks, ByteLevel pretokenization without added prefix space, all byte symbols, minimum frequency 2 and a 16,000-token cap. Stop on round-trip or manifest failure. The [aggregate file](results.json) includes model digests, chapter sufficient statistics and measured timing. Extraction took 105 seconds and all five fits with evaluation took 45 seconds on CPU. No GPU or new spend.

Board conditions: study

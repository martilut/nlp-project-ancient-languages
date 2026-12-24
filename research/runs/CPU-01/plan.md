# CPU-01 · 24 December 2026 · local-coordinator · exploratory

Base ea09bd4. Six coordinated tasks, no paid compute, at most 30 CPU minutes per experiment, no test reads. Keep artifacts under ignored data/local. MR1 checks witness, lineage and usable English access. A3 and C2 check comparable published metrics and reproduce original development scoring before record claims.

- N3. Fix N1 data, six epochs, seed 42, alignment and optimizer. Replace convolution by a bidirectional character LSTM. Compare dictionary plus model word accuracy to dictionary and N1 on all RIDGES dev, including unseen types, CER and Meyer term edits. No checkpoint selection.
- H2. For both existing direct systems use 98 dev IDs. Test Spearman correlation of split percentage with 100 minus sentence chrF. Residualize ranks on length, unseen fraction and weapon indicators. Check chapter omission and paired chapter bootstrap. Positive direction hypothesized.
- B4. Retrieve from 484 training sources for all 98 dev queries. Compare BM25, character TF-IDF, equal rank fusion and a local term-context bonus. Use English-reference chrF of top retrieved passage as a lexical proxy, report top-three scores and overlap sensitivity. English never used for retrieval. This does not measure downstream translation.

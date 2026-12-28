# LIMITS offline replication

Use an authorized private directory with the frozen Meyer training and development split. The task owner holds the restricted records. Keep English development references for scoring after the predictions are sealed. The 484 training IDs and 98 development IDs are disjoint. No exclusions. Digests use SHA256 over exact files. The order digest hashes the UTF-8 bytes of Python default JSON encoding of the ordered development ID list. The [manifest](identity.json) records the source snapshot, driver and data locks, model revisions and control predictions. The historical models and task source sets remain under their original licensing terms.

Use the German field only for packing. Iterate over units split by the regular expression `(?<=[.!?])\s+` after stripping the ends. Append to the previous unit with one space when the new length is at most 160 whitespace words. Recheck whitespace-word identity against the original. Within each length band sort by SHA256 of Python default JSON encoding of the two-element list containing the lowercase task name and the integer source ID. Take the first four. Check the packed input and sample digests with the owner before decoding.

Reuse the four whole controls and CPU packed OPUS fit. Use the stock OPUS and NLLB snapshots and the archived F2 rank-16 adapter with scale parameter 32 and dropout 0.05. The F2 fit used seed 42, AdamW at 1e-4, gradient clipping at one and all 484 training rows once. Retain the H4 OPUS fit with seed 42 and full AdamW at 1e-5. Direct pretrained controls used the same tokenizers as their respective fits. For German NLLB use deu_Latn and forced eng_Latn, extend the positional table to 2052 entries preserving its prefix, set max positions to 2048. Extend Marian sine positions to 2048. Use seed 42, FP32 evaluation, one beam, max_new_tokens 896 per segment. Keep generated length before special-token removal, any length at 896 triggers a cap. Join independently decoded segments with one space. Stop once all three fresh conditions finish. The CPU cache has its own checksum. The [screen counts](screens.json) report changes in simple lexical sets. The three-decode estimate was 20 H100 minutes. CPU inference took 477.56 seconds on the adapted reference arm.

The reader sample is frozen by German ID and length. Keep all four blinded model pairs for each selected source, including identity checks. Annotate each action, missing clause, repeated span and clipping decision independently, then adjudicate with the key holder.

Use an approved single H100, FP32 and offline local files only. The December 28 infrastructure change stages the same pinned weights in their original binary format, verifies tokenizer and position contracts, and projects development to German and ID. Filter auxiliary data to the frozen rows before allocation. Frozen controls come from separate archived environments. A shared private worker had a 3,500-second hard deadline with 3,000 seconds for its condition loops. Zero retries. Pin Transformers 4.57.6, torch 2.14.0 with CUDA 13.0, SentencePiece 0.2.3, tokenizers 0.22.2 and PEFT 0.18.0. See [times](runtime.json). The job stopped after the planned conditions. A local scoring import and validation bookkeeping were corrected during analysis. All model calls finished on their first attempts.

## Verify the archived scores offline

Use Python 3.11 or later with NumPy and SacreBLEU 2.5.1. From this report directory run the following with a private folder argument that contains meyer-dev.jsonl and the original prediction files named by condition. Packed systems use the suffix .jsonl and the other conditions use .csv. Copy each artifact byte-for-byte, renaming by the keys of prediction_files. The operator can supply these locally to an authorized reviewer.

```sh
sha256sum -c SHA256SUMS
python3 -B verify_scores.py "$APPROVED_DEV_BUNDLE"
```

The [verifier](verify_scores.py) checks hashes, unique ordered joins, empty and capped counts, corpus metrics, all full-panel contrast signs, chapter intervals and chapter deletions. Development scoring uses the original references with one scoring unit per passage. Shared chapter weights preserve pairing. The interval excludes training and reader variability. Timing and human review require separate evidence. Material for reader review stays private.

[Return to report](report.md)

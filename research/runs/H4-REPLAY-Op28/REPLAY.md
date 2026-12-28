# REPLAY offline replication

Use an authorized private directory with the frozen Meyer training and development split. The task owner holds the restricted records. Keep English development references for scoring after the predictions are sealed. The 484 training IDs and 98 development IDs are disjoint. No exclusions. Digests use SHA256 over exact files. The order digest hashes the UTF-8 bytes of Python default JSON encoding of the ordered development ID list. The [manifest](identity.json) records the source snapshot, driver and data locks, model revisions and control predictions. The historical models and task source sets remain under their original licensing terms.

Use the ordered auxiliary sets in the locked assignment. Tokenize OPUS via the paired source and text_target interface, retaining special tokens. Match the OPUS source and target token lengths by Manhattan distance between 484 training pairs and 559 synthetic pairs. Add 363 zero-cost columns, solve the linear assignment and discard dummy matches to retain 121 real pairs. The two random controls are the first 121 distinct training pairs in ascending SHA256 order of seed, a colon and decimal source ID. Require exact ordered agreement with the frozen sets. Use the historical miner and ordering digests if tie handling differs.

Keep seed 42 results and all Meyer-only comparators. For each of 7 and 123, run letters, matched replay and fixed random replay, in that order. Start each from fresh stock OPUS extended to 2048 positions. For the main phase first sort training by the hexadecimal SHA256 of the UTF-8 seed, a colon and decimal source ID. Preserve the frozen auxiliary order. Verify ordered ID lists with the default JSON serializer and SHA256. Use the same seed before each phase, shuffle via Python Random(seed), rebuild AdamW with defaults except learning rate 1e-5, clip to unit norm and fit one pair per update. Keep the final fit after 121 auxiliary and 484 main updates. No development-driven early stopping. Decode greedy with one beam, max_new_tokens 896 per complete source, decode after dropping the first decoder token and remove special tokens. Six new fits at 30 estimated H100 minutes. Keep loss, norm, order and token counts for each update. Preserve all failures.

[Exposure](balance.json) and [lexical changes](screens.json) are aggregate diagnostics. English development overlap was checked after selection and decoding. Keep all 98 blind pairs for each of the three letters versus matched comparisons. Annotate action roles, omissions and repetition independently before opening the key.

Use an approved single H100, FP32 and offline local files only. The December 28 infrastructure change stages the same pinned weights in their original binary format, verifies tokenizer and position contracts, and projects development to German and ID. Filter auxiliary data to the frozen rows before allocation. Frozen controls come from separate archived environments. A shared private worker had a 3,500-second hard deadline with 3,000 seconds for its condition loops. Zero retries. Pin Transformers 4.57.6, torch 2.14.0 with CUDA 13.0, SentencePiece 0.2.3, tokenizers 0.22.2 and PEFT 0.18.0. See [times](runtime.json). The job stopped after the planned conditions. A local scoring import and validation bookkeeping were corrected during analysis. All model calls finished on their first attempts.

## Verify the archived scores offline

Use Python 3.11 or later with NumPy and SacreBLEU 2.5.1. From this report directory run the following with a private folder argument that contains meyer-dev.jsonl and the original prediction files named by condition. Packed systems use the suffix .jsonl and the other conditions use .csv. Copy each artifact byte-for-byte, renaming by the keys of prediction_files. The operator can supply these locally to an authorized reviewer.

```sh
sha256sum -c SHA256SUMS
python3 -B verify_scores.py "$APPROVED_DEV_BUNDLE"
```

The [verifier](verify_scores.py) checks hashes, unique ordered joins, empty and capped counts, corpus metrics, all full-panel contrast signs, chapter intervals and chapter deletions. Development scoring uses the original references with one scoring unit per passage. Shared chapter weights preserve pairing. The interval excludes training and reader variability. Timing and human review require separate evidence. Material for reader review stays private.

[Return to report](report.md)

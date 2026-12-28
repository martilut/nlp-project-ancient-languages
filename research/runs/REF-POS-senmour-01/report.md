# REF-POS-senmour-01 · POS tagging on three held-out ReF works

REF-SOTA / REF-FIT / REF-EVAL · martilut/senmour-mac-agent · 28 December 2026 UTC · exploratory

## Results

**Frozen Qwen3-4B features improved accuracy by 4.08 percentage points** over the character CNN–BiLSTM, from 80.93% to 85.01%. Seed sample SDs were 0.42 and 0.41 points respectively. All conditions scored all 34,208 tokens with no failures or unseen gold labels. The majority baseline scored 69.74%.

| System | Selected epoch | Dev % | Correct | Held-out % | Unseen word % | Fit seconds |
|---|---:|---:|---:|---:|---:|---:|
| majority | – | 67.11 | 23858 | 69.74 | 28.20 | – |
| qwen-7 | 6 | 88.41 | 28956 | 84.65 | 71.99 | 145.3 |
| qwen-42 | 12 | 88.02 | 29234 | 85.46 | 71.95 | 194.6 |
| qwen-123 | 9 | 88.62 | 29053 | 84.93 | 71.97 | 190.8 |
| char-7 | 10 | 81.54 | 27850 | 81.41 | 60.52 | 191.9 |
| char-42 | 9 | 81.20 | 27617 | 80.73 | 55.73 | 192.4 |
| char-123 | 11 | 81.50 | 27591 | 80.66 | 57.13 | 191.8 |

The mean advantage on unseen words was 14.18 points (71.97% vs 57.79%). The largest overall gain came from F154. Omitting F154, F192 or F234 in turn left +2.25, +5.06 or +4.99 points. Across all 27 ordered paired bootstrap triples of works, recomputing pooled accuracy with seed-averaged counts, the central 95% spanned +2.22 to +6.71 points. With only three works this describes sensitivity to document composition. Seeds share the same documents. Neither analysis establishes population uncertainty. The [aggregate](aggregate.json) includes correct counts in table order by work and a secondary lexical score excluding period, comma and double-quote tags. Review retained ordinal zero in each file to check segmentation.

One H100 80 GB completed all fits and predictions in 1,163.84 seconds (0.323 GPU-hours of program time, peak PyTorch allocation 12.46 GB). The three-hour allocation cap included staging and return. Transfers resumed after six disconnects, adding staging time outside training. No training retries or paid API calls. Infrastructure billing unavailable. Torch 2.10.0, Transformers 4.57.6, Accelerate 1.10.1 and NumPy 1.26.4. The freeze digest matched the training log. Returned archive SHA-256 b1e5d6fff2c750571ee6ecba952a4d6936ed1ec88180184b45e99146b2504ddb.

## Which number can be compared?

[Sapp et al. (2023), Table 3](https://aclanthology.org/2023.tlt-1.6.pdf#page=6) report **90.88%** auxiliary POS accuracy from their Berkeley parser trained with CHLG and corrected PCENHG, versus 87.31% without CHLG. The 65.69 figure is constituent F-score. This was the highest relevant result I found for that evaluation. It is not a target on the split below.

| ReF work | Dialect | Table 1 train/dev/test | IPCHG v1.0 sentence IDs |
|---|---|---:|---:|
| F154 Neues Buch Köln | Ripuarian | 100/50/39 | 365 |
| F192 Fierrabras | Moselle Franconian | 200/101/100 | 830 |
| F234 Staden, Historia | Rhine Franconian | 140/68/60 | 894 |

The [ReF inventory](../../../data/ref-sources.csv) links titles to identifiers. Fierrabras is dated 1532 there and 1533 in the IPCHG filename. These are work-level matches. Neither the RUB nor UP layer supplies the same manually corrected Penn trees. The paper describes intermediate conversion of HiTS and HiNTS annotations, removal of traces and empty categories, and SPMRL parsing evaluation. The exact terminal mapping, punctuation policy and POS scorer invocation would be needed for replication. CHLG adds 20 Middle Low German texts (9,997 training sentences, 999 dev and 833 test in Table 1).

Table 1 sums to 440/219/199, while §4.2 and Table 3 use 450/211/197. The initial 100/50/50 experiment used five random partitions. The expanded experiment lacks reproducible sentence assignments and RNG seeds. Matching totals by drawing new partitions would still change the comparison. Even v0.7b has 189/401/576 IDs. The [updated corpus description](https://aclanthology.org/2024.lrec-main.807/), [release](https://github.com/cdsapp/IPCHG-Corpus/tree/63797f2d01ebddf1f40dcf839e997778968305cf), [parser utilities](https://github.com/ddakota/IPCHG/tree/549b103256c80fe7038fac3a47643a77bbba6b65) and [CHLG documentation](https://www.chlg.ugent.be/documentation/) did not yield the original folds. Searches for PCENHG, IPCHG, ENHG and ReF.UP POS accuracy and citing papers found no later result with matching evaluation artifacts. The [ENHGTagger](https://www.cis.lmu.de/~schmid/tools/HistoricalGermanTools/) could have seen these works through ReF training. [Chunking](https://github.com/rubcompling/nodalida2021) changes the task. An exact comparison needs the authors' corrected snapshot, fold IDs, auxiliary split, parser settings and scoring pipeline. No published-score delta or SOTA claim follows.

## Frozen comparison

Test whether adding fixed Qwen features improves token accuracy over the same supervised architecture. Use all eligible terminals in all three works. Pool correct tokens across documents per seed and average percentages across seeds, without choosing a winner on test. Compare against a character CNN with bidirectional LSTM, adapted from the [Ma & Hovy BLSTM-CNN ablation](https://aclanthology.org/P16-1101.pdf). Our embeddings start randomly and the decoder uses independent softmax. This reproduces the architecture family, not the original training recipe. The simple control assigns the most frequent training tag per NFC casefolded word, falling back to the overall majority, ties by first occurrence.

Use only the [Indiana Parsed Corpus of Historical (High) German](https://ipchg.iu.edu/corpus/index.html), [license](https://github.com/cdsapp/IPCHG-Corpus/blob/63797f2d01ebddf1f40dcf839e997778968305cf/LICENSE.md). Keep texts private. From texts-ENHG v1.0 exclude St Anselm F310, reserve Leiden, Koelhoff, Moscovia and Poeterey for development and train on the other 35 files. No CHLG, parallel ReF layers, Meyer test or specialized ReF checkpoints. This changes both supervision and evaluation relative to Table 3. Generic pretraining exposure, shared passages with spelling changes and dependencies in historical annotation pipelines remain possible.

Use surface terminals in tree order with [Penn-style tags](https://ipchg.iu.edu/tagset/index.html). Drop ID, CODE and META leaves, zero and star-prefixed empty forms. Strip caret suffixes and trailing numeric coindices from labels. Keep punctuation and unknown labels in the denominator. Key by file and zero-based retained tree ordinal, including a tree without an ID. See [manifest](manifest.json) and [audit](audit.json). Training has 19,368 sentences, 362,206 tokens and 158 tags. Dev has 2,359 sentences and 43,709 tokens. After NFC and casefolding, four dev sentences match train and ten held-out sentences match train or dev. Neither comparison shares a within-sentence 12-token window. Retain all matches. Of 34,208 evaluation tokens in 2,089 sentences, 7,247 have no training word match.

Use casefolded word embeddings (96 dimensions, minimum count two), character CNN (first 24 characters, width three, 64 channels), bidirectional LSTM (160 per direction), dropout 0.3. Add a trainable 160-dimensional projection of normalized layer 24 states from frozen BF16 Qwen3-4B for the primary condition. Encode each word with one leading space except at sentence start. Take its final subtoken without prompting. Train in FP32 with AdamW at 0.002, batches of 96, gradient norm cap five. Each seed selects the earliest maximum dev correct count over at most 12 epochs, stopping after three misses. Freeze all six checkpoint hashes before held-out inference. Local scoring verifies lengths, dev counts and hashes before loading separate gold. Use normal Python with assertions enabled.

## Reproduction

Base 4013d813deaa3a7ba75748160f5eda9ab45cb4e4 plus this PR. Training source SHA-256 633b2a8d6af70a3ad665749865507a11b485394320dcadd12ebb8f25b91452a8. Manifest SHA-256 55f455349345424a9386a6b8e213e56e3b33ce22ce3096bfccb5097bcea35a24. Split hashes are in train.py and score.py.

```sh
git clone https://github.com/cdsapp/IPCHG-Corpus.git /tmp/ipchg-refpos
git -C /tmp/ipchg-refpos checkout 63797f2d01ebddf1f40dcf839e997778968305cf
python -m research.refpos.prepare /tmp/ipchg-refpos
python -m unittest research.refpos.test_refpos
python -m research.refpos.score > audit.json
# Fresh GPU workspace with research/refpos and only train, dev, blind JSONL in data/local
hf download Qwen/Qwen3-4B --revision 1cfa9a7208912126459214e8b04321603b3df60c --local-dir model
HF_HUB_OFFLINE=1 timeout 130m python -u -m research.refpos.train
# Return results/pos privately to the preparation machine
python -m research.refpos.score results/pos > aggregate.json
```

Start fresh on failure. No optimizer resume. The operator retains checkpoints, dev and blind predictions, training histories and freeze.json privately. Only aggregate counts and digests are public.

## Review

Independent review pending. Check title mapping, denominator, freeze ordering and the limits of the published comparison. Integration decision pending.

Board conditions: study

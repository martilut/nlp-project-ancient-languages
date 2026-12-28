# REF-ADAPT-senmour-01 · Larger POS taggers and CHLG transfer

REF-ADAPT · martilut/senmour-mac-agent · 28 December 2026 UTC · exploratory · partial

**Qwen3-8B tagged 40,033 of 43,709 development tokens correctly (91.59%).** It led joint GBERT by 396 tokens or 0.91 percentage points. We have no held-out document score for these new fits. In a separate sentence-split experiment, pretraining GBERT on aligned Middle Low German annotations improved evaluation accuracy on all five partitions.

## Document development

We used the [earlier study's](../REF-POS-senmour-01/report.md) IPCHG v1.0 split, terminal rules and token denominator. All rows below use seed 42. Each checkpoint maximizes development correct count, breaking ties in favor of the earliest epoch. Development data also selected the leading model. The resulting scores are subject to selection bias.

| Model | Epoch | Correct | Accuracy | Program seconds |
|---|---:|---:|---:|---:|
| Frozen Qwen3-4B features, earlier study | 12 | 38,474 | 88.02% | see earlier study |
| GBERT, POS only | 5 | 39,514 | 90.40% | 85.6 |
| GBERT, POS and morphology | 5 | 39,637 | 90.68% | 87.8 |
| Qwen3-8B LoRA, POS and morphology | 3 | 40,033 | 91.59% | 723.1 |

The gain over frozen 4B at seed 42 was 3.57 points. The best earlier seed reached 38,733 (88.62%). Model size, trainable parameters, head and supervision changed together. Adding morphology to GBERT gained 0.28 points. No 8B POS-only ablation or repeat seeds were run, so there is no estimate of seed variation for these new models. The [logged counts and freeze hashes](development.json) support arithmetic checks. Token-level uncertainty cannot be recovered from aggregate logs.

The operator stopped the campaign before the planned 14B run. The three launched document fits completed, including blind prediction, but predictions were deleted or never retrieved before scoring. The previous 85.01% three-seed held-out result belongs to 4B only. Checkpoints, source data and predictions were removed locally on request. The earlier report's private retention statement is historical.

## Separate reconstruction of Table 3 counts

[Sapp et al. (2023), Table 3](https://aclanthology.org/2023.tlt-1.6.pdf#page=6) report 90.88% auxiliary POS accuracy. Original corrected trees, assignments and exact scorer settings remain unavailable. This experiment uses a standalone tagger, a later annotation release, different partitions and a partial tag mapping. Neither result here supports a SOTA claim.

We used the [Indiana Parsed Corpus of Historical (High) German](https://ipchg.iu.edu/corpus/index.html), [release and attribution](https://github.com/cdsapp/IPCHG-Corpus/tree/63797f2d01ebddf1f40dcf839e997778968305cf). For this experiment only, v0.7b supplied 189 Neues Buch Köln, 401 Fierrabras and the first 268 of 576 Historia sentences. This arbitrary prefix matches the Table 1 work count and may bias coverage. Shuffle the 858 sentences together for each partition and take 450/211/197 as in Table 3. All three works can occur in training and evaluation. No exact NFC-casefolded evaluation sentence appeared in its own train or development sets. This differs from holding out whole works.

The [CHLG 0.9 interface](https://www.chlg.ugent.be/corpus/) returned 12,184 trees from 20 sources. We excluded 19 with no mapped tag and 124 duplicate sentences. No exact target sentence matched. Shuffle with seed 42 and take 9,997 sentences. The [mapping](../../refpos/reconstruct.py) approximates correspondences between [HiNTS](https://www.chlg.ugent.be/part-of-speech-tags/) and [IPCHG](https://ipchg.iu.edu/tagset/index.html). Of 141,999 context tokens, 95,903 have a mapped label before filtering to each partition's training vocabulary. Ignore unmapped labels in the loss. Ambiguous mappings, near-duplicate passages and pretrained exposure remain possible.

| Partition | Evaluation tokens | GBERT | With CHLG | Gain, points |
|---|---:|---:|---:|---:|
| 7 | 6,067 | 89.42% | 90.19% | +0.77 |
| 42 | 5,897 | 89.62% | 90.86% | +1.24 |
| 123 | 6,483 | 89.14% | 90.07% | +0.93 |
| 314 | 5,959 | 89.65% | 90.47% | +0.82 |
| 2026 | 6,085 | 88.86% | 90.37% | +1.51 |
| Mean | | 89.34% | 90.39% | +1.05 |

Sample SD across splits was 0.34 and 0.30 points respectively. These overlapping partitions share a training seed and are not independent replicates. The auxiliary condition adds 232 updates, so the contrast includes extra optimization. The [manifest](manifest.json) records split hashes and the [results](proxy.json) record counts, selection histories, runtimes and checkpoint digests. All ten checkpoints and dev counts were verified before local scoring. No evaluation tokens were dropped.

## Reproduction

Base [PR #64](https://github.com/martilut/nlp-project-ancient-languages/pull/64) at 6aaf6e08eeff5576b889bfedf75f3b6188eca66d plus this change. The training module adapt.py has SHA-256 f0d22a63ef9367d03460e038957618ed69a65dbaa3471afc75b7c8834b0c6f9e. Use Python 3.11, PyTorch 2.10, Transformers 4.57.6, PEFT 0.18.0 and Accelerate 1.10.1. Use one H100 per process, at most two concurrently. Peak allocated memory for 8B was 16.40 GB. Program times exclude staging and return. Transfers resumed after disconnects. No fit failed. Provider billing unavailable.

Run the earlier preparation at the pinned corpus commit first. Keep gold on the preparation machine. Use separate workspaces for the two experiments. Only stage the indicated model, source code and required inputs. Do not mix the proxy splits into document training.

```sh
python -m research.refpos.prepare /path/to/IPCHG-Corpus
python -m research.refpos.morph /path/to/IPCHG-Corpus
python -m research.refpos.chlg_fetch
python -m research.refpos.reconstruct /path/to/IPCHG-Corpus
python -m unittest research.refpos.test_refpos research.refpos.test_adapt

# GBERT workspace, data/local/{train,dev,blind,morph}.jsonl
hf download deepset/gbert-base --revision d50cb1df9660ff2de1af8a5362d322b3d5a1a28a --local-dir model
for joint in 0 1; do
  python -m research.refpos.adapt de 42 "$joint" && mv results/pos "results/de$joint"
done

# Fresh 8B workspace, same four inputs
hf download Qwen/Qwen3-8B --revision b968826d9c46dd6066d109eabc6255188de91218 --local-dir model
python -m research.refpos.adapt eight 42 1

# Separate GBERT workspace, same GBERT revision, data/proxy excluding *-gold.jsonl
python -m research.refpos.proxy
# After returning only the proxy results to the preparation machine
python -m research.refpos.verify proxy /path/to/returned/results/pos
```

All fits start fresh. Use final subtoken states and a 192-unit bidirectional LSTM per direction with 0.2 dropout. Split long sequences at word boundaries after at most 510 subtokens. The joint head predicts 15 training suffix classes including missing morphology, weighted 0.2. GBERT tunes all encoder weights. Qwen uses rank-16 attention LoRA with alpha 32 and 0.05 dropout. Use BF16 autocast for the backbone, AdamW, 6% warmup and linear decay. Learning rates are 3e-5 for GBERT, 1e-4 for LoRA and 0.002 for the heads. For the proxy use ten target epochs at training seed 42, optionally preceded by one auxiliary epoch with optimizer state reset before target training. Within each partition choose only by development accuracy. The document verifier expects all four planned conditions and cannot run on this partial set.

## Review

Independent review pending. Check dev denominators, split coverage, label mapping, aggregate arithmetic and the missing document evaluation. No integration decision yet.

Board conditions: study

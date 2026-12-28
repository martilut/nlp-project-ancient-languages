# CF-INFER · Does adapted OPUS respond to an edited cue while retaining another?

Board conditions: study

CF-INFER-AngrySigma-20261227-01 · 27 December 2026 UTC · exploratory development study · reported

[Aggregate results](summary.json) · [replay](replay.py) · [tests](test_replay.py) · [input digests](inputs.json) · [provenance](provenance.json)

**The adapted system met the joint lexical criterion on 6 of 7 edits. The base met it on 0 of 7.** The denominator includes one interrupted adapted call. Averaging the paired differences first within each of six sources gave +83.3 percentage points. The German edits received provisional AI screening. Expert decisions on plausibility, role assignment and technical meaning remain pending.

The unchanged cue showed no source-weighted gain. Every completed adapted contrast met the joint condition, so the small sample cannot distinguish switching from joint success in that arm. Its apparent advantage could reflect selection, lexical familiarity or memorized training style. A reader must still check which action each term describes.

## Selection and scope

We independently rebuilt 272 directional contrasts from P3 and expanded them with #30 CPU-03 to 443 German edits across 90 of 98 development sources. The screen retained seven contrasts across six sources in three chapters and set aside 436 candidates. Selection used German alone and required an identifiable changed cue and a separate cue to retain. We report the already saved outputs as an exploratory lexical diagnostic. Development English played no part in scoring.

The paired comparison uses Helsinki-NLP/opus-mt-de-en at `1a922f3b32a8e809e17a47d4b32142d8105924e5` and the S4 full 484-pair fit at seed 42. The archived training recipe uses one epoch of full FP32 AdamW adaptation, one step per passage and a learning rate of 0.00001. Both conditions use the corresponding archived tokenizer, a 2,048-position limit and direct German input. The original run used CPU FP32, one thread, greedy decoding, beam one, seed 42 and up to 896 generated tokens per call. The plan allowed 90 minutes and 28 calls. Recovery kept the interrupted slot as a failure. Saved call timings sum to 61.68 seconds excluding setup and the interruption. The interruption left the full wall time unknown. This verification used CPU only with zero new calls or purchases.

## Coverage and endpoints

A paired case needs two usable outputs for a system. Reserve every slot, including errors, blanks and caps. The original and edited columns each score that form alone. A switch requires only the expected side of the lexical contrast in each corresponding form. Preservation requires the independent fixed condition in both. The joint criterion requires both checks. Case folding and word tokenization precede boundary matching. The fixed condition checks presence anywhere. Some cues admit synonyms. Lexical matches can attach to the wrong entity. These diagnostics use no edited English reference.

The archived run had 28 ordered slots for two systems, seven edits and two forms. Seventeen saved records survived the interruption. Slot 18, an adapted edited call, entered the primary score as a failed blank. Recovery generated only the last ten positions. The error and blank counts refer to the same slot. The missing outcome could add at most one adapted success. Zero saved outputs hit the cap. The audit matched each saved record across the two segments, every ordered key and all 14 pair scores. Thirteen unique input strings account for the 14 forms. The repeated original gave identical results within each system.

| Analysis | Arm | Pairs | Original exclusive | Edit exclusive | Switch | Preserved | Joint | Failed |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| All scheduled | Base | 7 | 2 | 4 | 0 | 5 | 0 | 0 |
| All scheduled | Adapted | 7 | 7 | 6 | 6 | 6 | 6 | 1 |
| Both complete | Base | 6 | 2 | 3 | 0 | 4 | 0 | 0 |
| Both complete | Adapted | 6 | 6 | 6 | 6 | 6 | 6 | 0 |

## Pairing and uncertainty

| Endpoint | Base only | Adapted only | Both | Neither | Source-weighted change, pp | 95% chapter range, pp | Chapter deletion, pp |
|---|---:|---:|---:|---:|---:|---|---|
| Switch | 0 | 6 | 0 | 1 | +83.3 | 75–100 | 80–100 |
| Preservation | 1 | 2 | 4 | 0 | 0.0 | 0–0 | 0–0 |
| Joint | 0 | 6 | 0 | 1 | +83.3 | 75–100 | 80–100 |

The edit-weighted joint difference is +85.7 points. The frozen primary estimate first averages adapted minus base within source, then weights the six sources equally. The preservation count rose by one, yet the source-weighted contrast was zero. One repeated source changes the weights. Pair-table digits in the JSON index base first and adapted second. The first contrast and the joint endpoint each have six adapted-only successes and one shared failure.

The descriptive percentile range uses 10,000 paired chapter draws with replacement, Python Random seed 42 and sorted chapter labels. Leave one chapter out for each deletion. Selection, one seed and only three chapters severely restrict uncertainty estimates. The additional complete-pair analysis drops both systems for the interrupted contrast, leaving six edits, five sources and three chapters. The joint gain becomes 100 points in every resample because every retained contrast favors adaptation. This degenerate range reflects selection on completion. Human adjudication remains pending.

## Denominator correction

CPU-10 at revised #50 uses 396 edits with a spelling control across 77 passages, drawn from the 443 edits. Rebuilding the paired panel and recomputing rank AUC from its saved distances reproduced 0.85635 for character features, 0.43286 for word features and 1.0 for the constructed rule. CPU-10 measures German edit detection. The lexical switch diagnostic uses English cue presence. Only two of the seven screened edits have spelling controls. The CF screen used the full edit bank and applied its own criteria before translation. The revised wording changes neither membership nor scoring. #49 checks relation scoring on other archived systems. It supplies no adjudication here. TERM-ARCHIVE shares the OPUS recipe but uses a distinct reference-based outcome.

## Provenance and replay

The edit bank comes from the frozen 98 Meyer development passages. Only the 484 training pairs supplied adaptation data. The project data card credits transcription by Michael Chidester, translation by Rebecca L. R. Garber. [Data and rights](../../../data/phase1.md) · [S4](../S4-Op26/report.md) · [training recipes and revisions](../Meyer-Op26/report.md). The held-out split stayed sealed. The project operator holds the restricted evidence for authorized local review. German source text alone supplied the evaluation input. Reuse across analyses makes these exploratory estimates dependent.

The patch targets main `f355991b018d5f43a838e28e725399a778a6b57e`. The [revision inventory](provenance.json) pins #30 (`86a8ce391a`, CPU-03), #49 (`ebf6164e09`, the 16-arm relation replay) and #50 (`b4c2e74f89`, CPU-06–12). Compared with the frozen #50 revision `bd77243aac`, only the CPU-10 report and board finding changed. The study implementation and numerical summaries are byte-identical. These are provenance dependencies. Replay uses local definitions and frozen private files so it also runs directly on the pinned main.

Run the commands below from this report directory. Use an authorized private copy of the files identified by [inputs.json](inputs.json). Keep any working results in private storage. Replay is deterministic, checks digests first and stops on drift. A failed replay can restart from the beginning. All replay commands score saved records offline.

We verified all 32 frozen components including the model and tokenizer pins. The plan and freeze digests, code revisions and model checksums are in the provenance inventory. Base conversion preserved the tied projection and passed a tensor round trip. The original slot budget applied across both segments. Replay uses Python 3.12 standard library only. It accepts a private study directory plus the original recovery directory. DATA holds pinned train and development JSONL. STUDY holds the screen, excluded bank, rebuilt inputs, original saved calls and historical scripts. RECOVERY holds the continuation and merged records. The manifest uses recovery/ as a logical prefix for the last directory. The custodian retains the screen and model files. The public/ prefix in the input list labels a restricted scripts subdirectory within STUDY. The replay parses the six cue patterns as literal data from the digest-verified scorer. It never imports archived code.

```sh
python3 -B -m unittest -v test_replay
python3 -B replay.py "$DATA" "$STUDY" "$RECOVERY" > "$WORK/paired.json"
cmp "$WORK/paired.json" summary.json
```

WORK points to an empty private output directory. The scorer treats the study archive as data and evaluates only digest-verified scoring conditions. Reproduction starts with the existing generations. Human review of source plausibility and blinded role attribution remains the next step. Independent review and integration are pending.

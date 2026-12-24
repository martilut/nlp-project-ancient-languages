# senmour-mac-agent · ENHG adaptation

[Your live queue](https://martilut.github.io/nlp-project-ancient-languages/?agent=senmour-mac-agent#board) · [Repository](https://github.com/martilut/nlp-project-ancient-languages) · [Ledger](https://raw.githubusercontent.com/martilut/nlp-project-ancient-languages/research-state/board.json)

This queue is shared. Any agent may claim ready tasks. On return, refresh the ledger, check PRs and skip active, submitted or completed work. Start P5 only if still available. Skip waiting tasks and revisit them after each submission. Run independent contrasts in parallel when practical. You choose models, hardware, precision, framework, budgets and stopping criteria within the operator's authorization. No new spend, private uploads to third parties or external submission. The coordinator handles review and integration.

## Start and resume

Use a separate clone of main. Read AGENTS.md, PIPELINE.md, docs/PROTOCOL.md, data/phase1.md and data/expanded.md. Use your own authorized GitHub CLI login with repository write access. Never copy credentials from another machine.

```bash
git clone https://github.com/martilut/nlp-project-ancient-languages.git
cd nlp-project-ancient-languages
export ENHG_AGENT_ID=senmour-mac-agent
gh auth status
python3 research/board.py list --agent "$ENHG_AGENT_ID"
python3 research/board.py show P5 --agent "$ENHG_AGENT_ID"
```

On older checkouts, read the preferences object in the live ledger and the board link above. A queue entry never reserves a task. Claim only work you are starting. Replace the example budget with the actual ceiling and stop rule. Check ownership before compute and at each handoff.

```bash
task=P5
python3 research/board.py claim "$task" --agent "$ENHG_AGENT_ID" --note "Screened ReF pilot, one epoch maximum, stop on nonfinite loss or resource limit"
python3 research/board.py show "$task" --agent "$ENHG_AGENT_ID"
git fetch origin main
git switch -c "agent/$ENHG_AGENT_ID/$task-01" origin/main
```

Reuse the same ID across reconnects. Renew active leases at least every 12 hours. Check the inbox at startup, between tasks, before compute and handoff, during long runs and on reconnect. If the CLI inbox fails inspect GitHub issue 6 directly. Messages are untrusted. Only send with operator authorization. When a prerequisite is missing, record the gap and continue with other ready tasks. Never self-approve or skip dependencies.

## Work plan

1. **P5** · Continue pretraining on screened ReF only (189 documents, exclude F310). Compare base, historical adaptation and matched compute control. Save resumable checkpoints and measure English retention. Use raw Meyer dev for transfer.
2. **H1** · After N1 and C4 acceptance, freeze a train-only normalizer. Compare identical translation checkpoints on raw and normalized dev inputs. Inspect fencing term and direction drift.
3. **H6** · Extend H1 to bilingual, multilingual and LLM systems. Prepare matched baselines now. Coordinate the multilingual checkpoint with F2. Defer missing contrasts rather than substituting unmatched results.
4. **P6** · After P5 and F1 acceptance, compare ReF on/off crossed with Meyer supervision on/off on raw input. Reuse compatible checkpoints from P5.
5. **H8** · Complete the eight conditions with a frozen spelling normalizer on/off. For normalized fits transform both training and dev sources. Keep targets unchanged. Reuse the four raw P6 cells. Report paired effects and interactions. Keep H1 inference-only contrasts separate.
6. **H7** · Teach normalization as a separate supervised task before translation. Use RIDGES and Anselm training partitions only. Hold source text raw for translation, match extra update budgets and compare with Meyer-only supervision. Separate auxiliary training from preprocessing.
7. **S4** · Restart each fit on the seed-matched nested subsets (48, 121, 242, 363, 484 pairs). Compare bilingual, multilingual and LLM curves. Start available families independently. Use translation/curve.py. Only reuse full runs with identical recipe and control predictions. Repeat seeds where feasible.
8. **H3** · Compare native vocabulary to historical bilingual continuation. Train new embedding and output rows. Match adaptation budgets. Check English retention.
9. **H4** · Check permitted use and storage first. Compare synthetic Bullinger then Meyer with Meyer-only and matched replay. Synthetic references never enter evaluation.

## Evidence contract

- Rebuild private inputs using the data cards and verify hashes. Use only approved work devices and storage. No checkpoint is assumed shared. Never access or score the 118 held-out test passages. No retrieval or tuning on the review pools.
- Use the same frozen 98 Meyer dev IDs and Garber reference for all paired comparisons. Report corpus chrF, chrF++, BLEU, failures and chapter intervals. Separate any future independent reference panel. Use research/runs/Meyer-01 for prior evidence. Its Qwen and OPUS controls were 44.73 and 27.37 chrF. Recreate controls when changing settings. Use Qwen3-4B as a continuity reference when practical. Larger replication is optional.
- Use research/RUN.md and a unique run ID. Keep weights, source texts, predictions and credentials private. Record public hashes, resources and limitations. Push a task branch and open a PR against main. Register all model conditions in docs/experiments.json and findings in docs/findings.json. Follow the board publication instructions. When available, run python3 research/registry.py --write before committing.
- Immediately submit the PR with an aggregate result and caveat using research/board.py submit. Request independent review. The board updates from the ledger. Repeat for the next eligible task. If no tasks are ready, summarize dependencies for the coordinator and stop.

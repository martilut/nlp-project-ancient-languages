# TERM-FT GPU replay

Use the repository revision in snapshot.txt and keep this directory together. Only the files explicitly listed in the protocol are model inputs. Meyer data card in data/phase1.md. Use a fresh private working directory and set umask 077. These instructions assume Bash with errexit, a local checkout, write access to this copy and preinstalled dependencies. Provide the authorized Meyer training and development JSONL files under input and a clean stock snapshot under opus-base. Use Python 3.12. CPU conversion uses torch 2.14.0+cpu, Transformers 4.57.6 and safetensors 0.8.0. The fitting environment uses the wheel versions in environment.txt and a single H100. Disk allowance for the trained weights alone is about 0.9 GB.

1. Copy the study into a private work directory as code. Set REPO to a fresh checkout of the recorded revision. Supply the two frozen JSONL files, retaining the data card. Resolve Helsinki-NLP/opus-mt-de-en at the revision in report.md from an authorized local copy. Include exactly config.json, generation_config.json, source.spm, target.spm, tokenizer_config.json, vocab.json and pytorch_model.bin. Conversion checks the source digest, loads weights only and round-trips the state, including the tied LM projection. A safetensors reserialization can differ bytewise. For the strict replication use the pinned conversion and validate every stock digest.

2. Run the tests and train-only design. Rebuild the private prediction layout and confirm the code freeze. Run the following in a fresh directory, using the CPU environment for conversion and the pinned CUDA environment for fitting. Set GPU visibility to the single assigned worker through the scheduler.

```bash
set -euo pipefail
umask 077
export TOKENIZERS_PARALLELISM=false HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 HF_HUB_DISABLE_TELEMETRY=1
export HF_HOME="$PWD/cache"
export CUBLAS_WORKSPACE_CONFIG=:4096:8
mkdir result
python -B code/convert.py
(cd code && sha256sum -c LOCK)
python -B code/test_gpu.py
python -B code/test_holdout.py "$REPO"
python -B code/design.py input result
python -B code/balance.py input
timeout -k 20s 2880 python -Bu code/gpu.py input result verified/opus
```

3. Recalculate from the private returned trio folder, with or without the design. Run in a fresh directory with an exact copy of the trio folder for each verification. For the private evaluator use a dry copy of the exact pinned revision and include its evaluation modules. Use the same frozen JSONL files, converted model, CPU framework and snapshot evaluation modules. Install scipy, numpy and sacrebleu as pinned. Use 1 CPU thread for the checks.

```bash
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python -B code/replay.py input result "$REPO" verified/opus
python -B code/verify.py result input verified/opus "$REPO"
python -B code/independent.py input result
mkdir exported
python -B code/publishable.py result exported
cmp exported/aggregate.json code/aggregate.json
cmp exported/extra.json code/extra.json
python -B code/checkpoint.py input verified/opus result --all
```

For an exact replay of predictions, verify the SHA-256 manifest on the original output before reading it. Each verification should begin with a new result directory containing only the trio subdirectory. Training and evaluation create immutable private plans, so keep the model-run result directory and each replay directory separate.

The scorer validates chapter boundaries, order, model and token digests, controls, loss sequence and all prediction joins. It saves scores.json privately. Aggregate.json and extra.json use lowercase filenames. Compare them with the supplied aggregate files. Independently enumerate all seven-to-the-seventh chapter draws to check the cue interval. The fixed Monte Carlo interval drives interpretation. Exact enumeration is an additional audit. Run sha256sum -c SHA256SUMS in the study directory for the candidate inventory. Bitwise GPU equality depends on the hardware and library stack. Restricted checkpoints allow independent decoding without any additional fits. Model replay requires budget authorization. Never transfer raw experiment folders into the repository.


## Runtime requirements

The CPU scorer used NumPy 2.3.5, SciPy 1.16.3, SacreBLEU 2.5.1 and Python 3.12.3. The code used three threads for position checks and torch, and one BLAS thread for scoring. If CUDA conversion creates a different pinned hash, use the authorized original CPU-converted directory for strict byte validation. Off-platform model retrieval and public uploads require separate authorization. The project split remains restricted.

Use dry tests before fitting. The GPU wall limit and runtime settings in GPU.md cover this allocation. The historical CPU PLAN.md and pilot.py stay included for hash verification only. GPU defaults are hard-coded with strict order and token checks. The command creates one loss CSV, one order, one checkpoint and one development prediction file per arm. Replay on the authorized exact returns reproduces aggregate metrics and timing. For newly fitted runs compare timing separately. The chapter bootstrap drops draws without eligible passages and reports the count.

The results file includes aggregate chapter ranges. Adjudication requires authorized access to the private return. checkpoint.py reloads every tensor and regenerates the first development passage from each arm by default. Its --all switch audits all 294 predictions, printing counts for exact decoded text and generated length agreement per condition. A CPU variant can differ at near ties. Apply the reported metrics to the original GPU output.

This study reuses the project P3 family definitions and the scoring modules at snapshot.txt. Preserve [source attribution](report.md) and data/phase1.md with copies. Source and translated text, individual model decisions and trial checkpoints stay in private custody.


## Additional checks

The CPU scorer uses torch 2.14.0+cpu, NumPy 2.3.5, SciPy 1.16.3, Transformers 4.57.6, safetensors 0.8.0, SacreBLEU 2.5.1, sentencepiece and sacremoses. Run publishable.py to export aggregate metrics only. The development JSONL is the sole reference-bearing evaluation input. Each repetition and cap stays included. The paired simulations describe sensitivity to the seven development chapters. Bootstrap samples without an eligible passage are counted separately.

For the cap check, a pair of bits indicates cue presence then reaching the token limit. Both bits set means the generation hit the cap and still contained a cue. Run in the same private work directory as step 3.

```bash
python -B code/cap_audit.py input result > caps.json
cmp caps.json code/target_caps.json
python -B code/balance.py input > balance-replay.json
python -B code/context.py input result > context-replay.json
cmp context-replay.json code/context.json
```

The program balance.py reports paired deletion differences, per-language length balance and English cue mismatches. Standardized differences use pooled sample standard deviation. Generated duration and memory use depend on hardware. The archive digest test is exact when replaying the returned files, including their recorded timings.

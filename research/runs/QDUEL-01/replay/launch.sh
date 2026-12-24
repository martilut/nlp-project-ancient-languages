#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
id=${1:?Pass QDUEL-01 through QDUEL-04}
[[ $id =~ ^QDUEL-0[1234]$ ]] || exit 2
export HF_HUB_DISABLE_TELEMETRY=1 TOKENIZERS_PARALLELISM=false WANDB_MODE=disabled
sha256sum -c SHA256SUMS
mkdir -p data/local/fits
test ! -e "data/local/fits/$id"
log=data/local/fits/$id.log
set -C
: > "$log"
exec > >(tee -a "$log") 2>&1
runner=fit.py
if [[ $id == QDUEL-01 ]]; then runner=baseline.py; fi
date -u
timeout --kill-after=30s 14370s python -u "$runner" "$id" || { result=$?; echo "Failed $result"; date -u; exit "$result"; }
(cd "data/local/fits/$id" && sha256sum -c SHA256SUMS)
date -u

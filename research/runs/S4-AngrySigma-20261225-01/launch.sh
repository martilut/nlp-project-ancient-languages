#!/usr/bin/env bash
set -euo pipefail
umask 077
cd "$(dirname "$0")"
id=${1:?Specify S4-Q42-10, S4-Q42-25, S4-Q42-50 or S4-Q42-75}
[[ $# == 1 && $id =~ ^S4-Q42-(10|25|50|75)$ ]] || exit 2
export HF_HUB_DISABLE_TELEMETRY=1 TOKENIZERS_PARALLELISM=false WANDB_MODE=disabled
sha256sum --quiet -c SHA256SUMS
mkdir -p data/local/fits
test ! -e "data/local/fits/$id"
log=data/local/fits/$id.log
set -C
: > "$log"
exec > >(tee -a "$log") 2>&1
date -u
timeout --kill-after=20s 5260s python -u fit.py "$id" || { result=$?; echo "Failed $result"; date -u; exit "$result"; }
(cd "data/local/fits/$id" && sha256sum --quiet -c SHA256SUMS)
date -u

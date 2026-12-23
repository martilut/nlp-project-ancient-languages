#!/usr/bin/env bash
# Optional regression check in an isolated checkout with authorized B2 files.
set -euo pipefail
umask 077
: "${B2_ROOT:?Point B2_ROOT to the original B2 checkout}"
base=B2-AngrySigma-20261223-01
pred="$B2_ROOT/research/runs/$base/private"
mkdir -p data/local
if [[ ! -e data/local/meyer-dev.jsonl ]]; then
    cp -n "$B2_ROOT/data/local/meyer-dev.jsonl" data/local/meyer-dev.jsonl
fi

replay() {
    local suffix=$1 model=$2
    shift 2
    local output="C4-AngrySigma-20261223-01-$suffix"
    local original="$B2_ROOT/data/local/evaluation/$base-$suffix"
    local fresh="data/local/evaluation/$output"
    python -m evaluation.translation_metrics "$output" "$pred/predictions-$model.csv" "$@"
    local files=(summary.json flags.json)
    if [[ "$suffix" != opus ]]; then
        files+=(blind.csv key.csv)
    fi
    for artifact in "${files[@]}"; do
        cmp "$original/$artifact" "$fresh/$artifact"
        printf '%s %s matches\n' "$suffix" "$artifact"
    done
}

replay opus opus-mt-de-en
replay wmt wmt19-de-en --baseline "$pred/predictions-opus-mt-de-en.csv" --blind
for model in glm glm-retry; do
    replay "$model" "$model" --baseline "$pred/predictions-wmt19-de-en.csv" --blind
done

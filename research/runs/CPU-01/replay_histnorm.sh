#!/usr/bin/env bash
# Run from repository root with Python 3.11 and StringDist==1.0.9.
set -euo pipefail
mkdir -p data/local/CPU-01
cd data/local/CPU-01
base=https://raw.githubusercontent.com/coastalcph/histnorm/0eac17927d3a3fa5cc4e2472d57f3acca41c6655/scripts
for name in preprocess memorizer evaluate; do
    if [[ ! -f $name.py ]]; then curl -fsSL "$base/$name.py" -o "$name.py"; fi
done
sha256sum --check <<'HASHES'
884114f75aab2a0bf388004483b8868df8ba5e2d5e599b77e021df33799f6d78  evaluate.py
b8fe77167409867530fc999b86c6ff03c54308759feb5f2c8ccd66ef8eaeb734  memorizer.py
7a405de7c5d71f13cd27dd1deb4069317ffdf14b58fc3eb65d5d87bfad72bab6  preprocess.py
ea2186b8bb5033a8b8e8485afe90ea4e3d54420ed019a6684706228c092ab985  ../german-ridges.train.txt
6d1c1df327c9c3a8f684b868d25fee50ee0eccb8d801a52bd0b7ff58132a0cee  ../german-ridges.dev.txt
HASHES
for split in train dev; do
    python preprocess.py --all "../german-ridges.$split.txt" > "$split"
    awk -F '\t' 'NF != 2 || length($1)==0 || length($2)==0 {exit 1}' "$split"
done
wc -l train dev
python memorizer.py train memo train
python memorizer.py apply memo dev > dict
cut -f1 dev > identity
for system in identity dict; do
    [[ $(wc -l < "$system") = $(wc -l < dev) ]]
    echo "$system"
    python evaluate.py dev "$system"
done

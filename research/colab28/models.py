import sys
import os

os.environ.update(HF_HUB_DISABLE_XET="1", HF_HUB_DISABLE_TELEMETRY="1")
from huggingface_hub import snapshot_download

for name, rev, files in [
    (
        "Helsinki-NLP/opus-mt-de-en",
        "1a922f3b32a8e809e17a47d4b32142d8105924e5",
        ["*.spm", "pytorch_model.bin", "*.json"],
    ),
    (
        "Qwen/Qwen3-4B",
        "1cfa9a7208912126459214e8b04321603b3df60c",
        ["*.json", "*.safetensors", "tokenizer*", "*.jinja", "merges.txt"],
    ),
]:
    if ("opus" if "opus" in name else "qwen") not in sys.argv[1:]:
        continue
    print(name, flush=True)
    snapshot_download(
        name,
        revision=rev,
        local_dir="opus" if "opus" in name else "qwen",
        allow_patterns=files,
        max_workers=3,
    )
    print("ready", name, flush=True)

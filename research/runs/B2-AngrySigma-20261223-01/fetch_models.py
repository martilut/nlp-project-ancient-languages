from pathlib import Path
import subprocess as sp
import concurrent.futures as cf
import json, hashlib

root = Path("../../../data/local/mt")
repos = {
    "opus-mt-de-en": (
        "Helsinki-NLP/opus-mt-de-en",
        "1a922f3b32a8e809e17a47d4b32142d8105924e5",
    ),
    "wmt19-de-en": ("facebook/wmt19-de-en", "bb316e37ea06b2267369c09fe6dcd30a308d2bbd"),
}


def fetch(src):
    repo, sha = repos[src]
    dest = root / src
    dest.mkdir(parents=True, exist_ok=True)
    meta = root / (src + ".json")
    if not meta.exists():
        sp.run(
            [
                "curl",
                "-fsSL",
                "--retry",
                "2",
                "-o",
                str(meta),
                f"https://huggingface.co/api/models/{repo}/revision/{sha}?blobs=true",
            ],
            check=True,
        )
    data = json.loads(meta.read_text())
    assert data["sha"] == sha
    for o in sorted(data["siblings"], key=lambda t: -t["size"]):
        name = o["rfilename"]
        if name not in {
            "config.json",
            "generation_config.json",
            "tokenizer_config.json",
            "vocab.json",
            "source.spm",
            "target.spm",
            "vocab-src.json",
            "vocab-tgt.json",
            "merges.txt",
            "model.safetensors" if src.startswith("wmt") else "pytorch_model.bin",
        }:
            continue
        p = dest / name
        if not p.exists() or p.stat().st_size != o["size"]:
            tmp = p.with_suffix(p.suffix + ".part")
            sp.run(
                [
                    "curl",
                    "-fsSL",
                    "--max-time",
                    "450",
                    "--retry",
                    "2",
                    "-o",
                    str(tmp),
                    f"https://huggingface.co/{repo}/resolve/{sha}/{name}",
                ],
                check=True,
            )
            tmp.replace(p)
        assert p.stat().st_size == o["size"]
        if "lfs" in o:
            with p.open("rb") as f:
                assert (
                    hashlib.file_digest(f, "sha256").hexdigest() == o["lfs"]["sha256"]
                )
        else:
            assert (
                hashlib.sha1(
                    f"blob {o['size']}\0".encode() + p.read_bytes()
                ).hexdigest()
                == o["blobId"]
            )
        print(src, name, "verified", flush=True)


if __name__ == "__main__":
    with cf.ThreadPoolExecutor(2) as pool:
        list(pool.map(fetch, repos))

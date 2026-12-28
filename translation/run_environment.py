"""Record version metadata only, without paths, URLs or environment variables."""

from importlib.metadata import version

PACKAGES = (
    "accelerate",
    "bitsandbytes",
    "numpy",
    "peft",
    "sacrebleu",
    "scipy",
    "torch",
    "transformers",
)


def create_trial(folder):
    manifest = "".join(f"{name}=={version(name)}\n" for name in PACKAGES)
    folder.mkdir(mode=0o700, parents=True, exist_ok=False)
    (folder / "environment.txt").write_text(manifest, encoding="utf-8")

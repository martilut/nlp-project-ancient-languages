"""Bundle only this run's private predictions, traces and adapters."""

from pathlib import Path
import zipfile
import os

root = Path("/content")
os.chdir(root)
with zipfile.ZipFile("return.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for pattern in [
        "env.json",
        "progress.log",
        "opus-*.json",
        "qwen-*.json",
        "qwen-*-adapter/*",
    ]:
        for f in root.glob(pattern):
            if f.is_file():
                z.write(f, f.relative_to(root))
print(Path("return.zip").stat().st_size)

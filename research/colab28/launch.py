"""Start private Colab trial from the uploaded zip in /content."""

import subprocess
import zipfile
import os
from pathlib import Path

os.chdir("/content")
os.umask(0o077)
with zipfile.ZipFile("trial.zip") as z:
    for file in (
        "setup.py",
        "run.py",
        "lengths.py",
        "trial.py",
        "models.py",
        "input.json",
        "modes.txt",
    ):
        assert not Path(file).exists()
        z.extract(file)
modes = Path("modes.txt").read_text().split()
assert all(x in ("qwen", "opus") for x in modes)
with open("progress.log", "x") as out:
    job = subprocess.Popen(
        [
            "bash",
            "-ec",
            'python -u setup.py && python -u models.py "$@" && python -u run.py "$@"',
            "trial",
            *modes,
        ],
        stdout=out,
        stderr=subprocess.STDOUT,
        start_new_session=True,
    )
print(job.pid)

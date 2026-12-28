import os
import subprocess
import sys

os.chdir("/content")
print(
    subprocess.check_output(
        ["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv"], text=True
    )
)
subprocess.run(
    [
        sys.executable,
        "-m",
        "pip",
        "install",
        "-q",
        "transformers==4.57.6",
        "peft==0.18.0",
        "sentencepiece",
        "sacremoses",
    ],
    check=True,
)

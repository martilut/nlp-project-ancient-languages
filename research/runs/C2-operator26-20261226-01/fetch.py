"""Populate a fresh private directory with only manifest-pinned inputs. Review first."""

from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from urllib.request import urlopen
from zipfile import ZipFile


def fetch(root):
    root.mkdir(mode=0o700, parents=True, exist_ok=False)
    for name, spec in json.loads(Path(__file__).with_name("sources.json").read_text()).items():
        target = (root / name).resolve()
        if not target.is_relative_to(root.resolve()) or not spec["url"].startswith("https://"):
            raise ValueError(name)
        with urlopen(spec["url"], timeout=60) as response:
            data = response.read(64 * 1024 * 1024)
        if "member" in spec:
            with ZipFile(BytesIO(data)) as archive:
                if archive.getinfo(spec["member"]).file_size > 100_000:
                    raise ValueError(name)
                data = archive.read(spec["member"])
        if sha256(data).hexdigest() != spec["sha256"]:
            raise ValueError(name)
        target.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with target.open("xb") as writer:
            writer.write(data)


if __name__ == "__main__":
    fetch(Path(sys.argv[1]))

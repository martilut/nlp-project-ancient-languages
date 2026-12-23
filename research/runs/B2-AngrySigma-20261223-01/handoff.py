"""Write the source-only continuation in the same format as the GLM pilot."""

import hashlib
import io
import json
import sys
import zipfile
from pathlib import Path

from setup_data import DEV, SHA, P

NAME = "Meyer-GLM-full-translation-86"
SYSTEM = (
    "Translate the entire Early New High German passage into modern English. "
    "Include any headings. Return only the translation, without commentary or formatting."
)


def request(i, de):
    return {
        "id": i,
        "body": {
            "messages": [
                {"role": "system", "content": SYSTEM},
                {"role": "user", "content": de},
            ],
            "temperature": 0,
            "seed": 23,
            "max_tokens": 8192,
        },
    }


def sha(data):
    return hashlib.sha256(data).hexdigest()


def pack(prior):
    assert sha(DEV.read_bytes()) == SHA
    dev = {r["id"]: r["de"] for r in map(json.loads, DEV.read_text().splitlines())}
    assert (
        sha(prior.read_bytes())
        == "bb2e4ce33e4cc01266683b264aefeae6b3156c60aa449d94e47ffeb1ed656ae1"
    )
    with zipfile.ZipFile(prior) as z:
        old = list(map(json.loads, z.read("requests.jsonl").splitlines()))
    first = {r["id"] for r in old}
    assert len(first) == len(old) == 12 and all(
        request(r["id"], dev[r["id"]]) == r for r in old
    )
    rows = [request(i, s) for i, s in dev.items() if i not in first]
    data = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode()
    files = {"README.md": guide.encode(), "requests.jsonl": data}
    files["SHA256SUMS"] = "".join(f"{sha(v)}  {k}\n" for k, v in files.items()).encode()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for k, v in files.items():
            z.writestr(
                zipfile.ZipInfo(k, (2026, 12, 23, 0, 0, 0)),
                v,
                compress_type=zipfile.ZIP_DEFLATED,
            )
    content = buf.getvalue()
    with zipfile.ZipFile(io.BytesIO(content)) as z:
        assert z.testzip() is None and set(z.namelist()) == set(files)
        assert all(z.read(k) == v for k, v in files.items())
        new = list(map(json.loads, z.read("requests.jsonl").splitlines()))
        ids = {r["id"] for r in new}
        assert (
            len(new) == len(ids) == 86 and not first & ids and first | ids == set(dev)
        )
        assert all(r == request(r["id"], dev[r["id"]]) for r in new)
    dst = P / (NAME + ".zip")
    if dst.exists():
        assert dst.read_bytes() == content
    else:
        with dst.open("xb") as f:
            f.write(content)
    print(dst, sha(content), len(new), "requests", len(content), "bytes")


guide = """# B2 · Meyer · GLM 5.3 Flash · 86 remaining development passages

This continues the 12-passage full translation pilot. Use the same GLM 5.3 Flash deployment and default reasoning mode as the full translation run. Keep both runs separate. No previous outputs are needed. Do not mix in the earlier focused interpretation task.

## Input and run limits

Check SHA256SUMS after extraction. Read requests.jsonl in UTF-8. Each line contains a numeric tracking ID and a complete chat body. Add only the model identifier to body. Keep the ID outside the prompt. Use a fresh chat for each passage, including longer ones. Preserve the source and settings exactly. Temperature 0, seed 23, max_tokens 8192 including reasoning. No tools, history, retrieval, splitting, spelling changes or editorial corrections.

Use the existing authorized deployment only. Stop after 86 generations or 30 minutes. Use no new allocations or paid services. Keep completed results on interruption and resume only missing responses. Preserve truncated, empty, refused or malformed output as returned. No regeneration. Record any deployment changes or deviations.

## Return

Keep the files in Meyer-GLM-full-translation-86-results and package translations.jsonl and run-note.txt as Meyer-GLM-full-translation-86-results.zip. Return one JSON line per input ID, in UTF-8. Keep the final visible content verbatim, including line breaks encoded as JSON escapes. Do not include reasoning traces, request headers, credentials or URLs.

```json
{"id":940,"translation":"<verbatim visible content>","finish_reason":"stop","prompt_tokens":null,"completion_tokens":null,"reasoning_tokens":null,"seconds":null}
```

Record actual token counts and elapsed seconds when available. Leave unavailable fields null. Preserve partial text and the true finish reason. Use an empty translation with error or skipped as finish_reason for failures or unattempted IDs. In run-note.txt report the model identifier, revision, precision, hardware and serving version if known, effective settings, date, elapsed time, stop counts, any retries and deviations. We will join the 12 earlier results and evaluate locally.

## Source

Joachim Meyer, 1570, Foundational Description of the Art of Fencing. German transcription by Michael Chidester, HEMA Bookshelf, 2023. Selected German development passages as segmented by the project. Original spellings retained.

[Wiktenauer revision 168318](https://www.wiktenauer.com/index.php?title=Joachim_Meyer&oldid=168318) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
"""
if __name__ == "__main__":
    pack(Path(sys.argv[1]))

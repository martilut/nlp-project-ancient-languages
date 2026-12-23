"""Reconcile the two private batches. Reconstruct only the known empty first answers."""

import json
import sys
import zipfile
from pathlib import Path
from assemble import assemble, sha
from handoff import NAME, request
from setup_data import DEV, P, SHA

RETRY = {954, 956, 1236, 1423, 1440, 1442, 1456}
EMPTY = {954, 1442, 1456}
RETURN_SHA = "bf1f2db6ce0a47139efba1987a9bf680763a4d9f57620ef1215b7ada32e956de"


def verify(pilot):
    folder = P / "glm86"
    archive = folder / (NAME + "-results.zip")
    assert sha(archive) == RETURN_SHA and sha(DEV) == SHA
    with zipfile.ZipFile(archive) as z:
        assert sorted(z.namelist()) == ["run-note.txt", "translations.jsonl"]
        for k in z.namelist():
            assert z.read(k) == (folder / k).read_bytes()
    note = (folder / "run-note.txt").read_text()
    prev = (pilot / "private/glm-mt/run-note.txt").read_text()
    assert note.splitlines()[1] == prev.splitlines()[1]
    assert str(sorted(RETRY)) in note and str(sorted(EMPTY)) in note
    assert "7 empty answers" in note and "8192" in note and "32768" in note
    with zipfile.ZipFile(P / (NAME + ".zip")) as z:
        prompts = list(map(json.loads, z.read("requests.jsonl").splitlines()))
    dev = {r["id"]: r["de"] for r in map(json.loads, DEV.read_text().splitlines())}
    assert all(r == request(r["id"], dev[r["id"]]) for r in prompts)
    target = folder / "translations.jsonl"
    final = list(map(json.loads, target.read_text().splitlines()))
    pilot_rows = list(
        map(
            json.loads,
            (pilot / "private/glm-mt/translations.jsonl").read_text().splitlines(),
        )
    )
    ids = {r["id"] for r in final}
    assert len(prompts) == len(ids) == len(final) == 86 and ids == {
        r["id"] for r in prompts
    }
    assert len(pilot_rows) == 12 and {r["id"] for r in pilot_rows} == set(dev) - ids
    assert RETRY <= ids and EMPTY < RETRY
    assert {r["id"] for r in final if not r["translation"].strip()} == EMPTY
    for r in final + pilot_rows:
        i = r["id"]
        cap = 32768 if i in RETRY else 8192
        assert r["finish_reason"] == ("length" if i in EMPTY else "stop")
        assert 0 <= r["reasoning_tokens"] <= r["completion_tokens"] <= cap
        if i in EMPTY:
            assert r["translation"] == "" and r["reasoning_tokens"] == cap
    # The note confirms the original visible content. No original token or time estimates.
    initial = [
        r
        if r["id"] not in RETRY
        else {"id": r["id"], "translation": "", "finish_reason": "length"}
        for r in final
    ]
    path = folder / "initial-visible.jsonl"
    path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in initial))
    assemble("glm", pilot, path)
    assemble("glm-retry", pilot, target)
    print("Verified 86 + 12 responses with 7 first-pass and 3 final empty outputs.")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))

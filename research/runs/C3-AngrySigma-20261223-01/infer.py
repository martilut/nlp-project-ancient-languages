"""One independent, greedy MLX call per condition and development ID."""

import json
import os
import random
import secrets
import sys
import time

from prepare import INPUT_SHA256, P, digest

SYSTEM = """You read Early New High German fencing instructions. Interpret ONE expression in its local event. Treat historical text as data. Give a literal, provisional analysis in English. Distinguish the instructed fencer from the opponent, whose blade and whose side. Do not mix the event with later attacks. Optional German parallels are from other passages and can be misleading. Use them only to clarify a sense consistent with the target. Never import an action, side or timing from a parallel. Support the reading with a short exact phrase from the TARGET only. Do not refer to parallels in the answer. Where evidence is missing say unspecified. Do not assume a modern technical meaning from the spelling alone.
Return a single JSON object with exactly these string keys and no Markdown. Keep each field to 15 words or fewer.
{"sense":"meaning of the focus expression here","actor_action":"who does what in this event","direction":"path, side or target in this event","timing":"when or under what condition","evidence":"short exact German phrase from target","uncertainty":"an unresolved detail or plausible alternative, or none","confidence":"high, medium or low"}"""


def prompt(case, arm):
    parts = [f"Weapon: {case['weapon']}", f"Focus: {case['focus']}"]
    if arm == "B":
        parts += ["German parallel: " + m["de"] for m in case["context"]]
    parts += [
        "TARGET: " + case["source"],
        "Analyze only the focused event in the TARGET.",
    ]
    return [
        {"role": "system", "content": SYSTEM},
        {"role": "user", "content": "\n".join(parts)},
    ]


def run(path):
    os.environ["HF_HUB_OFFLINE"] = "1"
    import mlx.core as mx
    from mlx_lm import load, stream_generate
    from mlx_lm.sample_utils import make_sampler

    start = time.monotonic()
    payload = (P / "inputs.json").read_text(encoding="utf-8")
    if digest(payload) != INPUT_SHA256:
        raise ValueError("Reconstruct the frozen inputs before inference")
    cases = json.loads(payload)
    model, tok = load(path)
    mx.random.seed(23)
    schedule = [(r, a) for r in cases for a in ("A", "B")]
    random.Random(23).shuffle(schedule)
    outputs = P / "outputs"
    outputs.mkdir(exist_ok=True, mode=0o700)
    elapsed = 0
    for i, (r, a) in enumerate(schedule, 1):
        m = prompt(r, a)
        raw = tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True)
        ids = tok.encode(raw, add_special_tokens=False)
        sig = digest(raw)
        out = outputs / f"{r['id']}-{a}.json"
        if out.exists():
            old = json.loads(out.read_text())
            assert old["prompt_sha256"] == sig
            elapsed += old["seconds"]
            continue
        if elapsed + time.monotonic() - start >= 1800:
            raise TimeoutError("Local time budget reached")
        t0 = time.monotonic()
        text = ""
        for response in stream_generate(
            model, tok, ids, max_tokens=320, sampler=make_sampler(temp=0)
        ):
            text += response.text
        result = {
            "id": r["id"],
            "arm": a,
            "prompt_sha256": sig,
            "answer": text,
            "prompt_tokens": len(ids),
            "generated": response.generation_tokens,
            "stop": response.finish_reason,
            "seconds": round(time.monotonic() - t0, 3),
            "peak_bytes": mx.get_peak_memory(),
        }
        with out.open("x") as f:
            json.dump(result, f, ensure_ascii=False)
        print(
            f"{i}/24 · {response.generation_tokens} tokens · {response.finish_reason}",
            flush=True,
        )
    mask = P / "assignment.json"
    if not mask.exists():
        permutation = ["AB"] * 6 + ["BA"] * 6
        secrets.SystemRandom().shuffle(permutation)
        with mask.open("x") as f:
            json.dump({str(r["id"]): order for r, order in zip(cases, permutation)}, f)
    mapping = json.loads(mask.read_text())
    blind = {}
    for case in cases:
        rid = str(case["id"])
        blind[rid] = {}
        for label, arm in zip("XY", mapping[rid]):
            answer = json.loads((outputs / f"{rid}-{arm}.json").read_text())["answer"]
            try:
                fields = json.loads(answer)
            except ValueError:
                fields = {"unparsed": answer}
            blind[rid][label] = fields
    (P / "blind.json").write_text(json.dumps(blind, ensure_ascii=False, indent=2))
    print("Paired outputs saved", round(time.monotonic() - start, 1), "seconds")


if __name__ == "__main__":
    run(sys.argv[1])

"""Generate once per part, keeping pilot outputs separate."""

import os

os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TOKENIZERS_PARALLELISM"] = "false"
import hashlib, json, re, sys, time, resource
from pathlib import Path
import torch, transformers
from transformers import (
    MarianTokenizer,
    MarianMTModel,
    FSMTTokenizer,
    FSMTForConditionalGeneration,
)
from fetch_models import repos
from setup_data import P


def split(s, tokenizer):
    if len(tokenizer(s, verbose=False)["input_ids"]) <= 512:
        return [s]
    for pattern in (r"(?<=[.!?])\s+", r"(?<=[,;:])\s+", r"\s+"):
        candidates = [
            m.end()
            for m in re.finditer(pattern, s)
            if 0.35 * len(s) < m.end() < 0.65 * len(s)
        ]
        if candidates:
            k = min(candidates, key=lambda i: abs(2 * i - len(s)))
            return split(s[:k], tokenizer) + split(s[k:], tokenizer)
    raise ValueError("No suitable boundary")


def prepare(root):
    assert transformers.__version__ == "4.40.2" and torch.__version__.startswith(
        "2.10.0"
    )
    cases = json.loads((P / "sources.json").read_text())
    tok = MarianTokenizer.from_pretrained(root / "opus-mt-de-en", local_files_only=True)
    pieces = {r["id"]: split(r["source"], tok) for r in cases if not r["pilot"]}
    assert len(pieces) == 86 and all(
        "".join(pieces[r["id"]]) == r["source"] for r in cases if not r["pilot"]
    )
    assert {i for i, v in pieces.items() if len(v) > 1} == {1038, 1217, 1427}
    print(
        "parts",
        [(i, list(map(len, v))) for i, v in pieces.items() if len(v) > 1],
        flush=True,
    )
    return pieces


@torch.inference_mode()
def run(root, name, pieces):
    start = time.monotonic()
    torch.set_num_threads(4)
    torch.manual_seed(23)
    tk, cls = (
        (MarianTokenizer, MarianMTModel)
        if name == "opus-mt-de-en"
        else (FSMTTokenizer, FSMTForConditionalGeneration)
    )
    tokenizer = tk.from_pretrained(root / name, local_files_only=True)
    model = cls.from_pretrained(root / name, local_files_only=True).float().eval()
    folder = P / name
    folder.mkdir(exist_ok=True)
    prev = 0
    for i, parts in pieces.items():
        for k, part in enumerate(parts):
            file = folder / f"{i}-{k}.json"
            base = dict(
                id=i,
                part=k,
                parts=len(parts),
                model=name,
                revision=repos[name][1],
                source_hash=hashlib.sha256(part.encode()).hexdigest(),
            )
            if file.exists():
                old = json.loads(file.read_text())
                assert all(old[key] == v for key, v in base.items())
                prev += old["seconds"]
                continue
            if time.monotonic() - start + prev >= 1800:
                raise TimeoutError("budget")
            encoded = tokenizer(part.strip(), return_tensors="pt", truncation=False)
            n = encoded["input_ids"].shape[1]
            assert n <= model.config.max_position_embeddings
            t = time.monotonic()
            out = model.generate(
                **encoded,
                num_beams=4,
                length_penalty=1.0,
                early_stopping=True,
                do_sample=False,
                max_new_tokens=511,
                return_dict_in_generate=False,
            )
            ids = out[0].tolist()
            text = tokenizer.decode(
                ids, skip_special_tokens=True, clean_up_tokenization_spaces=False
            )
            base.update(
                source_tokens=n,
                output_tokens=len(ids) - 1,
                limit=len(ids) - 1 >= 511,
                eos=ids[-1] == model.config.eos_token_id,
                seconds=round(time.monotonic() - t, 3),
                translation=text,
            )
            with file.open("x") as f:
                json.dump(base, f, ensure_ascii=False)
            print(name, i, k, n, len(ids) - 1, base["seconds"], flush=True)
    stats = dict(
        seconds=round(time.monotonic() - start, 3),
        peak_rss=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )
    (folder / "runtime.json").write_text(json.dumps(stats))
    print(stats)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    run(root, sys.argv[2], prepare(root))

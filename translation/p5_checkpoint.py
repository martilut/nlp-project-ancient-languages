"""Private P5 continuation checkpoints. Only resume a verified, explicit source."""

from hashlib import sha256
from pathlib import Path
import json
import torch


def digest_model(root):
    paths = sorted(
        p for p in Path(root).rglob("*") if p.is_file() and ".cache" not in p.parts
    )
    if not paths or not any(p.suffix in (".safetensors", ".bin") for p in paths):
        raise ValueError("Expected local model weights")
    h = sha256()
    for p in paths:
        h.update(str(p.relative_to(root)).encode() + b"\0")
        part = sha256()
        with p.open("rb") as f:
            for block in iter(lambda: f.read(1 << 20), b""):
                part.update(block)
        h.update(part.digest())
    return h.hexdigest()


def identity(model, data, arm, recipe, model_digest, seed, steps, opt):
    settings = dict(
        arm=arm,
        recipe=recipe,
        model=model_digest,
        seed=seed,
        steps=steps,
        optimizer=opt.defaults,
        torch=str(torch.__version__),
        clip=1.0,
    )
    h = sha256(json.dumps(settings, sort_keys=True, default=str).encode())
    for name, p in [("windows", data)] + [
        (k, v) for k, v in model.named_parameters() if v.requires_grad
    ]:
        h.update(repr((name, tuple(p.shape), str(p.dtype))).encode())
        h.update(p.detach().cpu().contiguous().view(torch.uint8).numpy().tobytes())
    return h.hexdigest()


def restore(path, key, model, opt, steps):
    state = torch.load(path, map_location="cpu", weights_only=True)
    step = state.get("step")
    if (
        state.get("identity") != key
        or type(step) is not int
        or not (0 < step <= steps)
        or step % 16
    ):
        raise ValueError("Foreign, legacy or invalid checkpoint")
    params = {k: p for k, p in model.named_parameters() if p.requires_grad}
    if set(state["adapter"]) != set(params):
        raise ValueError("Adapter keys differ")
    for k, p in params.items():
        v = state["adapter"][k]
        if v.shape != p.shape or v.dtype != p.dtype or not torch.isfinite(v).all():
            raise ValueError("Invalid adapter tensor")
    slots = state["optimizer"]["state"]
    if not slots or any(float(row["step"]) != step for row in slots.values()):
        raise ValueError("Inconsistent optimizer step")
    opt.load_state_dict(state["optimizer"])
    with torch.no_grad():
        for k, p in params.items():
            p.copy_(state["adapter"][k])
    return step

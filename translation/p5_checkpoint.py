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
    saved = state["optimizer"]
    groups = saved["param_groups"]
    slots = saved["state"]
    expected = opt.state_dict()["param_groups"]
    if groups != expected:
        raise ValueError("Optimizer parameter order or settings differ")
    ids = [i for group in groups for i in group["params"]]
    if set(slots) != set(ids):
        raise ValueError("Incomplete optimizer state")
    live = [p for group in opt.param_groups for p in group["params"]]
    for i, p in zip(ids, live, strict=True):
        row = slots[i]
        if float(row["step"]) != step:
            raise ValueError("Inconsistent optimizer step")
        for key in ("exp_avg", "exp_avg_sq"):
            value = row.get(key)
            if (
                not torch.is_tensor(value)
                or value.shape != p.shape
                or value.dtype != p.dtype
                or not torch.isfinite(value).all()
            ):
                raise ValueError("Invalid AdamW moment")
        if (row["exp_avg_sq"] < 0).any():
            raise ValueError("Negative second moment")
    opt.load_state_dict(state["optimizer"])
    with torch.no_grad():
        for k, p in params.items():
            p.copy_(state["adapter"][k])
    return step

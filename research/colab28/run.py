import os
import sys
import hashlib
import time
import random
import json
from pathlib import Path

os.environ.update(HF_HUB_OFFLINE="1", TOKENIZERS_PARALLELISM="false", USE_TF="0")
from lengths import generated_length
import torch
import transformers as hf
from peft import get_peft_model, LoraConfig
from importlib.metadata import version

os.umask(0o077)
data = Path("input.json").read_bytes()
assert (
    hashlib.sha256(data).hexdigest()
    == "35e1910691e1f5b799339d106f9cbb0db9e1a2e3859d42eea6c507b1367283ac"
)
p = json.loads(data)
device = torch.cuda.get_device_name()
torch.set_num_threads(2)
hf.logging.set_verbosity_error()


def log(*args):
    print(round(time.time() - start), *args, flush=True)


def save(file, x):
    tmp = Path(file + ".tmp")
    tmp.write_text(json.dumps(x, ensure_ascii=False))
    tmp.replace(file)


start = time.time()
save(
    "env.json",
    dict(
        device=device,
        versions={
            k: version(k) for k in ("torch", "transformers", "peft", "sentencepiece")
        },
    ),
)


def text(x):
    return tok.apply_chat_template(
        [
            dict(
                role="user",
                content="Translate this Early New High German fencing passage into modern English. Return only the translation.\nGerman: "
                + x,
            )
        ],
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )


@torch.inference_mode()
def predict(m, src, name):
    m.eval()
    file = name + ".json"
    preds = json.loads(Path(file).read_text()) if Path(file).exists() else {}
    rows = sorted((k for k in src if k not in preds), key=lambda k: len(src[k]))
    width = 8 if q else 16
    for i in range(0, len(rows), width):
        keys = rows[i : i + width]
        x = tok(
            [text(src[k]) if q else src[k] for k in keys],
            padding=True,
            add_special_tokens=not q,
            return_tensors="pt",
        ).to("cuda")
        output = m.generate(
            input_ids=x.input_ids,
            attention_mask=x.attention_mask,
            do_sample=False,
            num_beams=1,
            max_new_tokens=896,
            pad_token_id=tok.pad_token_id,
            use_cache=True,
        )
        ids = output[:, x.input_ids.size(1) if q else 1 :].tolist()
        for k, y in zip(keys, ids, strict=True):
            length = generated_length(
                y, m.generation_config.eos_token_id or tok.eos_token_id
            )
            preds[k] = [
                tok.decode(y, skip_special_tokens=True).strip(),
                length >= 896,
                length,
            ]
        save(file, preds)
        log(name, len(preds), len(src))
    assert set(preds) == set(src)


def fresh():
    hf.set_seed(42)
    if q:
        model = hf.AutoModelForCausalLM.from_pretrained(
            "qwen", dtype=torch.float16, attn_implementation="sdpa", device_map={"": 0}
        ).cuda()
        model = get_peft_model(
            model,
            LoraConfig(
                r=8,
                lora_alpha=16,
                target_modules=["q_proj", "v_proj"],
                task_type="CAUSAL_LM",
                lora_dropout=0.0,
            ),
        )
        for parameter in model.parameters():
            if parameter.requires_grad:
                parameter.data = parameter.data.float()
        model.gradient_checkpointing_enable(
            gradient_checkpointing_kwargs={"use_reentrant": False}
        )
    else:
        assert (
            hashlib.sha256(Path("opus/pytorch_model.bin").read_bytes()).hexdigest()
            == "e743c3070f61f477cb62fe95ef2c9be2e77f3e488cb6b8030ff8a19e8295c87d"
        )
        model = hf.AutoModelForSeq2SeqLM.from_pretrained(
            "opus", dtype=torch.float32, use_safetensors=False
        )
        for layer in (model.model.encoder, model.model.decoder):
            old = layer.embed_positions
            pos = type(old)(2048, old.embedding_dim)
            pos._init_weight()
            torch.testing.assert_close(
                pos.weight[: old.num_embeddings], old.weight, atol=1e-5, rtol=1e-5
            )
            layer.embed_positions = pos
        model.model.encoder.max_source_positions = (
            model.model.decoder.max_target_positions
        ) = model.config.max_position_embeddings = 2048
        model.cuda()
    return model


def encode(s, t):
    if q:
        x = tok.encode(text(s), add_special_tokens=False)
        y = tok.encode(t, add_special_tokens=False) + [tok.eos_token_id]
        return x + y, [-100] * len(x) + y
    z = tok(s, text_target=t, verbose=False)
    return z.input_ids, z.labels


def fit(model, arm, name):
    ids = p["arms"][arm][:]
    random.Random(42).shuffle(ids)
    model.train()
    hf.set_seed(42)
    opt = torch.optim.AdamW(
        (v for v in model.parameters() if v.requires_grad), lr=1e-4 if q else 1e-5
    )
    batch = 4 if q else 1
    losses = []
    for i in range(0, len(ids), batch):
        group = [pairs[str(k)] for k in ids[i : i + batch]]
        count = sum(sum(t != -100 for t in y) for x, y in group)
        opt.zero_grad(set_to_none=True)
        for x, y in group:
            a = torch.tensor([x], device="cuda")
            suffix = sum(t != -100 for t in y) + 1
            limited = q and arm != "full"
            loss = model(
                input_ids=a,
                attention_mask=torch.ones_like(a),
                labels=torch.tensor([y[-suffix:] if limited else y], device="cuda"),
                **({"logits_to_keep": suffix} if limited else {}),
                use_cache=False,
            ).loss
            assert torch.isfinite(loss)
            (loss * (sum(t != -100 for t in y) / count)).backward()
            losses.append(loss.item())
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0, error_if_nonfinite=True)
        opt.step()
        if i % 100 == 0:
            log(name, "fit", i, round(loss.item(), 3))
    save(name + "-loss.json", losses)
    log(name, "trained", len(ids))


for mode in sys.argv[1:]:
    q = mode == "qwen"
    assert mode in ("qwen", "opus")
    tok = hf.AutoTokenizer.from_pretrained(mode, padding_side="left" if q else "right")
    pairs = {k: encode(*v) for k, v in p["train"].items()}
    arms = (
        ["base", "full", "oberhau-excluded", "oberhau-matched"]
        if q
        else list(p["arms"])
    )
    if os.environ.get("DELETIONS_ONLY") == "1":
        assert q and all(
            len(json.load(open(f"qwen-{arm}{suffix}.json"))) == n
            for arm in ("base", "full")
            for suffix, n in [("", 98), ("-cf", 443)]
        )
        arms = arms[2:]
    for arm in arms:
        name = mode + "-" + arm
        cf = q and arm in ("base", "full")
        if (
            Path(name + ".json").exists()
            and len(json.load(open(name + ".json"))) == 98
            and (
                not cf
                or Path(name + "-cf.json").exists()
                and len(json.load(open(name + "-cf.json"))) == 443
            )
        ):
            continue
        log("starting", name)
        model = fresh()
        if arm != "base":
            fit(model, arm, name)
        if q and arm != "base":
            model.save_pretrained(name + "-adapter")
        if q:
            model = model.merge_and_unload(safe_merge=True)
        predict(model, p["dev"], name)
        if cf:
            predict(model, p["cf"], name + "-cf")
        del model
        torch.cuda.empty_cache()
log("DONE")

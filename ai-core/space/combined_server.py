#!/usr/bin/env python3
"""Two independent Fangkuai models served by one small free-tier web process."""
import os
import sys
from pathlib import Path
from threading import Lock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "ai-core"))
import torch
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from huggingface_hub import hf_hub_download
from train import TinyGPT

torch.set_num_threads(1)
app = FastAPI(title="Fangkuai Workshop Dual AI", version="0.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://clrp-0213.github.io"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"],
)

HF_TOKEN = os.getenv("HF_TOKEN", "")
CHAT_REPO = os.getenv("CHAT_MODEL_REPO", "ruomarmenjie/fangkuai-chat")
BUILDER_REPO = os.getenv("BUILDER_MODEL_REPO", "ruomarmenjie/fangkuai-builder")
MODELS = {}
LOCKS = {"chat": Lock(), "builder": Lock()}

class GenerateRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000)
    history: list[dict] = Field(default_factory=list, max_length=12)
    settings: dict = Field(default_factory=dict)
    max_new_tokens: int = Field(default=120, ge=16, le=180)

def load_role(role: str):
    if role in MODELS:
        return MODELS[role]
    repo = CHAT_REPO if role == "chat" else BUILDER_REPO
    filename = "fangkuai-chat-v0.1.pt" if role == "chat" else "fangkuai-builder-v0.1.pt"
    path = hf_hub_download(repo_id=repo, filename=filename, token=HF_TOKEN or None)
    ckpt = torch.load(path, map_location="cpu", weights_only=False)
    cfg, vocab = ckpt["config"], ckpt["vocab"]
    pad = cfg.get("pad_id", cfg["vocab_size"] - 1)
    model = TinyGPT(cfg["vocab_size"], cfg["block_size"], cfg["width"],
                    cfg["heads"], cfg["layers"], pad_id=pad)
    model.load_state_dict(ckpt["model_state"])
    model.eval()
    MODELS[role] = {"model": model, "vocab": vocab,
                    "stoi": {ch: i for i, ch in enumerate(vocab)},
                    "cfg": cfg, "pad": pad, "id": "fangkuai-" + role + "-v0.1"}
    return MODELS[role]

def run_generation(role: str, body: GenerateRequest):
    try:
        state = load_role(role)
    except Exception as exc:
        raise HTTPException(status_code=503, detail="模型权重加载失败：" + str(exc)[:400])
    history = "".join(
        ("用户：" if item.get("role") == "user" else "方块工坊：")
        + str(item.get("text", ""))[:500] + "\n"
        for item in body.history[-6:]
    )
    prefix = history + "用户：" + body.prompt.strip() + "\n方块工坊："
    cfg, vocab, stoi = state["cfg"], state["vocab"], state["stoi"]
    ids = [stoi[ch] for ch in prefix[-cfg["block_size"]:] if ch in stoi] or [0]
    x = torch.tensor([ids], dtype=torch.long)
    generated = []
    with LOCKS[role], torch.no_grad():
        for _ in range(body.max_new_tokens):
            logits = state["model"](x[:, -cfg["block_size"]:])[:, -1, :]
            logits[:, state["pad"]] = float("-inf")
            values, indices = torch.topk(logits, k=min(8, logits.size(-1)), dim=-1)
            probs = torch.softmax(values / 0.85, dim=-1)
            next_id = int(indices.gather(-1, torch.multinomial(probs, 1)).item())
            generated.append(next_id)
            x = torch.cat([x, torch.tensor([[next_id]], dtype=torch.long)], dim=1)
            if vocab[next_id] == "\n":
                break
    reply = "".join(vocab[i] for i in generated).strip()
    if not reply:
        reply = "模型这次没有生成有效文本，可以换一种说法再试。"
    return {
        "action": "reply", "reply": reply, "model": state["id"],
        "is_neural_generation": True,
        "notice": "这是方块工坊自有实验模型的原始生成结果，可能不连贯或错误；尚不具备可靠的模组自动生成能力。"
    }

@app.get("/")
def root():
    return {"service": "fangkuai-dual-ai", "status": "ready", "models": ["chat", "builder"]}

@app.get("/health")
def health():
    result = {"ok": True, "service": "fangkuai-dual-ai", "models": {}}
    for role in ("chat", "builder"):
        try:
            state = load_role(role)
            result["models"][role] = {"loaded": True, "model": state["id"]}
        except Exception as exc:
            result["ok"] = False
            result["models"][role] = {"loaded": False, "error": str(exc)[:300]}
    return result

@app.post("/chat/generate")
def chat_generate(body: GenerateRequest):
    return run_generation("chat", body)

@app.post("/builder/generate")
def builder_generate(body: GenerateRequest):
    return run_generation("builder", body)

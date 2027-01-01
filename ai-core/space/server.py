#!/usr/bin/env python3
"""HTTP inference for Fangkuai Workshop's own tiny model."""
import os
from pathlib import Path
from threading import Lock

import torch
from fastapi import FastAPI, HTTPException, Header
from pydantic import BaseModel, Field
from huggingface_hub import hf_hub_download
from train import TinyGPT

torch.set_num_threads(2)
app = FastAPI(title="Fangkuai Workshop AI", version="0.1.0")
MODEL_REPO_ID = os.getenv("MODEL_REPO_ID", "")
MODEL_FILE = os.getenv("MODEL_FILE", "fangkuai-tiny-v0.1.pt")
MODEL_ID = os.getenv("MODEL_ID", "fangkuai-tiny-v0.1")
MODEL_PATH = Path(os.getenv("MODEL_PATH", "/data/" + MODEL_FILE))
MODEL_REVISION = os.getenv("MODEL_REVISION", "main")
_model = None
_vocab = None
_stoi = None
_cfg = None
_pad = None
_unk = None
_lock = Lock()

class ChatRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=2000)
    history: list[dict] = Field(default_factory=list, max_length=12)
    settings: dict = Field(default_factory=dict)
    max_new_tokens: int = Field(default=180, ge=16, le=320)

def load_model():
    global _model, _vocab, _stoi, _cfg, _pad, _unk
    if _model is not None:
        return
    path = MODEL_PATH
    if not path.exists():
        if not MODEL_REPO_ID:
            raise RuntimeError("模型权重尚未发布。请设置 MODEL_REPO_ID 并运行训练发布工作流。")
        path = Path(hf_hub_download(repo_id=MODEL_REPO_ID, filename=MODEL_FILE, revision=MODEL_REVISION))
    ckpt = torch.load(path, map_location="cpu", weights_only=False)
    _cfg, _vocab = ckpt["config"], ckpt["vocab"]
    _stoi = {ch: i for i, ch in enumerate(_vocab)}
    _pad = _cfg.get("pad_id", _cfg["vocab_size"] - 1)
    _unk = _cfg.get("unk_id", _pad + 1)
    _model = TinyGPT(_cfg["vocab_size"], _cfg["block_size"], _cfg["width"], _cfg["heads"], _cfg["layers"], pad_id=_pad)
    _model.load_state_dict(ckpt["model_state"])
    _model.eval()

@app.get("/health")
def health():
    try:
        load_model()
        return {"ok": True, "service": "fangkuai-own-model", "model": MODEL_ID, "loaded": True, "notice": "随机初始化训练的实验模型，回答能力有限。"}
    except Exception as exc:
        return {"ok": False, "service": "fangkuai-own-model", "loaded": False, "error": str(exc)}

@app.post("/generate")
def generate(body: ChatRequest, authorization: str | None = Header(default=None)):
    expected = os.getenv('API_KEY', '')
    if expected and authorization != 'Bearer ' + expected:
        raise HTTPException(status_code=401, detail='模型服务访问密钥错误。')
    try:
        load_model()
    except Exception as exc:
        raise HTTPException(status_code=503, detail=str(exc))
    history_text = "".join(("用户：" if item.get("role") == "user" else "方块工坊：") + str(item.get("text", ""))[:800] + "\n" for item in body.history[-8:])
    prefix = history_text + "用户：" + body.prompt.strip() + "\n方块工坊："
    ids = [_stoi.get(ch, _unk) for ch in prefix[-_cfg["block_size"]:]]
    if not ids:
        ids = [0]
    x = torch.tensor([ids], dtype=torch.long)
    generated = []
    with _lock, torch.no_grad():
        for _ in range(body.max_new_tokens):
            logits = _model(x[:, -_cfg["block_size"]:])[:, -1, :]
            logits[:, _pad] = float("-inf")
            if _unk < logits.size(-1):
                logits[:, _unk] = float("-inf")
            values, indices = torch.topk(logits, k=min(8, logits.size(-1)), dim=-1)
            probs = torch.softmax(values / 0.85, dim=-1)
            next_id = int(indices.gather(-1, torch.multinomial(probs, 1)).item())
            generated.append(next_id)
            x = torch.cat([x, torch.tensor([[next_id]], dtype=torch.long)], dim=1)
            if _vocab[next_id] == "\n":
                break
    reply = "".join(_vocab[i] for i in generated).strip()
    if not reply:
        reply = "模型这次没有生成有效文本。可以换一种说法再试。"
    return {"action": "reply", "reply": reply, "model": MODEL_ID, "is_neural_generation": True, "notice": "这是方块工坊自有实验模型的原始生成结果，可能不连贯或错误；尚不具备可靠的模组自动生成能力。"}

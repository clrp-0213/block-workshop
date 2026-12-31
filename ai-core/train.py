#!/usr/bin/env python3
"""Train Fangkuai Workshop's tiny decoder-only Transformer from random weights.

This is an educational, CPU-friendly prototype. It does not download pretrained
weights or call a model API. The first checkpoint is intentionally small.
"""
import argparse
import json
import math
import random
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "train.jsonl"
OUT = ROOT / "output"
DEVICE = "cpu"


def load_texts(path):
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            item = json.loads(line)
            text = str(item.get("text", "")).strip()
            if text:
                rows.append(text)
    if not rows:
        raise SystemExit("训练数据为空，请检查 ai-core/data/train.jsonl")
    return rows


class TinyGPT(nn.Module):
    def __init__(self, vocab_size, block_size=128, width=96, heads=4, layers=2):
        super().__init__()
        self.token = nn.Embedding(vocab_size, width)
        self.position = nn.Embedding(block_size, width)
        layer = nn.TransformerEncoderLayer(
            d_model=width, nhead=heads, dim_feedforward=width * 4,
            dropout=0.05, batch_first=True, norm_first=True, activation="gelu"
        )
        self.blocks = nn.TransformerEncoder(layer, num_layers=layers)
        self.norm = nn.LayerNorm(width)
        self.output = nn.Linear(width, vocab_size, bias=False)
        self.output.weight = self.token.weight
        self.block_size = block_size

    def forward(self, ids):
        batch, length = ids.shape
        pos = torch.arange(length, device=ids.device)
        x = self.token(ids) + self.position(pos)[None, :, :]
        mask = torch.triu(torch.ones(length, length, device=ids.device, dtype=torch.bool), diagonal=1)
        x = self.blocks(x, mask=mask)
        return self.output(self.norm(x))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=500)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--block-size", type=int, default=128)
    parser.add_argument("--seed", type=int, default=2027)
    args = parser.parse_args()
    random.seed(args.seed)
    torch.manual_seed(args.seed)

    texts = load_texts(DATA)
    corpus = "\n\n".join(texts)
    chars = sorted(set(corpus))
    stoi = {ch: i for i, ch in enumerate(chars)}
    encoded = torch.tensor([stoi[ch] for ch in corpus], dtype=torch.long)
    if len(chars) < 8 or len(encoded) < args.block_size + 2:
        raise SystemExit("训练语料太少：至少需要 8 个不同字符和 block_size+2 个字符。")

    def batch():
        starts = torch.randint(0, len(encoded) - args.block_size - 1, (args.batch_size,))
        x = torch.stack([encoded[s:s + args.block_size] for s in starts])
        y = torch.stack([encoded[s + 1:s + args.block_size + 1] for s in starts])
        return x, y

    model = TinyGPT(len(chars), block_size=args.block_size).to(DEVICE)
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4, weight_decay=0.01)
    model.train()
    for step in range(1, args.steps + 1):
        x, y = batch()
        logits = model(x)
        loss = F.cross_entropy(logits.reshape(-1, len(chars)), y.reshape(-1))
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        if step == 1 or step % 50 == 0 or step == args.steps:
            print(f"step {step:5d}/{args.steps} | loss {loss.item():.4f}")

    OUT.mkdir(parents=True, exist_ok=True)
    checkpoint = {
        "model_state": model.state_dict(),
        "vocab": chars,
        "config": {"vocab_size": len(chars), "block_size": args.block_size, "width": 96, "heads": 4, "layers": 2},
        "training": {"steps": args.steps, "seed": args.seed, "device": DEVICE, "corpus_chars": len(encoded), "examples": len(texts)},
        "notice": "Randomly initialized model; not pretrained. Prototype only."
    }
    torch.save(checkpoint, OUT / "fangkuai-tiny-v0.1.pt")
    (OUT / "training-report.json").write_text(json.dumps(checkpoint["training"] | {"vocab_size": len(chars), "final_loss": float(loss.item())}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("模型已保存到 ai-core/output/fangkuai-tiny-v0.1.pt")


if __name__ == "__main__":
    main()

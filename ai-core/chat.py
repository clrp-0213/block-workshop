#!/usr/bin/env python3
"""Minimal interactive inference for the trained Fangkuai Tiny model."""
import argparse
from pathlib import Path

import torch
from train import TinyGPT

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default=str(HERE / "output" / "fangkuai-tiny-v0.1.pt"))
    parser.add_argument("--max-new", type=int, default=240)
    args = parser.parse_args()
    path = Path(args.model)
    if not path.exists():
        raise SystemExit("找不到模型文件。请先运行 python train.py 或下载训练产物。")
    ckpt = torch.load(path, map_location="cpu", weights_only=False)
    cfg = ckpt["config"]
    vocab = ckpt["vocab"]
    stoi = {ch: i for i, ch in enumerate(vocab)}
    itos = {i: ch for i, ch in enumerate(vocab)}
    pad_id = cfg.get("pad_id", cfg["vocab_size"] - 1)
    model = TinyGPT(
        cfg["vocab_size"], cfg["block_size"], cfg["width"],
        cfg["heads"], cfg["layers"], pad_id=pad_id
    )
    model.load_state_dict(ckpt["model_state"])
    model.eval()
    print("方块工坊 Tiny（从随机权重训练的实验模型）")
    print("输入 /exit 退出。模型很小，回答可能不准确。")
    while True:
        prompt = input("\n你：").strip()
        if prompt == "/exit":
            break
        formatted = "用户：" + prompt + "\\n方块工坊："
        ids = [stoi.get(ch, 0) for ch in formatted[-cfg["block_size"]:] if ch in stoi]
        if not ids:
            ids = [0]
        x = torch.tensor([ids], dtype=torch.long)
        generated = []
        with torch.no_grad():
            for _ in range(args.max_new):
                context = x[:, -cfg["block_size"]:]
                logits = model(context)[:, -1, :]
                logits[:, pad_id] = float("-inf")
                probs = torch.softmax(logits / 0.9, dim=-1)
                next_id = int(torch.multinomial(probs, 1).item())
                generated.append(next_id)
                x = torch.cat([x, torch.tensor([[next_id]])], dim=1)
                if itos.get(next_id) == "\n":
                    break
        print("方块工坊 Tiny：" + "".join(itos[i] for i in generated))


if __name__ == "__main__":
    main()

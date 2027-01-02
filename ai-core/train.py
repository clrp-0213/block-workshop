#!/usr/bin/env python3
"""Train Fangkuai Workshop's tiny decoder-only Transformer from random weights.

This is an educational CPU prototype. It does not download pretrained weights
or call a model API. Examples are split before training so validation is held out.
"""
import argparse
import copy
import json
import os
import random
from pathlib import Path

import torch
from torch import nn
from torch.nn import functional as F

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "train.jsonl"
OUT = ROOT / "output"
DEVICE = "cpu"
# Avoid CPU thread oversubscription on GitHub's small shared runners.
# Override TORCH_NUM_THREADS when benchmarking a different runner.
torch.set_num_threads(max(1, int(os.environ.get("TORCH_NUM_THREADS", "2"))))
torch.set_num_interop_threads(1)


def load_texts(path):
    """Return (text, loss_start) pairs.

    For instruction examples, the prompt remains visible as context but is not
    treated as the desired completion. Plain knowledge documents are trained
    as ordinary next-character language modelling examples.
    """
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line_no, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise SystemExit(f"JSONL 第 {line_no} 行格式错误：{exc}")
            if item.get("prompt") is not None and item.get("response") is not None:
                prompt = str(item["prompt"]).strip()
                response = str(item["response"]).strip()
                prefix = f"用户：{prompt}\n方块工坊："
                text = prefix + response + "\n"
                loss_start = len(prefix)
            else:
                text = str(item.get("text", "")).strip()
                loss_start = 0
            if text:
                rows.append((text, loss_start))
    if len(rows) < 5:
        raise SystemExit("训练样例少于 5 条，无法可靠划分训练集和验证集。")
    return rows


class TinyGPT(nn.Module):
    def __init__(self, vocab_size, block_size=128, width=96, heads=4, layers=2, pad_id=None):
        super().__init__()
        self.token = nn.Embedding(vocab_size, width, padding_idx=pad_id)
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
        self.pad_id = pad_id

    def forward(self, ids):
        _, length = ids.shape
        pos = torch.arange(length, device=ids.device)
        x = self.token(ids) + self.position(pos)[None, :, :]
        causal_mask = torch.triu(
            torch.ones(length, length, device=ids.device, dtype=torch.bool), diagonal=1
        )
        padding_mask = ids.eq(self.pad_id) if self.pad_id is not None else None
        x = self.blocks(x, mask=causal_mask, src_key_padding_mask=padding_mask)
        return self.output(self.norm(x))


def make_batch(rows, batch_size, block_size, pad_id, rng, unk_id=None, unk_probability=0.0):
    xs, ys = [], []
    for _ in range(batch_size):
        tokens, loss_start = rng.choice(rows)
        # Keep enough prompt context while ensuring a long prompt cannot push
        # the entire answer outside the training window.
        if loss_start >= block_size:
            trim = loss_start - max(8, block_size // 2)
            tokens = tokens[trim:]
            loss_start -= trim
        tokens = tokens[:block_size + 1]
        x = tokens[:-1]
        y = [
            tokens[index + 1] if index + 1 >= loss_start else -100
            for index in range(len(tokens) - 1)
        ]
        if unk_id is not None and unk_probability > 0:
            x = [unk_id if rng.random() < unk_probability else token for token in x]
        x = x + [pad_id] * (block_size - len(x))
        y = y + [-100] * (block_size - len(y))
        xs.append(x)
        ys.append(y)
    return torch.tensor(xs, dtype=torch.long), torch.tensor(ys, dtype=torch.long)


@torch.no_grad()
def evaluate(model, rows, args, pad_id, seed):
    model.eval()
    rng = random.Random(seed)
    losses = []
    for _ in range(args.validation_batches):
        x, y = make_batch(rows, args.batch_size, args.block_size, pad_id, rng)
        logits = model(x)
        loss = F.cross_entropy(
            logits.reshape(-1, logits.size(-1)), y.reshape(-1),
            ignore_index=-100
        )
        losses.append(float(loss.item()))
    model.train()
    return sum(losses) / len(losses)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--steps", type=int, default=2000)
    parser.add_argument("--eval-every", type=int, default=500)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--block-size", type=int, default=256)
    parser.add_argument("--validation-batches", type=int, default=12)
    parser.add_argument("--seed", type=int, default=2027)
    parser.add_argument("--data", type=Path, default=DATA)
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("--model-name", default="fangkuai-tiny-v0.2")
    parser.add_argument("--width", type=int, default=96)
    parser.add_argument("--heads", type=int, default=4)
    parser.add_argument("--layers", type=int, default=2)
    parser.add_argument("--learning-rate", type=float, default=3e-4)
    args = parser.parse_args()
    if args.steps < 1 or args.batch_size < 1 or args.block_size < 8 or args.eval_every < 1:
        raise SystemExit("steps、batch-size 必须为正数，block-size 至少为 8。")

    random.seed(args.seed)
    torch.manual_seed(args.seed)
    texts = load_texts(args.data)
    indices = list(range(len(texts)))
    random.Random(args.seed).shuffle(indices)
    val_count = max(1, round(len(indices) * 0.1))
    val_indices = set(indices[:val_count])
    train_texts = [text for i, text in enumerate(texts) if i not in val_indices]
    val_texts = [text for i, text in enumerate(texts) if i in val_indices]

    chars = sorted(set("".join(text for text, _ in texts)))
    stoi = {ch: i for i, ch in enumerate(chars)}
    pad_id = len(chars)
    unk_id = pad_id + 1
    train_rows = [([stoi[ch] for ch in text], loss_start) for text, loss_start in train_texts]
    val_rows = [([stoi[ch] for ch in text], loss_start) for text, loss_start in val_texts]
    vocab_size = len(chars) + 2

    model = TinyGPT(vocab_size, block_size=args.block_size, width=args.width,
                    heads=args.heads, layers=args.layers, pad_id=pad_id).to(DEVICE)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.learning_rate, weight_decay=0.01)
    rng = random.Random(args.seed + 1)
    model.train()
    initial_val_loss = evaluate(model, val_rows, args, pad_id, args.seed + 2)
    best_val_loss = initial_val_loss
    best_step = 0
    best_state = copy.deepcopy(model.state_dict())

    for step in range(1, args.steps + 1):
        x, y = make_batch(train_rows, args.batch_size, args.block_size, pad_id, rng, unk_id, 0.01)
        logits = model(x)
        loss = F.cross_entropy(
            logits.reshape(-1, vocab_size), y.reshape(-1), ignore_index=-100
        )
        optimizer.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        optimizer.step()
        if step == 1 or step % 50 == 0 or step == args.steps:
            print(f"step {step:5d}/{args.steps} | train loss {loss.item():.4f}")
        if step % args.eval_every == 0 or step == args.steps:
            current_val_loss = evaluate(model, val_rows, args, pad_id, args.seed + 100 + step)
            print(f"step {step:5d}/{args.steps} | validation loss {current_val_loss:.4f}")
            if current_val_loss < best_val_loss:
                best_val_loss = current_val_loss
                best_step = step
                best_state = copy.deepcopy(model.state_dict())

    model.load_state_dict(best_state)
    final_val_loss = best_val_loss
    args.output.mkdir(parents=True, exist_ok=True)
    training = {
        "steps": args.steps,
        "seed": args.seed,
        "device": DEVICE,
        "examples_total": len(texts),
        "examples_train": len(train_texts),
        "examples_validation": len(val_texts),
        "vocab_size": vocab_size,
        "block_size": args.block_size,
        "width": args.width,
        "heads": args.heads,
        "layers": args.layers,
        "unk_id": unk_id,
        "initial_validation_loss": initial_val_loss,
        "final_validation_loss": final_val_loss,
        "best_step": best_step,
    }
    checkpoint = {
        "model_state": model.state_dict(),
        "vocab": chars,
        "config": {
            "vocab_size": vocab_size, "block_size": args.block_size,
            "width": args.width, "heads": args.heads, "layers": args.layers,
            "pad_id": pad_id, "unk_id": unk_id
        },
        "training": training,
        "notice": "Randomly initialized model; not pretrained. Character-level experimental model. Instruction prompts are context-only and loss is applied to assistant responses; plain knowledge text is trained normally. Unknown input characters map to UNK."
    }
    torch.save(checkpoint, args.output / (args.model_name + ".pt"))
    (args.output / "training-report.json").write_text(
        json.dumps(training, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print("模型已保存到 " + str(args.output / (args.model_name + ".pt")))
    print(f"验证集 loss：{initial_val_loss:.4f} -> {final_val_loss:.4f}")


if __name__ == "__main__":
    main()

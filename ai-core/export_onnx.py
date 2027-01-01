#!/usr/bin/env python3
"""Export one Fangkuai checkpoint for private, in-browser ONNX inference."""
import argparse
import json
from pathlib import Path

import torch
from torch import nn
from train import TinyGPT

class LastValidLogits(nn.Module):
    def __init__(self, model, pad_id):
        super().__init__()
        self.model = model
        self.pad_id = pad_id

    def forward(self, input_ids):
        ids = input_ids.to(torch.long)
        logits = self.model(ids)
        valid = ids.ne(self.pad_id).to(torch.int64).sum(dim=1).clamp(min=1) - 1
        return logits.gather(1, valid.view(-1, 1, 1).expand(-1, 1, logits.size(-1))).squeeze(1)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--checkpoint", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    ckpt = torch.load(args.checkpoint, map_location="cpu", weights_only=False)
    cfg, vocab = ckpt["config"], ckpt["vocab"]
    pad_id = cfg.get("pad_id", cfg["vocab_size"] - 1)
    model = TinyGPT(cfg["vocab_size"], cfg["block_size"], cfg["width"],
                    cfg["heads"], cfg["layers"], pad_id=pad_id)
    model.load_state_dict(ckpt["model_state"])
    model.eval()
    wrapper = LastValidLogits(model, pad_id).eval()
    dummy = torch.full((1, cfg["block_size"]), pad_id, dtype=torch.int32)
    dummy[0, 0] = 0
    args.output.mkdir(parents=True, exist_ok=True)
    target = args.output / "model.onnx"
    torch.onnx.export(
        wrapper, dummy, str(target),
        input_names=["input_ids"], output_names=["logits"],
        opset_version=17, do_constant_folding=True,
        dynamic_axes=None,
        dynamo=False,
    )
    import onnx
    graph = onnx.load(str(target))
    onnx.checker.check_model(graph)
    metadata = {
        "vocab": vocab,
        "pad_id": pad_id,
        "unk_id": cfg.get("unk_id", pad_id + 1),
        "block_size": cfg["block_size"],
        "model_name": args.checkpoint.stem,
        "training_notice": ckpt.get("notice", "Experimental randomly initialized model."),
    }
    (args.output / "vocab.json").write_text(
        json.dumps(metadata, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8"
    )
    print(f"Exported and validated {target} ({target.stat().st_size} bytes)")
if __name__ == "__main__":
    main()

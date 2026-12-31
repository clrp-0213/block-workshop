#!/usr/bin/env python3
"""Model architecture shared with the Fangkuai Tiny training job."""
import torch
from torch import nn

class TinyGPT(nn.Module):
    def __init__(self, vocab_size, block_size=128, width=96, heads=4, layers=2, pad_id=None):
        super().__init__()
        self.token = nn.Embedding(vocab_size, width, padding_idx=pad_id)
        self.position = nn.Embedding(block_size, width)
        layer = nn.TransformerEncoderLayer(d_model=width, nhead=heads, dim_feedforward=width * 4, dropout=0.05, batch_first=True, norm_first=True, activation="gelu")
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
        mask = torch.triu(torch.ones(length, length, device=ids.device, dtype=torch.bool), diagonal=1)
        padding = ids.eq(self.pad_id) if self.pad_id is not None else None
        return self.output(self.norm(self.blocks(x, mask=mask, src_key_padding_mask=padding)))

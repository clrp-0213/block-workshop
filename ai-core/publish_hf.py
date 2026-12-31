#!/usr/bin/env python3
"""Publish Fangkuai's own checkpoint and inference service to Hugging Face.

Requires HF_TOKEN with write access and HF_MODEL_REPO / HF_SPACE_REPO repo IDs.
No third-party model is downloaded or used.
"""
import os
from pathlib import Path
from huggingface_hub import HfApi

root = Path(__file__).resolve().parent
model_repo = os.environ["HF_MODEL_REPO"]
space_repo = os.environ["HF_SPACE_REPO"]
token = os.environ["HF_TOKEN"]
checkpoint = root / "output" / "fangkuai-tiny-v0.1.pt"
if not checkpoint.exists():
    raise SystemExit(f"Missing checkpoint: {checkpoint}")
api = HfApi(token=token)
api.create_repo(model_repo, repo_type="model", private=False, exist_ok=True)
api.upload_file(path_or_fileobj=str(checkpoint), path_in_repo="fangkuai-tiny-v0.1.pt", repo_id=model_repo, repo_type="model", commit_message="Publish Fangkuai Tiny checkpoint")
api.create_repo(space_repo, repo_type="space", space_sdk="docker", private=False, exist_ok=True)
api.add_space_variable(repo_id=space_repo, key="MODEL_REPO_ID", value=model_repo)
model_key = os.getenv("FANGKUAI_MODEL_KEY", "")
if not model_key:
    raise SystemExit("FANGKUAI_MODEL_KEY is required to protect the public inference Space.")
api.add_space_secret(repo_id=space_repo, key="API_KEY", value=model_key)
api.upload_folder(folder_path=str(root / "space"), repo_id=space_repo, repo_type="space", commit_message="Deploy Fangkuai own-model inference service")
print(f"Published own model: {model_repo}")
print(f"Published inference Space: {space_repo}")

---
title: Fangkuai Workshop AI
emoji: 🧱
colorFrom: purple
colorTo: blue
sdk: docker
app_port: 7860
pinned: false
---

# 方块工坊自有模型推理服务

此 Space 只运行方块工坊自己训练的权重，不调用外部聊天模型。模型文件由 GitHub Actions 训练工作流上传到独立 Hugging Face Model 仓库，再由 `MODEL_REPO_ID` 下载。

当前 `fangkuai-tiny-v0.1` 是极小型字符级实验模型，生成质量有限；不是成熟通用 AI。

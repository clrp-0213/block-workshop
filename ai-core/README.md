# 方块工坊 Tiny：自有模型实验

方块工坊第一版自有神经网络已训练成功。它使用 PyTorch Transformer，权重从随机初始化开始，不下载 Qwen、Llama、Gemini 或其他预训练权重，也不调用第三方聊天模型 API。

## 训练

GitHub Actions 工作流：Train Fangkuai Tiny (CPU)。运行结束后下载 Artifact fangkuai-tiny-v0.1，包含模型权重和训练报告。默认使用 GitHub 标准 CPU runner；免费额度受 GitHub 规则限制。

## 云端推理部署

按 DEPLOY.md 设置 Hugging Face Write Token、HF_MODEL_REPO 和 HF_SPACE_REPO 两个 Actions Variables。重新运行训练工作流后，它会自动发布方块工坊自己的模型权重和 Docker 推理服务。之后将 Space 地址设置为 Cloudflare Worker Secret FANGKUAI_MODEL_URL 并重新部署 Worker。

## 重要限制

- 当前模型只有两层 Transformer、96 维、字符级 tokenizer，训练语料 139 条；这是神经网络模型，但不是成熟通用聊天模型。
- 它能从权重中采样生成文字，输出仍可能乱码、重复或错误；不能承诺稳定生成完整可用模组。
- 网站会把聊天请求转发给这个自有推理服务，不会回退到第三方 AI。
- Java、基岩版和 C++ 项目生成仍需各自独立模板、版本适配、编译和游戏内测试。
- 训练语料记录开发知识和原创案例，不复制热门模组源码、贴图或专有资源。外部资料必须遵守许可证。

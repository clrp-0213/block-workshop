# 方块工坊自有 AI 云端部署

## 自动发布

1. 在 Hugging Face 创建一个账号并生成具有 **Write** 权限的 Access Token。
2. 在 GitHub 仓库 Settings → Secrets and variables → Actions 中添加 Secret：`HF_TOKEN`。
3. 添加 GitHub Actions Secret：`FANGKUAI_MODEL_KEY`（自己生成一串长随机密码）。
4. 添加两个 Actions Variables：`HF_MODEL_REPO`（例如 `你的账号/fangkuai-tiny-model`）和 `HF_SPACE_REPO`（例如 `你的账号/fangkuai-ai`）。这两个仓库由训练工作流自动创建，Space 使用 Docker SDK。
5. 重新运行 **Train Fangkuai Tiny (CPU)**。训练成功后会把方块工坊自己的 `.pt` 权重上传到 Model 仓库，并把 FastAPI 推理服务上传到 Space，同时自动配置模型仓库和 API_KEY。
6. Space 首次构建完成后，地址为 `https://你的账号-fangkuai-ai.hf.space`（以 Space 页面实际地址为准）。
7. 在 Cloudflare Worker 设置 Secret：`FANGKUAI_MODEL_URL`（Space 地址）和 `FANGKUAI_MODEL_KEY`（与 GitHub Secret 相同）；然后重新部署 Worker。

## 安全与费用

- 运行的是方块工坊自己的 checkpoint，不是 Hugging Face 提供的聊天模型。
- Hugging Face 免费 CPU Space 可能休眠、冷启动或受免费资源限制；不能保证永久免费或始终在线。
- GitHub Actions 免费额度也有限。工作流不会自动购买算力。
- 不要把 `HF_TOKEN`、GitHub Token 或 Worker 访问密码写入网页、代码或公开仓库。

## 当前模型能力

`fangkuai-tiny-v0.1` 只有两层、96 维、字符级 Transformer，语料规模很小。部署后它确实会通过神经网络采样生成文字，但输出可能乱码、重复或错误。它只是第一版自有模型，不是能稳定完成复杂对话和自动编写完整模组的成熟模型。模组生成必须经过独立工程生成器、版本校验和实际构建测试。

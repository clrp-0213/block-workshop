# 方块工坊双 AI 模型部署

网站内有两个真正分开的模型角色：

- **聊天 AI**：使用 `ai-core/data/train.jsonl` 训练，产物名 `fangkuai-chat-v0.1.pt`。
- **模组制作 AI**：使用 `ai-core/data/builder.jsonl` 训练，产物名 `fangkuai-builder-v0.1.pt`。

它们由 GitHub Actions 的两个独立 matrix job 从随机权重开始训练，分别保存权重和训练报告。不会共享 checkpoint，也不会把聊天模型改名冒充制作模型。

## 训练

每次修改 `ai-core/**` 会自动触发训练；也可以在 GitHub Actions 中手动运行 **Train Fangkuai AI Models (CPU)**。成功后会看到两个独立 Artifacts：

- `fangkuai-chat-model`
- `fangkuai-builder-model`

下载后，每个 artifact 里的模型权重和 `training-report.json` 分开保存。当前训练任务只生成并保存两个模型文件，不会自动发布到 Hugging Face。

## 自动发布两个推理服务（可选）

在 GitHub 仓库 Settings → Secrets and variables → Actions 中配置：

**Secrets**
- `HF_TOKEN`：具有创建仓库、上传文件和管理 Space 变量/密钥权限的 Hugging Face Token。
- `FANGKUAI_MODEL_KEY`：网站 Worker 与两个推理服务之间的访问密码（也可以稍后分别配置不同密钥）。

**Variables**
- `CHAT_HF_MODEL_REPO`：聊天模型仓库，例如 `你的账号/fangkuai-chat-model`。
- `BUILDER_HF_MODEL_REPO`：制作模型仓库，例如 `你的账号/fangkuai-builder-model`。
- `CHAT_HF_SPACE_REPO`：聊天推理 Space，例如 `你的账号/fangkuai-chat-api`。
- `BUILDER_HF_SPACE_REPO`：制作推理 Space，例如 `你的账号/fangkuai-builder-api`。

配置齐全后，训练工作流会在各自模型训练成功后，分别创建私有 Model 仓库和 Docker Space，上传对应权重和服务代码，并设置 Space 所需变量与密钥。若未配置这些值，训练仍会完成并保留两个独立 Artifact，但不会发布服务。

两个 Space 都使用 `ai-core/space` 中的 FastAPI 服务代码，但分别加载不同权重：

| Space | MODEL_ID | MODEL_FILE | MODEL_REPO_ID |
|---|---|---|---|
| 聊天服务 | `fangkuai-chat-v0.1` | `fangkuai-chat-v0.1.pt` | 聊天模型权重仓库 |
| 制作服务 | `fangkuai-builder-v0.1` | `fangkuai-builder-v0.1.pt` | 制作模型权重仓库 |

两个 Space 分别设置相同或各自独立的 `API_KEY`。服务代码会根据 `MODEL_FILE` 下载对应仓库里的 checkpoint。

## Worker 配置

部署 `cloud-worker` 后，分别设置：

- `CHAT_MODEL_URL`：聊天 Space 的地址。
- `BUILDER_MODEL_URL`：制作 Space 的地址。
- `CHAT_MODEL_KEY`：可选，聊天 Space 的 API_KEY；未设置时回退到 `FANGKUAI_MODEL_KEY`。
- `BUILDER_MODEL_KEY`：可选，制作 Space 的 API_KEY；未设置时回退到 `FANGKUAI_MODEL_KEY`。
- `WORKBENCH_ACCESS_KEY`：网站调用 Worker 的访问密码。
- 原有编译功能需要的 GitHub 仓库和令牌配置仍按 Worker 原说明设置。

网页主聊天只调用 `/chat/generate`；确认需求后制作按钮才调用 `/builder/generate`。Worker 的 `/health` 会分别报告两个模型地址是否配置。

## 重要限制

- 当前两套模型都是小型、字符级、随机初始化 Transformer，训练语料规模有限；拆开意味着职责和权重独立，不代表已经具备成熟能力。
- 模型输出可能乱码、重复或生成错误 JSON。制作 AI 当前用于独立分析制作任务；网页实际导出的工程仍由现有模板生成器创建，不能把模型的文本回复说成已经生成可运行代码。
- GitHub Actions 免费 CPU 运行时间有限；Hugging Face 免费 Space 可能休眠或冷启动，不能保证永久免费或始终在线。
- 不要把任何 Token、访问密码或密钥提交到公开仓库或发到聊天里。

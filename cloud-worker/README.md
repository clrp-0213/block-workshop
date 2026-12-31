# 方块工坊云端服务

方块工坊由 GitHub Pages 网站和 Cloudflare Worker 构建网关组成。AI 模型正在单独建设为方块工坊自有模型。

## 自有 AI 的当前状态

- 已加入从随机初始化权重开始训练的 Tiny Transformer 原型，代码位于仓库 `ai-core/`。
- 训练不下载 Qwen、Llama、Gemini 等预训练权重，也不调用这些模型的 API。
- 可以通过 GitHub Actions 的 **Train Fangkuai Tiny (CPU)** 手动训练，并下载模型权重 Artifact。
- 这是很小的实验模型，尚不能可靠聊天或生成模组；目前尚未部署自有推理服务。
- Worker 已停止调用 Workers AI，避免把第三方模型冒充为方块工坊自有模型。

## GitHub 构建令牌

在 GitHub 创建 Fine-grained personal access token，只授权仓库 `clrp-0213/block-workshop`：
- **Contents：Read and write**
- **Actions：Read and write**

不要把令牌放进网页代码，也不要提交到仓库。

## 部署 Worker（Windows / macOS / Linux）

先安装 Node.js 20 或更新版本，然后在终端进入仓库的 `cloud-worker` 文件夹：

```bash
npm install
npx wrangler login
npx wrangler secret put GITHUB_TOKEN
npx wrangler secret put WORKBENCH_ACCESS_KEY
npm run deploy
```

按提示分别粘贴 GitHub 令牌和你自己设置的一串工作台访问密码。两个值只存放在 Cloudflare Worker Secret 中。

部署完成后，终端会显示 Worker 地址，例如：

`https://block-workshop-build-api.<你的账号>.workers.dev`

如果 Pages 域名发生变化，修改 `wrangler.toml` 的 `ALLOWED_ORIGIN` 后重新部署。

## 当前限制

- 模组构建网关仍可处理 GitHub Actions 构建任务。
- AI 聊天接口暂时返回“自有模型训练中”，不会偷偷回退到第三方模型。
- 自有模型推理 API、网站聊天接入、模型评测和更大规模的合法训练数据仍待完成。
- 当前 Java 云端 JAR 构建目标仍为 Minecraft 1.21.1 + Fabric。
- 基岩版 Add-On 和 LeviLamina C++ 尚未接入这条云端构建流水线。
- GitHub Actions 免费分钟数受账号和仓库类型限制；额度用完后等待恢复，不会自动购买算力。

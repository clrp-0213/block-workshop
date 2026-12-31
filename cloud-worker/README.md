# 方块工坊云端服务

方块工坊由两部分组成：
- Cloudflare Worker：负责接收网站请求、调用云端 AI、提交 GitHub Actions 构建任务和下载 JAR。
- Cloudflare Workers AI：在 Cloudflare 云端运行开源 Qwen 模型。玩家不需要在本地安装或运行模型。

## 1. 创建 GitHub 访问令牌

在 GitHub 创建 Fine-grained personal access token，只授权仓库 `clrp-0213/block-workshop`：
- **Contents：Read and write**
- **Actions：Read and write**

不要把这个令牌放进网页代码，也不要提交到仓库。

## 2. 方块工坊自己的云端 AI

项目使用 Cloudflare Workers AI，默认模型为 `@cf/qwen/qwen3.8-27b`。模型在云端运行，Worker 通过 `env.AI.run()` 调用。模型选择和系统提示词由方块工坊后端管理，玩家无需提供任何模型 API Key。

`cloud-worker/wrangler.toml` 已包含：
```toml
[ai]
binding = "AI"
```

在 Cloudflare 控制台确认账号已开通 Workers AI。当前官方免费额度为每天 10,000 Neurons；Workers Free 超出额度后会停止后续 AI 推理。Workers Paid 超出免费额度的用量按官方费率计费。具体额度、模型可用性和价格可能变化：
https://developers.cloudflare.com/workers-ai/platform/pricing/

模型说明和接入方式：
https://developers.cloudflare.com/workers-ai/get-started/workers-wrangler/

## 3. 部署 Worker（Windows / macOS / Linux）

先安装 Node.js 20 或更新版本，然后在终端进入仓库的 `cloud-worker` 文件夹：

```bash
npm install
npx wrangler login
npx wrangler secret put GITHUB_TOKEN
npx wrangler secret put WORKBENCH_ACCESS_KEY
npm run deploy
```

按提示分别粘贴 GitHub 令牌和你自己设置的一串工作台访问密码。两个值都只存放在 Cloudflare Worker Secret；不要把密码或令牌发到聊天里。

部署完成后，终端会显示 Worker 地址，例如：

`https://block-workshop-build-api.<你的账号>.workers.dev`

如果 Pages 域名发生变化，修改 `wrangler.toml` 的 `ALLOWED_ORIGIN` 后重新部署。

## 4. 连接网页

打开方块工坊，在右侧“云端编译设置”填写 Worker 地址和工作台访问密码。之后即可在聊天框使用方块工坊 AI。

## 5. 当前范围和限制

- AI 当前负责自然语言需求收集、逐步确认平台/版本/加载器、制作计划和基础物品/方块清单。
- 目前尚未实现任意复杂玩法代码的自动生成、沙箱测试和编译失败后的自动修复；不要把制作计划误认为已经完成的模组代码。
- 当前云端 JAR 构建只支持 Minecraft 1.21.1 + Fabric。
- 单次项目 ZIP 上传上限为 8 MB。
- 基岩版 Add-On 和 LeviLamina C++ 仍使用原有工程生成流程，尚未接入这条云端构建流水线。
- GitHub Actions 必须启用，并允许 `workflow_dispatch`。
- 如果要公开给其他玩家使用，还需要增加用户登录、限流、滥用防护和项目隔离。

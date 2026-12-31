# 方块工坊云端编译 API

这是独立部署在 Cloudflare Workers 的轻量 API。真正的 Gradle 编译在 GitHub Actions runner 中执行，Worker 负责安全地提交构建请求、查询状态和把构建产物中的 JAR 解包返回。

## 1. GitHub 权限

创建一个 fine-grained personal access token，只授权仓库 `clrp-0213/block-workshop`：
- Contents: Read and write
- Actions: Read and write

不要把这个 token 放进网页代码或提交到 GitHub。

## 2. 配置 AI（自然语言需求解析）\n\n在 Google AI Studio 创建 Gemini API Key：\n\nhttps://aistudio.google.com/apikey\n\n在 Worker 目录执行：\n\n```bash\nnpx wrangler secret put GEMINI_API_KEY\n```\n\n当前默认模型为 Gemini 3.8 Flash，可通过 GEMINI_MODEL 环境变量修改。免费额度是否可用取决于 Google 对你的项目/账号的资格和实时限额；不要启用付费账单，除非你明确愿意付费。AI 会把自然语言需求拆解为基础物品/方块清单；复杂玩法代码生成仍在后续开发。\n\n## 3. 部署 Worker

在电脑上安装 Node.js 20+，进入 `cloud-worker`：

```bash
npm install
npx wrangler login
npx wrangler secret put GITHUB_TOKEN
npm run deploy
```

按提示粘贴 GitHub token。部署完成后会得到 Worker 地址，例如 `https://block-workshop-build-api.<你的账号>.workers.dev`。

如果 Pages 使用了不同域名，请修改 wrangler.toml 中的 ALLOWED_ORIGIN 后重新部署。

## 4. 网页连接

在方块工坊的“云端编译 API 地址”中填入 Worker 地址。网页会把当前生成的 Fabric 项目 ZIP 发送到 Worker。Worker 创建一次性 Git 分支并触发 cloud-build.yml。GitHub Actions 编译完成后，网页轮询状态，并通过 Worker 下载真正的 JAR。

## 限制与安全

- 第一阶段只接通 Minecraft 1.21.1 + Fabric。
- 单次上传限制 8 MB；构建在 GitHub Actions 上运行。
- GitHub token 仅保存在 Worker Secret。
- GitHub Actions 构建产物保留 7 天。
- 这是构建服务，不是自然语言 AI 代码生成器；AI 自动改代码需要另接模型服务和密钥。不要在前端放模型 API Key。
- 本项目仓库需启用 GitHub Actions，并允许 workflow_dispatch。

## 对话式需求收集

玩家不需要先填写版本表单。先在网页聊天框描述模组想法，AI 会结合上下文逐步确认 Java 版/基岩版、游戏版本和适用的加载器；每轮优先只问一个关键问题。基本信息明确后才整理基础物品/方块清单、核心功能说明和制作步骤。网页会展示 AI 制作计划，并把最近 60 条聊天消息保存在当前浏览器的项目历史中，重新打开项目可恢复对话。

注意：这是需求收集和基础清单规划，不代表已经实现完整的任意 Java 玩法代码生成、自动修复或全加载器构建支持。

# 方块工坊云端编译 API

这是方块工坊的云端服务：Worker 接收网页请求、提交 GitHub Actions 构建任务、查询状态，并从构建产物中提取真正的 JAR 返回给网页。

## 1. 创建 GitHub 访问令牌

在 GitHub 创建 Fine-grained personal access token，只授权仓库 `clrp-0213/block-workshop`：

- **Contents：Read and write**
- **Actions：Read and write**

不要把这个令牌放进网页代码，也不要提交到仓库。

## 2. 配置 AI 模型

在 Google AI Studio 创建 Gemini API Key：

https://aistudio.google.com/apikey

网页可选 `gemini-3.5-flash-lite`（默认，轻量）或 `gemini-3.8-flash`。AI 会结合最近对话和已有项目清单，持续更新基础物品/方块。注意：模型 API 是否有免费额度取决于 Google 账号和项目；模型调用可能产生费用。复杂玩法的任意 Java 代码生成、自动修复和多轮代码代理仍需继续开发。

Gemini API 需要 API Key；免费额度和可用资格由 Google 按账号/项目决定，不保证所有账号都能使用。**不要为了这个项目启用付费账单，除非你明确愿意承担费用。** 免费层级的具体使用和数据处理条件以 Google AI Studio 页面为准。

## 3. 部署 Worker（Windows / macOS / Linux）

先安装 Node.js 20 或更新版本，然后在终端进入仓库的 `cloud-worker` 文件夹：

```bash
npm install
npx wrangler login
npx wrangler secret put GITHUB_TOKEN
npx wrangler secret put GEMINI_API_KEY
npx wrangler secret put WORKBENCH_ACCESS_KEY
npm run deploy
```

按提示分别粘贴 GitHub 令牌、Gemini API Key 和你自己设置的一串工作台访问密码。三个值都只存放在 Cloudflare Worker Secret；访问密码需要在网页右侧输入，网页只保存在你当前浏览器。不要把密码发给别人。

部署完成后，终端会显示 Worker 地址，例如：

`https://block-workshop-build-api.<你的账号>.workers.dev`

如果 Pages 域名发生变化，修改 `wrangler.toml` 的 `ALLOWED_ORIGIN` 后重新部署。

## 4. 连接网页

打开方块工坊，在右侧填写“云端服务地址”和“工作台访问密码”。之后：

1. 在中间输入自然语言需求，AI 会拆解成基础物品/方块。
2. 你可以继续手动修改物品和方块。
3. 点击“云端编译并下载 JAR”。
4. 网页提交项目到 GitHub Actions，等待真实 Gradle 编译；构建日志显示在右侧面板。
5. 编译成功后，Worker 从 Actions 产物中提取 JAR 并触发下载。

## 当前范围和限制

- 当前云端构建只支持 Minecraft 1.21.1 + Fabric。
- 单次项目 ZIP 上传上限为 8 MB。
- GitHub Actions 构建产物保留 7 天。
- 基岩版 Add-On 和 LeviLamina C++ 仍使用原有工程生成流程，尚未接入这条云端构建流水线。
- AI 当前生成的是物品/方块设计清单，不是任意复杂玩法代码；后续还要扩展完整代码生成和构建失败后的自动修复。
- 仓库需要启用 GitHub Actions，并允许 `workflow_dispatch`。
- 个人使用时请勿把 Worker 地址公开传播；如要开放给其他人，需要补充登录、限流和防滥用措施。

# 方块工坊云端服务

网站由 GitHub Pages、Cloudflare Worker 构建网关和方块工坊自有模型推理服务组成。

## 发布自有模型

完整步骤见 ai-core/DEPLOY.md。

1. GitHub Actions 添加 Secret：HF_TOKEN（Hugging Face Write Token）和 FANGKUAI_MODEL_KEY（自设的长随机密码）。
2. 添加 Actions Variables：HF_MODEL_REPO、HF_SPACE_REPO，格式均为 账号/仓库名。
3. 运行 Train Fangkuai Tiny (CPU)。工作流会训练模型并可选发布 checkpoint 与 Docker Space。
4. 将 Space 的实际 URL 设置为 Cloudflare Worker Secret：FANGKUAI_MODEL_URL。
5. 发布脚本会自动将模型仓库 ID 和 API_KEY 写入 Space；Worker 与 Space 使用同一个 FANGKUAI_MODEL_KEY。
6. 在 cloud-worker 目录运行以下命令（按提示粘贴对应值）：

```bash
npm install
npx wrangler login
npx wrangler secret put GITHUB_TOKEN
npx wrangler secret put WORKBENCH_ACCESS_KEY
npx wrangler secret put FANGKUAI_MODEL_URL
npx wrangler secret put FANGKUAI_MODEL_KEY
npm run deploy
```

GITHUB_TOKEN 使用仅授权当前仓库 Contents Read/Write、Actions Read/Write 的 Fine-grained token；FANGKUAI_MODEL_KEY 必须与 GitHub Actions Secret 和 Space 的 API_KEY 相同。

Worker 的 /generate 只转发到配置的方块工坊自有模型，不调用 Workers AI 或第三方聊天模型。未配置时会明确返回未连接。

## GitHub 构建令牌

Fine-grained token 仅授权仓库 clrp-0213/block-workshop：Contents Read and write；Actions Read and write。不要把令牌写进网页或提交到仓库。

## 当前支持范围

- 网站聊天：连接方块工坊自己的实验神经网络；没有配置推理服务时会提示未连接。
- Java：当前云端 JAR 流程仅支持 Minecraft 1.21.1 + Fabric。
- 基岩版：网站可导出基础 BP/RP Add-On 模板为 .mcaddon；高级实体、动画和脚本功能需要进一步适配和测试。
- LeviLamina C++：当前提供源码工程模板，尚未实现自动注册全部游戏对象。
- 免费 Hugging Face CPU Space 可能休眠或冷启动；GitHub Actions 免费额度也有限，不能保证永久免费或始终在线。

# 方块工坊 AI 免费试运行部署（Render）

这一步只需要在 Render 页面点几下，不需要写代码。

## 1. 打开创建页面

打开：https://dashboard.render.com/blueprints

用 GitHub 登录 Render。免费版可先试用，不需要信用卡。选择 **New Blueprint Instance**，连接仓库：

- 仓库：`clrp-0213/block-workshop`
- 分支：`main`
- 配置文件：`render.yaml`

Render 会读取仓库里的配置，准备创建一个名为 `fangkuai-dual-ai` 的免费 Python 服务。区域设为 Singapore。

## 2. 填入 Hugging Face Token

创建服务时，Render 会要求填写 `HF_TOKEN`。

请在 Render 的输入框里粘贴你之前自己创建并保存在日记里的 Hugging Face Token。**不要把 Token 发到聊天里，也不要写进 GitHub 文件。**

然后点击 **Deploy Blueprint**。

## 3. 等待部署

首次部署需要下载 PyTorch 和两个私有模型文件，可能需要几分钟。

部署完成后，Render 会给出一个网址，类似：

`https://fangkuai-dual-ai.onrender.com`

打开这个网址后面加上 `/health`：

`https://你的服务网址/health`

正常时会显示 chat 和 builder 两个模型都已加载。首次访问可能要等待服务启动和模型下载。

## 4. 把网址填回方块工坊

打开：https://clrp-0213.github.io/block-workshop/

右侧找到 **方块工坊自有 AI 服务设置**，把 Render 给你的服务网址填入“双模型服务地址”，不要在末尾加 `/health`。保存后，聊天 AI 和模组制作 AI 就会分别请求自己的接口。

## 免费版限制

- Render 免费实例只有 512 MB 内存；PyTorch 启动可能比较吃内存。如果部署因内存不足失败，需要再换更轻的推理实现。
- 15 分钟没有访问会休眠；再次访问大约需要一分钟唤醒。
- 免费实例可能重启，不能保证一直在线。
- 两个模型仍是独立权重和独立接口，但共用一个免费服务进程。
- 目前它们仍是小型实验模型，能否正常回复和实际制作模组，必须分别测试；模型回复不等于已经生成可运行的模组。

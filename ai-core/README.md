# 方块工坊 Tiny：自有模型实验

这是方块工坊自己的第一个模型训练实验。模型使用 PyTorch 的 Transformer 结构，**权重从随机数初始化**，训练脚本不会下载 Qwen、Llama、Gemini 或其他预训练权重，也不会调用模型 API。

## 免费训练

仓库的 GitHub Actions 中有手动工作流：**Train Fangkuai Tiny (CPU)**。

1. 打开仓库 GitHub 页面。
2. 进入 **Actions**。
3. 选择 **Train Fangkuai Tiny (CPU)**。
4. 点击 **Run workflow**，首次选择 300 steps。
5. 运行结束后，在本次工作流页面底部的 Artifacts 下载 `fangkuai-tiny-v0.1`。

它使用 GitHub 提供的标准 CPU runner，不需要你自己的电脑有显卡，也不需要绑定模型 API。GitHub Actions 的免费分钟数受账号和仓库类型限制；如果额度用完就等待额度恢复，不会自动购买算力。

## 本地训练（可选）

需要 Python 3.11 和 PyTorch CPU：

```bash
cd ai-core
python -m pip install -r requirements.txt
python train.py --steps 300
python chat.py
```

## 重要限制

- 当前是极小型字符级语言模型，只有两层 Transformer，目的是验证“从零初始化、用项目语料训练并保存自有权重”的完整流程。新增案例能提供模组功能知识素材，但 59 条样例远不足以训练出能稳定生成完整模组的模型。
- 当前训练语料扩展到 88 条项目自写的中文 Minecraft 开发样例，其中新增 29 条热门模组案例与功能拆解，并补充 29 条面向真实开发任务的问答样例，涵盖 Create、JEI、Applied Energistics 2、Farmer's Delight、Sodium、Lithium、Xaero's Minimap、Jade、Waystones、Terralith、Botania、GeckoLib、AppleSkin、Iron Chests、Simple Voice Chat 和 Litematica 等；新增机器、电力、Boss、宠物、世界生成、技能树、任务、GUI、网络同步、配置、基岩版实体/方块/脚本与打包等开发问答。语料记录的是功能结构、实现思路和开发检查项，不是复制这些模组的源码、贴图或专有资源。它会出现乱码、重复、错误和不连贯内容，**暂时不能可靠地生成可用模组**。
- 这不是已经接入网站的 AI，也不是完整聊天助手。当前产物是模型权重和训练报告；网站接入、持续收集合法训练数据、评测和迭代是后续阶段。
- GitHub Actions 产物保留 30 天。请下载并自行保存权重文件。
- 只把有权使用的资料加入训练集；第三方文档、代码和数据集要检查许可证与条款。
- 任何构建或代码执行功能都应在隔离环境中运行，不能让模型直接执行任意命令。

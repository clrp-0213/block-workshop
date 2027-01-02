# 方块工坊官方技术资料索引

本目录记录用于核对 Minecraft 模组开发事实的公开官方文档入口。这里只保存来源与学习主题，不批量复制文档全文。加入训练集前应重新核对目标版本、许可证与网站条款。

## Java Edition

- Fabric 文档总览：https://docs.fabricmc.net/
  - 适合学习 Fabric Loader、Fabric API、Loom、注册、事件、网络、渲染和数据生成。
- Fabric 1.21.1 首个物品教程：https://github.com/FabricMC/fabric-docs/blob/main/versions/1.21.1/develop/items/first-item.md
  - 物品注册、模型、贴图与名称。
- Fabric 1.21.1 首个方块教程：https://github.com/FabricMC/fabric-docs/blob/main/versions/1.21.1/develop/blocks/first-block.md
  - 方块和对应物品注册、资源文件。
- Fabric 1.21.1 数据生成：https://github.com/FabricMC/fabric-docs/blob/main/versions/1.21.1/develop/data-generation/setup.md
  - 配方、进度、标签、模型、语言和战利品等 JSON 资源生成。
- NeoForge 1.21.1 入门：https://docs.neoforged.net/docs/1.21.1/gettingstarted/
  - Java 21、Gradle 工程、构建与运行测试环境。

## Bedrock Edition

- Minecraft Bedrock Creator Documentation：https://learn.microsoft.com/en-us/minecraft/creator/?view=minecraft-bedrock-stable
  - 官方 Add-On、资源包、行为包、实体、方块和脚本文档入口。
- Resource Pack 入门：https://learn.microsoft.com/en-us/minecraft/creator/documents/resourcepack?view=minecraft-bedrock-stable
  - 资源包目录、manifest、贴图和资源加载。
- Behavior Pack 入门：https://learn.microsoft.com/en-us/minecraft/creator/documents/behaviorpack
  - 行为包目录、实体行为和行为包与资源包的关联。
- Creator Learning Journey：https://learn.microsoft.com/en-us/minecraft/creator/documents/learningjourneyguide?view=minecraft-bedrock-stable
  - Add-On 学习路线与主题教程。

## 使用原则

- Fabric、Forge、NeoForge 和 Bedrock 是不同开发目标，不混用代码或包结构。
- 任何示例都要标记具体 Minecraft 版本；官方 stable 文档也可能随时间更新。
- 以目标版本的官方 API reference 和实际构建结果为准。
- 如果文档版本与项目目标版本不一致，先查版本迁移说明，再决定是否采用。


## 本项目新增的角色学习资料（原创整理）

- `chat-playbook.md`：聊天 AI 的对话行为、澄清策略、纠错与真实进度沟通。
- `builder-playbook.md`：制作 AI 的任务结构、功能拆分、客户端/服务端与工程工作流。
- `fabric-java-1.21.1.md`：Java Fabric 1.21.1 工程、注册、事件、网络、资源和构建。
- `bedrock-1.21.80.md`：基岩版行为包、资源包、manifest、Script API 和版本边界。
- `testing-and-review.md`：静态检查、构建、游戏内测试和兼容性验收。
- `../../public-models/modding-reference.json`：浏览器端按关键词检索的紧凑参考条目，供两个模型按需读取。

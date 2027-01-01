# Minecraft 双平台知识库

本知识库由方块工坊的聊天 AI 与模组制作 AI 共用。两者通过同一个浏览器端检索函数查询，不会把一个模型冒充成另一个模型。

## 数据范围

| 资料 | 覆盖 |
|---|---:|
| Java 版物品 | 1,333 |
| Bedrock 版物品 | 1,815 |
| Java 版方块 | 1,060 |
| Bedrock 版方块 | 1,261 |
| Java 版合成配方 | 1,470 |
| Java 版附魔 | 42 |
| Java 版实体名称 | 181 |
| Bedrock 版实体 | 122 |
| Java 版生物群系 | 64 |
| Java 版状态效果 | 39 |
| 通用机制主题 | 19 |

数据版本明确标记为 Java Edition 1.21.1 与 Bedrock Edition 1.21.80。它不是所有历史版本或未来版本的全集。

## 知识主题

- 游戏模式、世界、区块、种子、坐标、昼夜与天气
- 主世界、下界、末地和传送门
- 生物、实体、生成、驯服、繁殖、掉落
- 物品、武器、工具、盔甲、耐久、堆叠、食物
- 方块、硬度、爆炸抗性、碰撞、状态、掉落
- 合成、烧炼、酿造、锻造和其他配方
- 附魔、药水和状态效果
- 红石、电路、活塞、自动化
- 战斗、伤害、护甲、投射物
- 指令、命令方块、函数和计分板
- 生物群系、地形、矿石和结构
- 村民、职业、交易和袭击
- 资源包、模型、贴图、动画、粒子、声音和语言
- Java 模组：Fabric、Forge、NeoForge、Gradle、注册、事件、资源与数据
- Bedrock 附加包：BP、RP、manifest、实体/方块 JSON、Script API
- 服务器、多人游戏、存档、数据、性能与故障排查

## 两个 AI 如何使用

- 聊天 AI：回答 Minecraft 问题、解释机制、协助选择平台/版本、分析错误。
- 模组制作 AI：查询同一份知识，形成 Java 模组或 Bedrock Add-On 的实现计划、文件结构和检查清单。
- 检索会根据玩家输入匹配中英文物品/方块/生物名称、部分属性、配方和机制主题。
- 明确识别 Java 或 Bedrock 时，会优先筛选对应平台数据。

## 数据来源

- PrismarineJS minecraft-data Java 1.21.1：<https://github.com/PrismarineJS/minecraft-data/tree/master/data/pc/1.21.1>
- PrismarineJS minecraft-data Bedrock 1.21.80：<https://github.com/PrismarineJS/minecraft-data/tree/master/data/bedrock/1.21.80>
- Minecraft 1.21.1 简体中文语言资产：<https://github.com/InventivetalentDev/minecraft-assets/tree/1.21.1/assets/minecraft/lang>
- Bedrock 官方资源包文档：<https://learn.microsoft.com/en-us/minecraft/creator/documents/resourcepack?view=minecraft-bedrock-stable>
- Bedrock 官方行为包文档：<https://learn.microsoft.com/en-us/minecraft/creator/documents/behaviorpack?view=minecraft-bedrock-stable>

## 重要限制

1. 不同版本的物品、方块、配方、命令和 API 可能变化。生成代码前必须确认准确版本。
2. Java 模组与 Bedrock Add-On 是不同技术体系，不能直接互相复制代码或 JSON。
3. 数据集字段是参考资料，不代表数据库记录覆盖物品的全部游戏行为。
4. 知识检索能提供依据，但不会自动让小型实验模型具备可靠推理能力。模型回答仍需验证；模组必须经过构建、导入和游戏内测试。
5. 当前浏览器模型仍是小型实验模型，知识库扩展不等于模型已经达到成熟助手水平。

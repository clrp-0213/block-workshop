# Minecraft Bedrock 1.21.80 Add-On 工程参考

**适用范围：** Bedrock 1.21.80。行为包（BP）和资源包（RP）是不同职责的包，不能使用 Java Fabric 的项目结构或类库。

## 包职责
- 行为包保存实体行为、物品/方块行为、配方、战利品、生成规则等游戏逻辑数据。
- 资源包保存纹理、模型、声音、动画、渲染控制器和语言等视觉/音频资源。
- 需要视觉与行为配合时，两个包通过 manifest dependencies 正确关联。

## manifest.json
1.21.80 目标默认使用已验证的 manifest format_version 2 结构。header 应有名称、描述、唯一 UUID、版本数组和 min_engine_version；modules 中每个模块有独立 UUID、类型和版本。BP/RP 依赖要引用对方的 UUID 和版本。不要把面向 1.21.110+ Preview 的 manifest v3 写法误用于 1.21.80。

## 原生 JSON 优先
先判断需求能否由原生组件、事件、状态、permutations、配方、loot tables 等数据驱动机制实现。原生 JSON 足够时，不要为了简单效果额外引入 Script API。所有 JSON 文件都要校验 format_version、identifier、组件和目标版本兼容性。

## Script API
当 JSON 无法表达动态逻辑时，才在行为包添加 script module、入口文件和 @minecraft/server 依赖。依赖版本必须与目标游戏版本和 API 类型定义匹配。稳定 API 与 Beta API 区别对待；Beta API 需要实验开关，且不保证向后兼容。不要从最新版本文档复制 API 后直接声称兼容 1.21.80。

## 资源绑定
行为定义引用的 identifier、资源包中的纹理键、geometry、animation、render controller 和语言条目必须互相匹配。检查 UUID、依赖方向、文件名、路径大小写和资源引用。

## 验证
检查所有 JSON 可解析、UUID 不重复、manifest 依赖存在、脚本入口真实存在、模块依赖版本正确。导入 1.21.80 测试世界，启用对应包，观察内容日志。没有在游戏中导入测试时，只能报告静态检查结果。

## 官方资料
- [1.21.80 创作者更新说明](https://github.com/MicrosoftDocs/minecraft-creator/blob/main/creator/Documents/Update1.21.80.md)
- [行为包入门](https://learn.microsoft.com/en-us/minecraft/creator/documents/behaviorpack?view=minecraft-bedrock-stable)
- [资源包入门](https://learn.microsoft.com/en-us/minecraft/creator/documents/resourcepack?view=minecraft-bedrock-stable)
- [manifest 参考](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/addonsreference/packmanifest?view=minecraft-bedrock-stable)
- [Script API 版本说明](https://learn.microsoft.com/en-us/minecraft/creator/documents/scripting/versioning?view=minecraft-bedrock-stable)

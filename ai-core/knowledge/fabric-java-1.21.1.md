# Java Fabric 1.21.1 工程参考

**适用范围：** Minecraft Java Edition 1.21.1、Fabric Loader / Fabric API。项目必须固定 mappings、Loader、Fabric API、Loom 和 Gradle 版本；不能把不同版本教程中的代码拼接使用。此项目当前模板使用 Yarn mappings，官方文档示例若使用 Mojang mappings，必须先做映射转换。

## 工程结构
- `settings.gradle`、`build.gradle`、`gradle.properties`：Gradle 工程和版本配置。
- `src/main/java`：通用及服务端可用 Java 代码。
- `src/client/java` 或项目约定的 client source set：客户端专用代码（具体由构建配置决定）。
- `src/main/resources/fabric.mod.json`：模组 ID、版本、依赖、环境和 entrypoints。
- `assets/<modid>`：语言、模型、贴图、声音等资源。
- `data/<modid>`：配方、标签、战利品表等数据资源。

Fabric Loader 通过 fabric.mod.json 识别模组。main 入口通常实现 ModInitializer；client 入口通常实现 ClientModInitializer。不要把只存在于客户端的类从服务端可加载的公共入口引用。

## 注册物品与方块
注册必须在正确初始化阶段完成，并使用命名空间唯一的 Identifier。物品、方块及方块物品需要彼此一致的注册 ID。资源文件需匹配注册 ID：模型、贴图、语言键、方块状态和模型引用不能缺项。不要仅创建 JSON 文件就声称注册完成。

## 事件与游戏逻辑
优先使用 Fabric API 提供的事件和回调，只有没有合适公开 hook 时才评估 mixin。事件注册应在初始化流程中完成，避免每 tick 重复注册监听器。客户端输入、HUD、渲染放在客户端代码；影响生物、物品、方块世界状态的权威逻辑应在服务端执行。

## 网络与多人
客户端不能单方面决定服务器世界状态。自定义 payload 需注册类型与 codec，并在接收端校验玩家、距离、状态和参数。客户端发起意图，服务端验证后更新状态，再按需要同步给客户端。防止重复触发、恶意参数和不同步。

## 数据与资源
资源路径区分大小写。语言文件需包含正确 translation key。配方、标签、战利品等 JSON 必须符合 1.21.1 的 schema。生成数据时确保数据生成入口和 Gradle 配置一致。

## 构建与调试
使用 JDK 21。至少运行 `./gradlew build`；构建成功只证明编译与资源处理通过，不等于游戏内行为正确。进一步在目标版本 Fabric 环境启动客户端/专用服务器，检查 latest.log、注册错误、资源加载、网络和 tick 行为。

## 官方资料
- [Fabric 1.21.1 创建项目](https://github.com/FabricMC/fabric-docs/blob/main/versions/1.21.1/develop/getting-started/creating-a-project.md)
- [Fabric 1.21.1 项目结构](https://github.com/FabricMC/fabric-docs/blob/main/versions/1.21.1/develop/getting-started/project-structure.md)
- [Fabric 1.21.1 物品注册](https://github.com/FabricMC/fabric-docs/blob/main/versions/1.21.1/develop/items/first-item.md)
- [Fabric 1.21.1 事件](https://github.com/FabricMC/fabric-docs/blob/main/versions/1.21.1/develop/events.md)
- [Fabric 1.21.1 自动化测试](https://github.com/FabricMC/fabric-docs/blob/main/versions/1.21.1/develop/automatic-testing.md)

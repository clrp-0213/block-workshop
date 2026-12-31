# 方块工坊 Java 云端编译入口

把方块工坊生成的 Java Fabric 工程 ZIP 上传到本目录（incoming/）。

步骤：
1. 在方块工坊选择 Java 版，生成模组工程 ZIP。
2. 打开仓库的 incoming/ 上传页面，把 ZIP 上传并提交更改。
3. GitHub Actions 会自动编译。
4. 打开仓库的 Actions，进入最新的 “Compile uploaded Minecraft mod ZIP” 运行。
5. 在页面底部 Artifacts 下载 fangkuai-java-mod-jar，解压后得到 .jar。

当前支持：Minecraft 1.21.1 + Fabric + Java 21。
此流程使用 GitHub Actions 免费额度；不是即时在线服务，编译需要等待任务完成。


隐私提醒：当前仓库为公开仓库，上传的 ZIP 和其中源码会公开可见。请只上传允许公开的测试工程，不要上传密码、密钥或私人项目。

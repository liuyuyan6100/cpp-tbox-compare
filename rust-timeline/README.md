# rust-timeline · Rust 日志重构

沿 [cpp-tbox 第 2 笔](https://github.com/cpp-main/cpp-tbox/commit/b41d72a9de73922549a864f54a719bfbed935f3d) 的提交顺序，观察一条日志如何采集调用位置、传递等级并输出。第 2 笔用 Record 和 Sink 表达日志记录及其接收接口，示例提供控制台实现。

[另一种语言的同期实现](../timeline/) · [编译与交叉部署](BUILD.md)

## 本机实验

在 Linux 或 WSL 使用 GNU Make、Python 3.9+、GNU coreutils 和支持版本 4 锁文件的 Rust 稳定工具链（含 Cargo）以及系统链接器。本机实验不需要树莓派，构建无需下载第三方源码。

```bash
make compile
make run
make test
.build/native/stage-2/compare levels
.build/native/stage-2/info levels
```

运行示例时，先看到 origin，再看到 relay，两条日志正文均为 value=7。两个 levels 命令都应输出 Info、Debug、Trace。

## 阅读顺序

[日志模块](src/log.rs) 定义 Record、Sink 和 record!。[示例](examples/compare.rs) 注入控制台接收器，[集成测试](tests/contract.rs) 使用内存接收器。

## 先看一次日志经过哪些边界

| 问题 | C++ | Rust |
|---|---|---|
| 谁知道业务含义 | 调用方选等级和正文 | examples/compare.rs 的 origin、relay |
| 谁提供来源 | base/include/tbox/log.h 的调用宏 | src/log.rs 的 record! 在调用处取文件和行号 |
| 消息怎么传递 | LogPrintfFunc 接收多个参数及可变参数 | Record 把来源、等级和借用的格式化参数放在一起 |
| 谁决定输出位置 | 链接时由使用者提供函数实现 | 由调用方传入实现 Sink 的接收器 |
| 怎么验证替换成本 | 教学接收器负责输出 | examples 使用控制台，tests 使用内存，库不依赖两者 |

这一步只做来源记录，不追踪上层业务链。Rust 显式传入函数标识，可能误填。Record 只在同步调用时借用参数，异步存储需要重新决定所有权。内置输出策略留到出现相关需求时再讨论。


## 版本和部署

见[仓库首页](../README.md)。本目录可独立编译。部署请查阅 [BUILD.md](BUILD.md)，显式指定自己的 SSH 主机。

## 许可

本项目以 [cpp-tbox](https://github.com/cpp-main/cpp-tbox) 的日志行为为对照，Rust 实现按 [MIT](LICENSE) 发布。

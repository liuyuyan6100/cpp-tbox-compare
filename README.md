# rust-timeline · Rust 日志重构

沿 [cpp-tbox 第 4 笔](https://github.com/cpp-main/cpp-tbox/commit/ddde19bc6482993a26b773b4237497667bdddd00) 的提交顺序，观察一条日志如何采集调用位置、传递等级并输出。第 4 笔增加执行标记与撤销提示。

[另一种语言的同期实现](https://github.com/liuyuyan6100/cpp-timeline/tree/stage-0004) · [编译与交叉部署](BUILD.md)

## 本机实验

在 Linux 或 WSL 使用 GNU Make、Python 3.9+、GNU coreutils 和支持版本 4 锁文件的 Rust 稳定工具链（含 Cargo）以及系统链接器。本机实验不需要树莓派，构建无需下载第三方源码。

```bash
make compile
make run
make test
.build/native/stage-4/compare levels
.build/native/stage-4/info levels
```

运行示例时，先看到 origin，再看到 relay，两条日志正文均为 value=7。默认配置输出 Info、Debug、Trace，关闭调试等级后只输出 Info。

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

## 第 3 笔增加编译期裁剪

保留六个等级和输出接口。模块名允许缺省，接收器决定如何显示空值。Rust 不复刻 C++ 的预处理警告。Cargo 的 debug-log 和 trace-log 决定调用是否保留，关闭的调用不求值格式参数。测试分别检查默认、仅 Debug 和只到 Info 的配置。

## 第 4 笔增加两个入口

tag! 复用 Trace，undo! 复用 Warn。只关闭 Trace 时仍有撤销提示。上游还增加了 C 语言链接声明，本工程只对齐日志行为，不提供可变参数的 C ABI。


## 版本和部署

日常开发使用 main。固定实验用 stage-0002、stage-0003、stage-0004 标签。各标签保留对应阶段的构建方式，分步编译在 C++ 第 2 笔引入。对照时选择同一个标签。阶段编号按上游提交顺序排列，公开仓库从经过整理的源码快照起步。

`make pi` 只构建 ARM64 应用包，需要额外的交叉工具链。`make deploy DEPLOY_HOST=pi-lab` 会连接指定主机并替换此项目已登记的部署目录，详情见 [BUILD.md](BUILD.md)。请使用自己的 SSH 别名。

## 许可

本项目以 [cpp-tbox](https://github.com/cpp-main/cpp-tbox) 的日志行为为对照，Rust 实现按 [MIT](LICENSE) 发布。

# cpp-tbox-compare

从 [cpp-tbox](https://github.com/cpp-main/cpp-tbox) 的日志接口开始，逐笔看 C++ 如何演进，用 Rust 实现同一功能，再用一组输入核对两端行为。阶段编号来自上游的固定提交顺序，个人学习进度以 main 为准。

| 目录 | 从哪里开始 |
|---|---|
| [timeline](timeline/) | 读 C++ 原始头文件、示例接收器和 [GNU Make 编译规则](timeline/mk/exe_common.mk) |
| [rust-timeline](rust-timeline/) | 读 Rust 的 [Record 与 Sink](rust-timeline/src/log.rs)、Cargo 配置和示例 |
| [tests](tests/) | 跑同一组输入，比较两种程序实际打印的日志 |

## 第一次运行

使用 Linux 或 WSL、GNU Make 4.2+、GNU coreutils、支持 C++11 的 g++、Python 3.9+ 和支持 v4 锁文件的 Rust 稳定工具链。工具放在 PATH 即可。项目没有第三方 Rust 包依赖。

```bash
git clone https://github.com/liuyuyan6100/cpp-tbox-compare.git
cd cpp-tbox-compare
make test
```

`make compare` 编译两端并做跨语言测试。`make test` 另跑各自的测试和 C++ 增量编译实验。要看一次调用的原始输出，执行 `make run`。预期依次出现 origin、relay，正文都是 value=7。

```bash
make -C timeline objects       # C++ 只编译对象
make -C timeline link          # C++ 按依赖链接
make -C rust-timeline test     # Rust 默认和关闭默认特性的两组测试
```

另有可选的 `make pi`。须另备 ARM64 交叉工具链和 Rust 目标标准库。两边均支持通过 TOOLCHAIN_DIR 指定工具链。根目录任务不连接设备，部署需在各子工程显式指定 SSH 主机。

## 如何接着学

日常改动在 main 或自己的学习分支完成。每笔一起提交 C++、Rust、测试和笔记。完成一笔后再为自己的结果打阶段标签。参考标签是独立核对点，不代表学习者完成了对应练习。

| 版本 | 训练目标 | 默认版与 info 版的 levels 输出条数 |
|---|---|---|
| `stage-0002` | 采集来源，保留分步和增量编译 | 3 / 3 |
| `reference/stage-0003` | 缺省模块名、Debug 与 Trace 编译期裁剪 | 3 / 1 |
| `reference/stage-0004` | 执行标记与撤销提示 | 3 / 1，另测 marks |

第 3 笔参考提交的父提交是第 2 笔。第 4 笔参考提交接在第 3 笔后。下面的命令只看变化，不会切换当前源码。

```bash
git fetch origin --tags
git diff stage-0002 reference/stage-0003 -- timeline/base rust-timeline/src
git diff reference/stage-0003 reference/stage-0004 -- timeline/demo rust-timeline/src tests
```

自己实现时可先运行 `git switch -c learn/0003`，再写代码并执行 `make test`。若要采用参考实现，在干净的学习分支执行 `git cherry-pick reference/stage-0003`，保留并核对自己的改动；学到第 4 笔后再接第 4 笔。合并回 main 时避免重复应用同一笔。不要整目录覆盖已有工作。

旧工程的六个公开快照原样保存在 `archive/cpp/stage-0002` 至 `archive/cpp/stage-0004` 和 `archive/rust/stage-0002` 至 `archive/rust/stage-0004`。它们用于查阅原始历史，C++ 早期快照的构建规则和当前实现不同。

## 许可

新增代码使用 [MIT](LICENSE)。上游 cpp-tbox 的代码和构建思路保留 [Hevake Lee 的许可和署名](timeline/LICENSE)。

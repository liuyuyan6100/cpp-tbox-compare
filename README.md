# cpp-timeline · C++ 原生构建

沿 [cpp-tbox 第 4 笔](https://github.com/cpp-main/cpp-tbox/commit/ddde19bc6482993a26b773b4237497667bdddd00) 的提交顺序，观察一条日志如何采集调用位置、传递等级并输出。第 4 笔增加执行标记与撤销提示。

[另一种语言的同期实现](https://github.com/liuyuyan6100/rust-timeline/tree/stage-0004) · [编译与交叉部署](BUILD.md)

## 本机实验

在 Linux 或 WSL 使用 GNU Make、Python 3.9+、GNU coreutils 和支持 C++11 的 g++。本机实验不需要树莓派，构建无需下载第三方源码。

```bash
make compile
make run
make test
.build/native/stage-4/compare levels
.build/native/stage-4/info levels
```

运行示例时，先看到 origin，再看到 relay，两条日志正文均为 value=7。默认配置输出 Info、Debug、Trace，关闭调试等级后只输出 Info。

## 阅读顺序

先读 [日志头文件](base/include/tbox/log.h)，再读 [调用点](demo/compare.cpp) 和 [接收器](demo/receiver.cpp)。

## 版本和部署

日常开发使用 main。固定实验用 stage-0002、stage-0003、stage-0004 标签。各标签保留对应阶段的构建方式，分步编译在 C++ 第 2 笔引入。对照时选择同一个标签。阶段编号按上游提交顺序排列，公开仓库从经过整理的源码快照起步。

`make pi` 只构建 ARM64 应用包，需要额外的交叉工具链。`make deploy DEPLOY_HOST=pi-lab` 会连接指定主机并替换此项目已登记的部署目录，详情见 [BUILD.md](BUILD.md)。请使用自己的 SSH 别名。

## 许可

原作者 Hevake Lee 的 cpp-tbox 代码及构建规则遵循 [上游 MIT 许可](LICENSE)。本仓库新增的示例与构建支持也按 [MIT](LICENSE-MIT) 发布。

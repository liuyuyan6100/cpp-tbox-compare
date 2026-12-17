# cpp-timeline · C++ 原生构建

沿 [cpp-tbox 第 4 笔](https://github.com/cpp-main/cpp-tbox/commit/ddde19bc6482993a26b773b4237497667bdddd00) 的提交顺序，观察一条日志如何采集调用位置、传递等级并输出。第 4 笔增加执行标记与撤销提示。

[另一种语言的同期实现](../rust-timeline/) · [编译与交叉部署](BUILD.md)

## 本机实验

在 Linux 或 WSL 使用 GNU Make、Python 3.9+、GNU coreutils 和支持 C++11 的 g++。本机实验不需要树莓派，构建无需下载第三方源码。

```bash
make objects
make link
make test-incremental
make run
make test
.build/native/stage-4/compare levels
.build/native/stage-4/info levels
```

运行示例时，先看到 origin，再看到 relay，两条日志正文均为 value=7。默认配置输出 Info、Debug、Trace，关闭调试等级后只输出 Info。

## 阅读顺序

先读 [日志头文件](base/include/tbox/log.h)，再读 [调用点](demo/compare.cpp) 和 [接收器](demo/receiver.cpp)。

## 版本和部署

见[仓库首页](../README.md)。本目录可独立编译。部署请查阅 [BUILD.md](BUILD.md)，显式指定自己的 SSH 主机。

## 许可

原作者 Hevake Lee 的 cpp-tbox 代码及构建规则遵循 [上游 MIT 许可](LICENSE)。本仓库新增的示例与构建支持也按 [MIT](LICENSE-MIT) 发布。

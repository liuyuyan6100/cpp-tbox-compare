# cpp-timeline · C++ 原生构建

沿 [cpp-tbox 第 2 笔](https://github.com/cpp-main/cpp-tbox/commit/b41d72a9de73922549a864f54a719bfbed935f3d) 的提交顺序，观察一条日志如何采集调用位置、传递等级并输出。第 2 笔仅有日志声明，接收器由示例提供。

[另一种语言的同期实现](https://github.com/liuyuyan6100/rust-timeline/tree/stage-0002) · [编译与交叉部署](BUILD.md)

## 本机实验

在 Linux 或 WSL 使用 GNU Make、Python 3.9+、GNU coreutils 和支持 C++11 的 g++。本机实验不需要树莓派，构建无需下载第三方源码。

```bash
make objects       # 编译 4 个对象文件
make link          # 链接 3 个可执行程序
make compile       # 未改输入时无重编
make test-incremental
make run
make test
.build/native/stage-2/compare levels
.build/native/stage-2/info levels
```

运行示例时，先看到 origin，再看到 relay，两条日志正文均为 value=7。两个 levels 命令都应输出 Info、Debug、Trace。

## 阅读顺序

先读 [日志头文件](base/include/tbox/log.h)，再读 [调用点](demo/compare.cpp) 和 [接收器](demo/receiver.cpp)。

构建从 [顶层 Makefile](Makefile) 进入 [demo/Makefile](demo/Makefile)，再复用 [对象及链接规则](mk/exe_common.mk)。compare 和 info 分别编译入口，三个程序共享 receiver.o。可读 `.build/native/stage-2/obj/compare.o.d` 查看头文件依赖。

| 修改 | 重新编译 | 重新链接 |
|---|---|---|
| site.cpp | site.o | site |
| compare.cpp | compare.o、info.o | compare、info |
| receiver.cpp | receiver.o | 所有 |
| log.h | 全部四个 | 所有 |


## 版本和部署

日常开发使用 main。固定实验用 stage-0002、stage-0003、stage-0004 标签。各标签保留对应阶段的构建方式，分步编译在 C++ 第 2 笔引入。对照时选择同一个标签。阶段编号按上游提交顺序排列，公开仓库从经过整理的源码快照起步。

`make pi` 只构建 ARM64 应用包，需要额外的交叉工具链。`make deploy DEPLOY_HOST=pi-lab` 会连接指定主机并替换此项目已登记的部署目录，详情见 [BUILD.md](BUILD.md)。请使用自己的 SSH 别名。

## 许可

原作者 Hevake Lee 的 cpp-tbox 代码及构建规则遵循 [上游 MIT 许可](LICENSE)。本仓库新增的示例与构建支持也按 [MIT](LICENSE-MIT) 发布。

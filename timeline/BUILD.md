# C++ 时间线 · 第 2 笔编译说明

从本目录启动。Makefile、build_env.mk、build.sh 和本页是本地构建支持。历史功能版本见 README.md。编译不需要课程工程、另一种语言的源码、Git 历史或网络。

## 第 2 笔分步编译

从工程根目录执行，使用 Linux、GNU Make 4.2+、GNU coreutils、g++ 和 Python 3.9+。源码基线为 [cpp-tbox b41d72a9](https://github.com/cpp-main/cpp-tbox/commit/b41d72a9de73922549a864f54a719bfbed935f3d)。本笔的原始头文件只声明日志接口。示例接收器留在 demo 中，暂不产生 libtbox_base.a。

```bash
make print                 # 查看编译器、目录和对象列表
make -n objects            # 预览需要执行的命令
make objects               # 只编译，生成四个 .o 及对应的 .o.d
make link                  # 链接三个程序，缺少对象时自动补编
make run                   # 运行 compare，输出 origin 和 relay
make test                  # 检查日志来源与等级
make compile               # 完整增量构建，刚才的输入未变，应无 CXX 和 LINK
make test-incremental      # 自动在临时目录演示各类改动
```

顶层 Makefile 读取 build_env.mk，进入 demo/Makefile，再引入 mk/exe_common.mk。规则参考上游的 [exe_common.mk](https://github.com/cpp-main/cpp-tbox/blob/d8b173aea7c69327ab493edebe5ae2103c6c207e/mk/exe_common.mk)，保留第 2 笔的文件名和运行输出。Make 以时间戳判断源码和头文件变化，以参数签名跟踪编译和链接选项。更换同一路径下的工具链后可用 `make -B compile` 强制重建。

| 改动 | 重编对象 | 重新链接 |
|---|---|---|
| 无 | 无 | 无 |
| demo/site.cpp | site.o | site |
| demo/compare.cpp | compare.o、info.o | compare、info |
| demo/receiver.cpp | receiver.o | 三个程序 |
| base/include/tbox/log.h | 全部四个 | 三个程序 |
| 仅 LDFLAGS 变化 | 无 | 三个程序 |

`info.o` 对应带 `-DBUILD_LOG_LEVEL=3` 的 compare.cpp。第 2 笔尚未实现等级过滤，运行两个程序的 levels 模式都应看到三条。G++ 的 `-MMD -MP -MF` 写入头文件依赖，Make 的 `-include` 会在下一次读取。

```bash
cat .build/native/stage-2/obj/compare.o.d
touch demo/site.cpp        # 只更新时间戳，不改文件内容
make -n compile            # 先预测变化
make compile               # 观察 CXX 和 LINK
make compile               # 再次运行应跳过编译与链接
```

只想生成一个程序时运行 `make site`、`make compare` 或 `make info`。日常无需清理。

## 一条命令部署

```bash
make pi       # 源码有变化时先生成树莓派整包
make deploy DEPLOY_HOST=pi-lab  # 先在 SSH 中配置自己的主机别名
```

也支持 `./build.sh deploy` 和 `make pi deploy`。deploy 只读取当前阶段的 ARM64 整包及对应的 .sha256。不会自动编译，不会把本机版本或其他阶段的包传到板上。修改源码后请重新执行 make pi。

公开版未预设主机。请设置 DEPLOY_HOST，必要时通过 DEPLOY_SSH 选择 SSH 客户端。需要 ARM64 Raspberry Pi OS 或 Debian、Linux renameat2、Python 3.9 以上及 sha256sum。无需 sudo。部署只试运行，无后台服务。

板端固定目录为 `~/cpp-tbox-lab/cpp`。本机先查包摘要，板端验证设备、摘要、文件清单和架构，再试运行，成功后原子切换该目录。保留另一个语言及 full 目录。两个工程可以独立部署，请在比较前确认阶段相同。现有目录有未登记文件或已修改文件时会停止。成功切换后会清理该目录的旧版本。要恢复早期阶段，使用相应提交的整包重新部署。

在树莓派运行

```bash
cd ~/cpp-tbox-lab/cpp
./run.sh check
./run.sh
./run.sh levels
```

## 手动解压部署

在工程根目录运行 `make pi` 或 `./build.sh pi`。GNU Make 调用本机 Python 3、GNU tar、gzip 和项目工具链。默认 `make` 生成本机包，`make TOOLCHAIN_BIN_PREFIX=aarch64-linux-gnu-` 与 `make pi` 相同。

| 目标 | 输出 |
|---|---|
| make compile | 只编译至 .build |
| make rootfs | 在 dist 中整理运行目录 |
| make package | 整理运行目录并生成 .tar.gz 和 .sha256 |
| make clean | 清理本项目全部平台和阶段的 .build，包括编译缓存，保留 dist |
| make distclean | 清理本项目全部平台和阶段的 .build 与 dist |

`.build` 与 `dist` 是生成目录，个人文件请放在其他位置。清理不会连接或修改树莓派。单独执行 rootfs 后，已有压缩包仍为上次打包的版本，需要新包时用 package 或 pi。

当前阶段的交付目录为 `dist/aarch64-linux-gnu/stage-2/`。目录中有 rootfs 和对应的压缩包。只需传输压缩包，另附 .sha256 可在板上验证传输。应用位于 `rootfs/opt/cpp-timeline-stage-2/`，包含 bin、run.sh、VERSION、SHA256SUMS。归档从 opt 层开始，两个工程可以解压到同一目录各自运行。

在树莓派用户目录新建空文件夹，放入这两个文件后在该文件夹执行

```bash
sha256sum -c cpp-timeline-stage-2-aarch64-linux-gnu.tar.gz.sha256
tar -xzf cpp-timeline-stage-2-aarch64-linux-gnu.tar.gz
cd opt/cpp-timeline-stage-2
./run.sh check
./run.sh
./run.sh levels
```

C++ 另有 `./run.sh site`。
此包是 Linux 用户态应用目录，依赖树莓派已有的 64 位 Linux、动态加载器和 glibc。可在用户目录运行，不需要 sudo。包中不含操作系统、内核、引导分区和编译工具。应用不修改系统文件。

## 日常命令

```bash
./build.sh                 # 本机
./build.sh run             # 本机编译并运行
./build.sh test            # 本机测试
./build.sh pi              # 树莓派 ARM64
```

也可直接使用 GNU Make。下面两种前缀写法效果相同。

```bash
make TOOLCHAIN_BIN_PREFIX=aarch64-linux-gnu-
TOOLCHAIN_BIN_PREFIX=aarch64-linux-gnu- ./build.sh
```

`build_env.mk` 里 `export TOOLCHAIN_BIN_PREFIX ?=` 默认留空。前缀可以包含工具目录，末尾保留连字符。优先使用同级 `../toolchain`，也可以指定 `TOOLCHAIN_DIR=/opt/cross` 或把完整的工具链加入 PATH。编译器、目标标准库和链接依赖需要匹配目标系统。已验证 Linux x86_64 和树莓派 Linux ARM64。

## 运行和对照

本机程序在 `.build/native/stage-2/`，交叉编译程序在 `.build/aarch64-linux-gnu/stage-2/`。可用以下命令核对架构。

```bash
.build/native/stage-2/compare
.build/native/stage-2/info levels
file .build/aarch64-linux-gnu/stage-2/compare
```

`compare` 展示 origin 和 relay 的日志来源。`info levels` 用相同的 Info、Debug、Trace 输入检查编译期过滤。第 2 笔尚无等级裁剪，仍有三条输出。 文件和行号反映各自实际调用点。交叉编译生成的程序需传到目标设备运行，仅显式使用 deploy 时才连接设备。切换阶段后请重新编译。

## C++ 的构建边界

需要 GNU Make 和支持 C++11 的 g++。前缀拼接 g++ 得到交叉编译器。开发包和链接库由工具链提供。此阶段上游只声明 LogPrintfFunc，demo/receiver.cpp 实现控制台输出，demo/compare.cpp 是应用入口，demo/site.cpp 是另一组调用示例。它们与原始 base/include/tbox/log.h 分开保存。

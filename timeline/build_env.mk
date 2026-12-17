# 项目内默认本机编译。只在本次 make 中引入工具，不改用户的 shell。
export TOOLCHAIN_BIN_PREFIX ?=
TOOLCHAIN_DIR ?= $(abspath $(CURDIR)/../toolchain)
export PATH := $(TOOLCHAIN_DIR)/rust/bin:$(TOOLCHAIN_DIR)/bin:$(TOOLCHAIN_DIR)/usr/bin:$(PATH)
ifneq ($(strip $(TOOLCHAIN_BIN_PREFIX)),)
export LD_LIBRARY_PATH := $(TOOLCHAIN_DIR)/usr/lib/x86_64-linux-gnu$(if $(LD_LIBRARY_PATH),:$(LD_LIBRARY_PATH))
endif

PLATFORM := $(if $(strip $(TOOLCHAIN_BIN_PREFIX)),$(patsubst %-,%,$(notdir $(TOOLCHAIN_BIN_PREFIX))),native)
OUT := .build/$(PLATFORM)/stage-3
.DEFAULT_GOAL := all
# compile 生成对象和可执行程序，rootfs 生成应用目录，package 再输出压缩包。
.NOTPARALLEL:
.PHONY: deploy
deploy:
	@python3 -B deploy.py

.PHONY: all pi prepare compile rootfs package clean distclean run test help

all: package

pi:
	+$(MAKE) --no-print-directory TOOLCHAIN_BIN_PREFIX=aarch64-linux-gnu- package

prepare:
	@python3 pack.py prepare "$(PLATFORM)"

rootfs package: compile
	@python3 pack.py $@ "$(PLATFORM)"

clean distclean:
	@python3 pack.py $@

ifeq ($(strip $(TOOLCHAIN_BIN_PREFIX)),)
run: compile
	@"$(OUT)/compare"
else
run test:
	@echo "请在目标设备上运行，或去掉 TOOLCHAIN_BIN_PREFIX 后测试本机版本。" >&2
	@exit 2
endif

help:
	@echo "make objects / link / compile   编译对象 / 链接 / 增量构建"
	@echo "make print / test-incremental   查看变量 / 临时副本测试"
	@echo "make deploy      部署已有 ARM64 整包，不重新编译"
	@echo "make             本机编译并打包"
	@echo "make run / test  本机运行 / 测试"
	@echo "make pi          树莓派 ARM64 编译并打包"
	@echo "make TOOLCHAIN_BIN_PREFIX=aarch64-linux-gnu-"
	@echo "make compile     只编译到 $(OUT)"
	@echo "make rootfs      生成应用目录"
	@echo "make package     生成应用目录、归档与 SHA-256"
	@echo "make clean       清理本工程 .build，保留 dist"
	@echo "make distclean   清理本工程 .build 和 dist"

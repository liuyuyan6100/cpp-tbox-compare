# 顶层调度，子 Make 在 demo 下编译以保留 __FILE__ 的短文件名。
export TOP_DIR := $(CURDIR)
include build_env.mk
export CXX := $(TOOLCHAIN_BIN_PREFIX)g++
CXXFLAGS ?= -O2 -std=gnu++11 -Wall -Wextra
export CPPFLAGS CXXFLAGS LDFLAGS LDLIBS OUT TOOLCHAIN_DIR
.PHONY: objects link compare info site marks print test-incremental

compile objects link compare info site marks print: prepare
	+$(MAKE) --no-print-directory -C demo $@

ifeq ($(strip $(TOOLCHAIN_BIN_PREFIX)),)
test: compile
	@"$(OUT)/compare" | grep -F 'demo|origin|compare.cpp|'
	@"$(OUT)/compare" | grep -F 'demo|relay|compare.cpp|'
	@test "$$("$(OUT)/info" levels | wc -l)" -eq 1
	@"$(OUT)/site" | grep -F 'demo|relay|site.cpp|'
test-incremental:
	@python3 tests/incremental.py
endif

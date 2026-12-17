include build_env.mk
CXX := $(TOOLCHAIN_BIN_PREFIX)g++
CXXFLAGS ?= -O2 -std=gnu++11 -Wall -Wextra
# 保持日志里的文件名是 compare.cpp，避免把编译主机绝对路径带入程序。
COMPILE = $(CXX) $(CPPFLAGS) $(CXXFLAGS) -I../base/include receiver.cpp

compile: prepare
	@echo "C++ · $(CXX) · $(OUT)"
	cd demo && $(COMPILE) compare.cpp $(LDFLAGS) -o "../$(OUT)/compare"
	cd demo && $(COMPILE) -DBUILD_LOG_LEVEL=3 compare.cpp $(LDFLAGS) -o "../$(OUT)/info"
	cd demo && $(COMPILE) site.cpp $(LDFLAGS) -o "../$(OUT)/site"
ifneq ($(wildcard demo/marks.cpp),)
	cd demo && $(COMPILE) marks.cpp $(LDFLAGS) -o "../$(OUT)/marks"
endif

ifeq ($(strip $(TOOLCHAIN_BIN_PREFIX)),)
test: compile
	@"$(OUT)/compare" | grep -F 'demo|origin|compare.cpp|'
	@"$(OUT)/compare" | grep -F 'demo|relay|compare.cpp|'
	@test "$$("$(OUT)/info" levels | wc -l)" -eq 1
	@"$(OUT)/site"
ifneq ($(wildcard demo/marks.cpp),)
	@"$(OUT)/marks" | grep -F 'Undo'
endif
endif

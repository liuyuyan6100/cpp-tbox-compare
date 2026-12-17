# 一个接收器，三个链接目标。info 和 compare 的入口编译宏不同。
PROJECT := demo
CPP_SRC_FILES := receiver.cpp compare.cpp site.cpp
PROGRAMS := compare info site
INCLUDES := -I../base/include
INFO_FLAGS := -DBUILD_LOG_LEVEL=3
include ../mk/exe_common.mk

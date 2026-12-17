# 一个接收器，四个链接目标。info 和 compare 的入口编译宏不同。
PROJECT := demo
CPP_SRC_FILES := receiver.cpp compare.cpp site.cpp marks.cpp
PROGRAMS := compare info site marks
INCLUDES := -I../base/include
INFO_FLAGS := -DBUILD_LOG_LEVEL=3
include ../mk/exe_common.mk

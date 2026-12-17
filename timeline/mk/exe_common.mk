# 参考 cpp-tbox 的对象与头文件依赖规则，适配本阶段的四个示例。
.DEFAULT_GOAL := compile
.DELETE_ON_ERROR:
BIN_DIR := ../$(OUT)
EXE_BUILD_DIR := $(BIN_DIR)/obj
OBJECTS := $(addprefix $(EXE_BUILD_DIR)/,$(CPP_SRC_FILES:.cpp=.o) info.o)
DEP_FILES := $(OBJECTS:=.d)
CONFIG := Makefile ../Makefile ../build_env.mk ../mk/exe_common.mk

.PHONY: compile objects link print $(PROGRAMS)
compile: link
objects: $(OBJECTS)
link: $(PROGRAMS)
$(PROGRAMS): %: $(BIN_DIR)/%

print:
	@echo "PROJECT = $(PROJECT)"
	@echo "CXX = $(CXX)"
	@echo "OBJECTS = $(OBJECTS)"
	@echo "OUT = $(OUT)"

# 只在参数改变时更新签名文件。切换到旧参数时也会重新构建。
quote = '$(subst ','"'"',$(1))'
fingerprint = $(word 1,$(shell printf '%s\n' $(call quote,$(1)) | sha256sum))
COMPILE_KEY := $(call fingerprint,$(CXX) $(CPPFLAGS) $(CXXFLAGS) $(INCLUDES) $(INFO_FLAGS) $(TOOLCHAIN_DIR))
LINK_KEY := $(call fingerprint,$(CXX) $(LDFLAGS) $(LDLIBS) $(TOOLCHAIN_DIR))
CXX_STAMP := $(EXE_BUILD_DIR)/compile.key
LD_STAMP := $(EXE_BUILD_DIR)/link.key
.PHONY: FORCE
ifneq ($(COMPILE_KEY),$(file <$(CXX_STAMP)))
$(CXX_STAMP): FORCE
endif
ifneq ($(LINK_KEY),$(file <$(LD_STAMP)))
$(LD_STAMP): FORCE
endif
$(CXX_STAMP) $(LD_STAMP):
	@install -d $(@D)
	@echo $(if $(filter $(CXX_STAMP),$@),$(COMPILE_KEY),$(LINK_KEY)) > $@

# info 使用 compare.cpp 的另一种配置。每份对象都保留独立依赖文件。
INFO_OBJ := $(EXE_BUILD_DIR)/info.o
$(INFO_OBJ): compare.cpp
$(INFO_OBJ): private EXTRA_FLAGS := $(INFO_FLAGS)
$(filter-out $(INFO_OBJ),$(OBJECTS)): $(EXE_BUILD_DIR)/%.o: %.cpp
$(OBJECTS): $(CONFIG) $(CXX_STAMP)
$(OBJECTS):
	@echo "CXX $< -> $(@F)"
	$(CXX) $(CPPFLAGS) $(CXXFLAGS) $(INCLUDES) $(EXTRA_FLAGS) -MMD -MP -MF $@.d -c $< -o $@

$(addprefix $(BIN_DIR)/,$(PROGRAMS)): $(BIN_DIR)/%: $(EXE_BUILD_DIR)/%.o $(EXE_BUILD_DIR)/receiver.o $(LD_STAMP) $(CONFIG)
	@echo "LINK $(@F)"
	$(CXX) $(LDFLAGS) $(filter %.o,$^) $(LDLIBS) -o $@

# 删除某个 .o.d 后，下次也会重新生成该对象及其依赖。
$(foreach obj,$(OBJECTS),$(if $(wildcard $(obj).d),,$(eval $(obj): FORCE)))
-include $(DEP_FILES)

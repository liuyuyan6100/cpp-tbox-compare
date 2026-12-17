include build_env.mk
CC := $(TOOLCHAIN_BIN_PREFIX)gcc
CARGO ?= cargo
RUSTC ?= rustc
export RUSTC
export CARGO_TARGET_DIR := $(CURDIR)/.build/cargo

# Cargo 需要 Rust 目标名称与对应的链接器。非标准工具链可直接传 RUST_TARGET。
ifneq ($(strip $(TOOLCHAIN_BIN_PREFIX)),)
MACHINE := $(shell PATH="$(PATH)" LD_LIBRARY_PATH="$(LD_LIBRARY_PATH)" "$(CC)" -dumpmachine 2>/dev/null)
RUST_TARGET ?= $(subst -linux-,-unknown-linux-,$(MACHINE))
CARGO_LINKER_KEY := CARGO_TARGET_$(shell printf '%s' "$(RUST_TARGET)" | tr '[:lower:]-' '[:upper:]_')_LINKER
export $(CARGO_LINKER_KEY) := $(CC)
TARGET_ARGS = --target "$(RUST_TARGET)"
endif
BIN := $(CARGO_TARGET_DIR)/$(if $(TARGET_ARGS),$(RUST_TARGET)/)release/examples/compare

compile: prepare
ifneq ($(strip $(TOOLCHAIN_BIN_PREFIX)),)
	@command -v "$(CC)" >/dev/null || { echo "找不到链接器 $(CC)" >&2; exit 2; }
	@test -n "$(RUST_TARGET)" && test -d "$$($(RUSTC) --print target-libdir --target "$(RUST_TARGET)")" || { echo "请检查 RUST_TARGET 和对应的 Rust 标准库 $(RUST_TARGET)" >&2; exit 2; }
endif
	@echo "Rust · $(if $(TARGET_ARGS),$(RUST_TARGET) / $(CC),native) · $(OUT)"
	$(CARGO) build --frozen --release --example compare $(TARGET_ARGS)
	@install -m 755 "$(BIN)" "$(OUT)/compare"
	$(CARGO) build --frozen --release --example compare --no-default-features $(TARGET_ARGS)
	@install -m 755 "$(BIN)" "$(OUT)/info"

ifeq ($(strip $(TOOLCHAIN_BIN_PREFIX)),)
test: prepare
	$(CARGO) test --frozen --all-targets
	$(CARGO) test --frozen --all-targets --no-default-features
endif

# 两个子工程保留自己的 Makefile。根目录负责同一阶段的构建和行为对照。
.PHONY: compile run test compare pi
compile run pi:
	+$(MAKE) -C timeline $@
	+$(MAKE) -C rust-timeline $@

compare: compile
	python3 tests/compare.py

test: compare
	+$(MAKE) -C timeline test
	+$(MAKE) -C timeline test-incremental
	+$(MAKE) -C rust-timeline test

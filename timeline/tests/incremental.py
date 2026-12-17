"""只在临时目录测试源文件和头文件的时间戳变化。"""
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROGRAMS = {"compare", "info", "site", "marks"}
ALL = PROGRAMS | {"receiver"}


def check(folder, expected_objects, expected_links, *args):
    output = subprocess.check_output(["make", "--no-print-directory", "compile", *args],
                                     cwd=folder, text=True)
    objects = sorted(line.split()[-1][:-2] for line in output.splitlines() if line.startswith("CXX "))
    links = sorted(line.split()[-1] for line in output.splitlines() if line.startswith("LINK "))
    if objects != sorted(expected_objects) or links != sorted(expected_links):
        raise RuntimeError(output + f"expected {expected_objects}, {expected_links}")
    print("OK", objects, links)


with tempfile.TemporaryDirectory() as work:
    root = Path(work)
    for name in ("Makefile", "build_env.mk", "pack.py"):
        shutil.copy2(ROOT / name, root)
    for name in ("demo", "mk", "base"):
        shutil.copytree(ROOT / name, root / name)
    check(root, ALL, PROGRAMS)
    check(root, [], [])
    for name, targets, links in [
        ("demo/marks.cpp", {"marks"}, {"marks"}),
        ("demo/site.cpp", {"site"}, {"site"}),
        ("demo/compare.cpp", {"compare", "info"}, {"compare", "info"}),
        ("demo/receiver.cpp", {"receiver"}, PROGRAMS),
        ("base/include/tbox/log.h", ALL, PROGRAMS),
    ]:
        print(name)
        (root / name).touch()
        check(root, targets, links)
    check(root, [], PROGRAMS, "LDFLAGS=-Wl,--as-needed")
    check(root, ALL, PROGRAMS, "CXXFLAGS=-O0 -g -std=gnu++11")
    check(root, ALL, PROGRAMS)
    check(root, [], [])
    print("增量编译验证通过")

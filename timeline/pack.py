"""Stage a relocatable application tree. Only manage this project's output paths."""
import argparse
import hashlib
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
BUILD = ROOT / '.build'
DIST = ROOT / 'dist'
APP = 'cpp-timeline'
STAGE = 'stage-4'
BASE = 'ddde19bc6482993a26b773b4237497667bdddd00'
BINARIES = ['compare', 'info', 'site', 'marks']
IGNORE = {BUILD: '*\n', DIST: '# tbox application packages\n*\n'}


def check_dir(path):
    if path.is_symlink() or (path.exists() and not path.is_dir()):
        raise SystemExit(f'拒绝操作链接或非目录 {path}')


def managed(path, create=False):
    check_dir(path)
    marker = path / '.gitignore'
    if not path.exists():
        if not create:
            return False
        path.mkdir()
    if marker.is_symlink():
        raise SystemExit(f'拒绝链接 {marker}')
    if create and not any(path.iterdir()):
        marker.write_text(IGNORE[path])
    if not marker.is_file() or marker.read_text() != IGNORE[path]:
        raise SystemExit(f'已有目录未经本工程标记，保留 {path}')
    return True


def clean(include_dist):
    paths = (BUILD, DIST) if include_dist else (BUILD,)
    targets = [p for p in paths if managed(p)]
    for path in targets:
        shutil.rmtree(path)
    print('已清理 .build 和 dist' if include_dist else '已清理 .build，保留 dist')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage(platform, package):
    managed(DIST, True)
    for path in (DIST/platform, DIST/platform/STAGE):
        check_dir(path)
        path.mkdir(exist_ok=True)
    dest = DIST/platform/STAGE
    app = APP + '-' + STAGE
    archive = f'{app}-{platform}.tar.gz'
    # Stage only the declared programs. Stale binaries and Cargo caches never enter the package.
    with tempfile.TemporaryDirectory(prefix='.pack-', dir=dest) as temp:
        temp = Path(temp)
        tree = temp/'rootfs'
        home = tree/'opt'/app
        (home/'bin').mkdir(parents=True)
        for name in BINARIES:
            src = BUILD/platform/STAGE/name
            with src.open('rb') as f:
                hdr = f.read(20)
            if hdr[:4] != b'\x7fELF' or (platform == 'aarch64-linux-gnu' and
                    (hdr[4:6] != b'\x02\x01' or hdr[18:20] != b'\xb7\x00')):
                raise SystemExit(f'可执行文件与目标平台不符 {name}')
            shutil.copyfile(src, home/'bin'/name)
        shutil.copyfile(ROOT/'run.sh', home/'run.sh')
        (home/'VERSION').write_text(f'app={app}\nplatform={platform}\nsource={BASE}\n')
        files = sorted(p for p in home.rglob('*') if p.is_file())
        (home/'SHA256SUMS').write_text(''.join(f'{sha(p)}  {p.relative_to(home)}\n' for p in files))
        for p in [tree, *tree.rglob('*')]:
            p.chmod(0o755 if p.is_dir() or p.name == 'run.sh' or p.parent.name == 'bin' else 0o644)
        if package:
            subprocess.run(['tar', '--sort=name', '--mtime=@0', '--owner=0', '--group=0',
                            '--numeric-owner', '-czf', str(temp/archive), '-C', tree, 'opt'], check=True)
            (temp/(archive+'.sha256')).write_text(f'{sha(temp/archive)}  {archive}\n')
        previous = dest/'rootfs'
        check_dir(previous)
        if previous.is_dir():
            previous.rename(temp/'previous')
        tree.rename(previous)
        print('应用目录', previous.relative_to(ROOT)/'opt'/app)
        if package:
            for name in (archive, archive+'.sha256'):
                os.replace(temp/name, dest/name)
            print('交付包  ', (dest/archive).relative_to(ROOT))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('action', choices=['prepare','rootfs','package','clean','distclean'])
    parser.add_argument('platform', nargs='?')
    args = parser.parse_args()
    if args.action in ('clean','distclean'):
        clean(args.action == 'distclean')
    else:
        target = args.platform
        if not target or not re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.+-]*', target):
            parser.error('无效平台名称')
        managed(BUILD, True)
        for directory in (BUILD/target, BUILD/target/STAGE, BUILD/'cargo'):
            check_dir(directory)
        if args.action == 'prepare':
            (BUILD/target/STAGE).mkdir(parents=True, exist_ok=True)
        else:
            stage(target, args.action == 'package')

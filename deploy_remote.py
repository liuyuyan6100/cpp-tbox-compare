"""Single-slot installer for the Raspberry Pi. Received via SSH, no daemon."""
import ctypes
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def files(app):
    result = {}
    for path in app.rglob('*'):
        require(not path.is_symlink() and not path.is_mount(), f'保留链接或挂载点 {path}')
        if path.is_dir():
            require(path == app/'bin', f'保留未知目录 {path}')
        elif path.name != 'SHA256SUMS' or path.parent != app:
            require(path.is_file(), f'保留特殊文件 {path}')
            result[str(path.relative_to(app))] = sha(path.read_bytes())
    return result


def check(app):
    require(app.is_dir() and not app.is_symlink() and not app.is_mount(), f'异常目录 {app}')
    actual = files(app)
    manifest = app/'SHA256SUMS'
    require(manifest.is_file(), f'没有清单，保留 {app}')
    listed = {line[66:]: line[:64] for line in manifest.read_text().splitlines()}
    require(listed == actual, f'文件与清单不符，保留 {app}')
    return actual


def extract(data, spec, app):
    prefix = 'opt/' + spec['name']
    dirs = {'opt', prefix, prefix + '/bin'}
    expected = {'run.sh', 'SHA256SUMS', 'VERSION'} | {'bin/'+b for b in spec['binaries']}
    (app/'bin').mkdir(parents=True)
    # Extract only fixed filenames. No links, special files or other paths.
    with tarfile.open(fileobj=io.BytesIO(data), mode='r:gz') as tar:
        for item in tar:
            if item.isdir() and item.name in dirs:
                continue
            rel = item.name.removeprefix(prefix+'/')
            require(item.name == prefix+'/'+rel and rel in expected and item.isreg(),
                    f'整包出现非预期文件 {item.name}')
            expected.remove(rel)
            path = app/rel
            path.write_bytes(tar.extractfile(item).read())
            path.chmod(0o700 if rel == 'run.sh' or rel.startswith('bin/') else 0o600)
    require(not expected, '整包缺少必要文件')
    check(app)
    version = dict(line.split('=', 1) for line in (app/'VERSION').read_text().splitlines())
    require(version == {'app':spec['name'], 'platform':spec['target'], 'source':spec['source']},
            '整包版本不符')
    for path in (app/'bin').iterdir():
        with path.open('rb') as stream:
            head = stream.read(20)
        require(head[:6] == b'\x7fELF\x02\x01' and head[18:20] == b'\xb7\x00', '非 ARM64 程序')


def smoke(app):
    for mode in ('check', 'compare', 'levels'):
        text = subprocess.check_output(['./run.sh',mode],cwd=app,text=True,timeout=15)
        require(text.strip(), f'{mode} 运行无输出')
        if mode == 'compare':
            require('|origin|' in text and '|relay|' in text, '日志来源错误')
            print(text.strip())


def install(root, spec, data):
    require(sha(data) == spec['sha256'], '传输校验失败')
    slot = spec['slot']
    require(slot in ('cpp','rs'), '部署目标错误')
    require(not root.is_symlink(), '拒绝链接根目录')
    root.mkdir(exist_ok=True)
    dest = root/slot
    require(not dest.is_symlink(), '拒绝覆盖链接')
    other = root/('rs' if slot == 'cpp' else 'cpp')
    if other.is_dir() and not other.is_symlink() and (other/'revision').is_file():
        peer = (other/'revision').read_text().split()
        if peer and peer[-1] != spec['revision'].split()[-1]:
            print('提示：另一工程处于不同阶段，做同笔对比前请部署同一编号。')
    before = check(dest) if dest.exists() else None
    if before is not None:
        require({'run.sh','revision','bin/compare','bin/info'} <= before.keys(), '旧目录不属于实验台')
        require((dest/'revision').read_text().startswith('timeline-' if slot=='cpp' else 'rust-'),
                '旧版本标记异常')
    with TemporaryDirectory(prefix='.tbox-deploy-', dir=root.parent) as folder:
        app = Path(folder)/'ready'
        extract(data,spec,app)
        if before and 'LICENSE' in before:
            (app/'LICENSE').write_bytes((dest/'LICENSE').read_bytes())
        (app/'revision').write_text(spec['revision']+'\n')
        (app/'build-revision').write_text('sha256:'+spec['sha256']+'\n')
        sums = ''.join(f'{digest}  {p}\n' for p,digest in sorted(files(app).items()))
        (app/'SHA256SUMS').write_text(sums)
        after = check(app)
        smoke(app)
        require(check(app) == after, '试运行时程序目录被修改')
        if before is None:
            app.rename(dest)
        else:
            require(check(dest) == before, '部署期间原目录发生变化')
            swap = ctypes.CDLL(None, use_errno=True).renameat2
            if swap(-100, os.fsencode(app), -100, os.fsencode(dest), 2):
                raise OSError(ctypes.get_errno(), '原子切换失败')
    print(f"部署成功 {spec['revision'].split()[0]} · SHA-256 {spec['sha256'][:12]}")
    print(f'树莓派运行 {dest}/run.sh')


if __name__ == '__main__':
    os.umask(0o077)
    try:
        require(os.uname().machine == 'aarch64' and
                b'Raspberry Pi' in Path('/proc/device-tree/model').read_bytes(), '目标并非 ARM64 树莓派')
        payload = sys.stdin.buffer.read()
        lock = os.open(Path.home(), os.O_RDONLY | os.O_DIRECTORY)
        fcntl.flock(lock, fcntl.LOCK_EX)
        install(Path.home()/'cpp-tbox-lab', json.loads(sys.argv[1]), payload)
    except Exception as exc:
        raise SystemExit(f'部署失败 {exc}')

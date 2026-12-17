"""Send only the current stage's prebuilt Pi package over authenticated SSH."""
import hashlib
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys

sys.dont_write_bytecode = True
from pack import APP, BASE, BINARIES, DIST, ROOT, STAGE

TARGET = 'aarch64-linux-gnu'


def deploy():
    name = f'{APP}-{STAGE}'
    package = DIST / TARGET / STAGE / f'{name}-{TARGET}.tar.gz'
    checksum = package.with_suffix('.gz.sha256')
    if not package.is_file() or not checksum.is_file():
        raise SystemExit(f'缺少当前阶段整包或校验文件，请先执行 make pi。\n{package}')
    data = package.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if checksum.read_text().split() != [digest, package.name]:
        raise SystemExit('整包校验失败，未连接树莓派。请重新执行 make pi。')

    stage = STAGE.split('-')[1]
    slot = 'cpp' if APP == 'cpp-timeline' else 'rs'
    if slot == 'rs':
        meta = json.loads((ROOT/'stage.json').read_text())
        if str(meta['cpp_number']) != stage:
            raise SystemExit('stage.json 和当前构建阶段不一致')
        revision = f"rust-{stage} {BASE} {meta['cpp_commit']}"
    else:
        revision = f'timeline-{stage} {BASE}'

    host = os.environ.get('DEPLOY_HOST')
    ssh = os.environ.get('DEPLOY_SSH') or 'ssh'
    if not host:
        raise SystemExit('请显式设置 DEPLOY_HOST 为已信任的 SSH 主机别名或用户@主机。')
    if host.startswith('-') or any(c.isspace() for c in host):
        raise SystemExit('DEPLOY_HOST 请填写 SSH 别名或用户@主机')
    spec = dict(slot=slot, name=name, revision=revision, binaries=BINARIES,
                sha256=digest, source=BASE, target=TARGET)
    installer = (ROOT/'deploy_remote.py').read_text()
    command = shlex.join(['python3', '-c', installer, json.dumps(spec)])
    print(f'部署 {package.name} ({len(data)} 字节) → {host}:~/cpp-tbox-lab/{slot}', flush=True)
    subprocess.run([ssh, '-T', '-o', 'StrictHostKeyChecking=yes', '-o', 'BatchMode=yes',
                    '-o', 'ConnectTimeout=8', host, command], input=data,
                   check=True, timeout=120)


if __name__ == '__main__':
    try:
        deploy()
    except (OSError, subprocess.SubprocessError) as err:
        raise SystemExit(f'部署未确认，请核对 SSH 和板端版本。{type(err).__name__}')

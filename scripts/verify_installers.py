"""Native idempotence test: use the same hash-locked wheelhouse twice."""
import argparse
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile


def main():
    p=argparse.ArgumentParser();p.add_argument('wheelhouse',type=Path);p.add_argument('lock',type=Path);args=p.parse_args()
    wheelhouse=args.wheelhouse.resolve();lock=args.lock.resolve();scripts=Path(__file__).resolve().parent
    with tempfile.TemporaryDirectory(prefix='AetherBio installer Ω ') as d:
        root=Path(d)/'checkout with spaces';root.mkdir();shutil.copytree(scripts,root/'scripts')
        sentinel=root/'lab'/'project.json';sentinel.parent.mkdir();sentinel.write_text('{"preserve":true}',encoding='utf-8')
        if platform.system()=='Windows':
            install=['pwsh','-NoProfile','-ExecutionPolicy','Bypass','-File',str(root/'scripts/install.ps1'),'-Python',sys.executable,'-Wheelhouse',str(wheelhouse),'-Lockfile',str(lock)]
            wrapper=['pwsh','-NoProfile','-ExecutionPolicy','Bypass','-File',str(root/'scripts/aetherbio.ps1'),'doctor','--json']
        else:
            install=['bash',str(root/'scripts/install.sh')];wrapper=['bash',str(root/'scripts/aetherbio.sh'),'doctor','--json']
        env=dict(os.environ,PYTHON=sys.executable,WHEELHOUSE=str(wheelhouse),LOCKFILE=str(lock),PIP_NO_INDEX='1',PIP_DISABLE_PIP_VERSION_CHECK='1')
        for _ in range(2):
            subprocess.run(install,cwd=d,env=env,check=True)
            subprocess.run(wrapper,cwd=d,env=env,check=True)
            assert sentinel.read_text(encoding='utf-8')=='{"preserve":true}'
        print('Native offline installer and wrapper passed twice; pre-existing project preserved.')
if __name__=='__main__':main()

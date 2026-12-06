"""Verify exact reviewed dependency acquisition and first-party-only publication.

This is a distribution boundary, not a blanket legal approval of upstream binaries.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import platform
import re
import sys
import zipfile
from lock_wheelhouse import inventory


def verify(wheelhouse: Path, review: dict, root: Path) -> dict:
    label=platform.system().lower()+f'-py{sys.version_info.major}{sys.version_info.minor}'
    expected={p['name']:p for p in review['platforms'][label]['packages']}
    actual=inventory(wheelhouse)
    app=actual.pop('aetherbio')
    if set(expected)!=set(actual):raise ValueError('reviewed dependency set changed')
    evidence=[]
    for name,p in actual.items():
        wanted=expected[name]
        for field in ('version','wheel','sha256','license_file_sha256'):
            if p[field]!=wanted[field]:raise ValueError(f'{name}: reviewed {field} changed')
        with zipfile.ZipFile(wheelhouse/p['wheel']) as z:
            binaries=[n for n in z.namelist() if re.search(r'\.(?:so(?:\.\d+)*|dll|dylib|pyd|exe)$',n,re.I)]
            resources=[n for n in z.namelist() if re.search(r'\.(?:ttf|otf|woff2?|pfb)$',n,re.I)]
        evidence.append({'name':name,'version':p['version'],'sha256':p['sha256'],'license_summary':wanted['license_summary'],'license_file_sha256':p['license_file_sha256'],'native_members':binaries,'font_members':resources,'redistributed':False})
    if app['license_expression']!='Apache-2.0':raise ValueError('application wheel license metadata missing')
    own={p.relative_to(root/'src').as_posix():p.read_bytes() for p in (root/'src/aetherbio').rglob('*') if p.is_file() and p.suffix in ('.py','.json','.html','.js','.css') and '__pycache__' not in p.parts}
    with zipfile.ZipFile(wheelhouse/app['wheel']) as z:
        names=[n for n in z.namelist() if not n.endswith('/')]
        actual_own={n:z.read(n) for n in names if n.startswith('aetherbio/')}
        if actual_own!=own:raise ValueError('application wheel source/asset mismatch')
        allowed_meta={'METADATA','WHEEL','top_level.txt','entry_points.txt','RECORD','licenses/LICENSE','licenses/THIRD_PARTY_NOTICES.md'}
        for n in names:
            if n in actual_own:continue
            prefix,sep,tail=n.partition('/')
            if not sep or not prefix.startswith('aetherbio-') or not prefix.endswith('.dist-info') or tail not in allowed_meta:raise ValueError('unexpected bundled file: '+n)
        for name in ('LICENSE','THIRD_PARTY_NOTICES.md'):
            paths=[n for n in names if n.endswith('/licenses/'+name)]
            if len(paths)!=1 or z.read(paths[0])!=(root/name).read_bytes():raise ValueError('application license/notice mismatch: '+name)
    return {'platform':label,'distribution_policy':review['distribution_policy'],'application_wheel':app['wheel'],'application_sha256':app['sha256'],'application_license':'Apache-2.0','application_asset_sha256':{k:hashlib.sha256(v).hexdigest() for k,v in sorted(own.items())},'upstream_packages':evidence,'status':'verified first-party-only distribution boundary; upstream hashes and notices matched'}


def main():
    p=argparse.ArgumentParser();p.add_argument('wheelhouse',type=Path);p.add_argument('output',type=Path);a=p.parse_args();root=Path(__file__).resolve().parents[1]
    result=verify(a.wheelhouse,json.loads((root/'verification/dependency-review.json').read_text()),root)
    a.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')

if __name__=='__main__':main()

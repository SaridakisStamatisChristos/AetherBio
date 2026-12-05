"""Derive exact native wheel hashes, license inventory and CycloneDX SBOM."""
from __future__ import annotations
import argparse
from email import policy
from email.parser import BytesParser
import hashlib
import json
import platform
import re
import sys
import zipfile
from pathlib import Path


def inventory(wheelhouse: Path) -> dict:
    records = {}
    for path in sorted(wheelhouse.glob('*.whl')):
        with zipfile.ZipFile(path) as archive:
            entries = archive.namelist()
            metadata = [k for k in entries if k.endswith('.dist-info/METADATA')]
            if len(metadata) != 1:
                raise ValueError(f'{path.name}: expected one METADATA entry')
            msg = BytesParser(policy=policy.default).parsebytes(archive.read(metadata[0]))
            def header(key):
                value = msg.get(key)
                return None if value is None else str(value)
            name, version = header('Name'), header('Version')
            if not name or not version:
                raise ValueError(f'{path.name}: missing name/version')
            normalized = re.sub(r'[-_.]+', '-', name).lower()
            if normalized in records:
                raise ValueError('wheelhouse must contain exactly one wheel per package: '+normalized)
            with path.open('rb') as stream:
                sha = hashlib.file_digest(stream, 'sha256').hexdigest()
            license_files = [k for k in entries if '.dist-info/licenses/' in k or re.search(r'\.dist-info/(?:LICENSE|COPYING|NOTICE)[^/]*$', k, re.I)]
            records[normalized] = {'name': name, 'version': version, 'wheel': path.name, 'sha256': sha,
                'license_expression': header('License-Expression'), 'license_metadata': header('License'),
                'license_classifiers': [str(c) for c in msg.get_all('Classifier', []) if str(c).startswith('License ::')],
                'license_files': sorted(license_files), 'license_file_sha256': {k: hashlib.sha256(archive.read(k)).hexdigest() for k in license_files if not k.endswith('/')}}
    if 'aetherbio' not in records:
        raise ValueError('wheelhouse must contain the application wheel')
    return records


def main():
    p = argparse.ArgumentParser()
    p.add_argument('wheelhouse', type=Path); p.add_argument('output', type=Path)
    a = p.parse_args(); records = inventory(a.wheelhouse)
    a.output.mkdir(parents=True, exist_ok=True)
    label = platform.system().lower()+'-py'+str(sys.version_info.major)+str(sys.version_info.minor)
    lines = ['# Exact native wheels, including the application. Review before redistribution.'] + [f"{n}=={v['version']} --hash=sha256:{v['sha256']}" for n,v in sorted(records.items())]
    (a.output/(label+'.txt')).write_text('\n'.join(lines)+'\n', encoding='utf-8')
    (a.output/(label+'-inventory.json')).write_text(json.dumps({'platform': platform.platform(), 'python': sys.version, 'packages': list(records.values()), 'review_status': 'machine-extracted metadata; manual redistribution review required'}, indent=2)+'\n', encoding='utf-8')
    sbom = {'bomFormat': 'CycloneDX', 'specVersion': '1.5', 'version': 1, 'components': [{'type': 'library', 'name': v['name'], 'version': v['version'], 'purl': 'pkg:pypi/'+n+'@'+v['version'], 'hashes': [{'alg': 'SHA-256', 'content': v['sha256']}], **({'licenses': [{'expression': v['license_expression']}]} if v['license_expression'] else {})} for n,v in sorted(records.items())]}
    (a.output/(label+'-sbom.json')).write_text(json.dumps(sbom, indent=2)+'\n', encoding='utf-8')

if __name__ == '__main__':
    main()

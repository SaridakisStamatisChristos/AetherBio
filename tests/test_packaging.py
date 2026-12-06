import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]


def test_wheel_lock_encoded_license_and_application_hash(tmp_path):
    wheels = tmp_path / 'wheels'; wheels.mkdir()
    for name in ('aetherbio', 'test-dep'):
        path = wheels / f'{name}-1.0-py3-none-any.whl'
        with zipfile.ZipFile(path, 'w') as archive:
            prefix = f'{name}-1.0.dist-info/'
            archive.writestr(prefix+'METADATA', b'Metadata-Version: 2.4\nName: '+name.encode()+b'\nVersion: 1.0\nLicense: caf\xc3\xa9\nLicense-Expression: MIT\n\n')
            archive.writestr(prefix+'licenses/LICENSE', 'Example license text')
    output = tmp_path/'locks'
    subprocess.run([sys.executable, str(ROOT/'scripts/lock_wheelhouse.py'), str(wheels), str(output)], check=True)
    lock = next(output.glob('*.txt')).read_text()
    for path in wheels.glob('*.whl'):
        assert hashlib.sha256(path.read_bytes()).hexdigest() in lock
    assert 'aetherbio==1.0' in lock
    inventory = json.loads(next(output.glob('*inventory.json')).read_text(encoding='utf-8'))
    assert all(p['license_metadata']=='café' and p['license_file_sha256'] for p in inventory['packages'])
    sbom = json.loads(next(output.glob('*sbom.json')).read_text(encoding='utf-8'))
    assert len(sbom['components'])==2

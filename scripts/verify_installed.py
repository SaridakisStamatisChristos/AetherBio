"""Exercise the installed wheel from an unrelated cwd, blocking networking.

This is a Python-level denial of outbound socket use, not an OS firewall claim.
"""
import argparse
import importlib.metadata
import json
from pathlib import Path
import socket
import sys
import tempfile
from unittest.mock import patch


def deny(*args, **kwargs):
    raise AssertionError('unexpected network access during offline scientific workflow')


def main():
    p = argparse.ArgumentParser(); p.add_argument('--out', type=Path, required=True); a = p.parse_args()
    output=a.out.resolve()
    from aetherbio import sdk
    from aetherbio.cli import main as cli, example, examples
    import numpy as np
    from aetherbio import __file__ as source
    import os
    if not Path(source).resolve().is_relative_to(Path(sys.prefix).resolve()):
        raise AssertionError(f'not using installed wheel: {source}')
    results = []
    with tempfile.TemporaryDirectory(prefix='AetherBio offline Ω ') as temp, patch.object(socket.socket, 'connect', deny), patch.object(socket.socket, 'connect_ex', deny), patch.object(socket, 'getaddrinfo', deny), patch('shutil.which', return_value=None):
        os.chdir(temp)
        assert cli(['doctor', '--json']) == 0
        for name in examples():
            root = Path(name)
            assert cli(['new', str(root), '--template', name]) == 0
            assert cli(['validate', str(root/'project.json')]) == 0
            assert cli(['run', str(root/'project.json'), '--out', str(root/'run')]) == 0
            observed = sdk.open_result(root/'run'); expected = sdk.simulate(example(name))
            np.testing.assert_array_equal(observed.states, expected.states)
            assert observed.units == expected.units and observed.ids == expected.ids
            assert cli(['exchange', str(root/'run'), '--format', 'neutral', '--out', str(root/'packet')]) == 0
            results.append({'template':name, 'rows':len(observed.time), 'status':observed.status})
        os.chdir(Path.home())
    output.write_text(json.dumps({'version':importlib.metadata.version('aetherbio'),'python':sys.version,'network_denial':'socket.connect/connect_ex/getaddrinfo blocked; optional FFmpeg absent','source':str(source),'templates':results},indent=2),encoding='utf-8')

if __name__ == '__main__':
    main()

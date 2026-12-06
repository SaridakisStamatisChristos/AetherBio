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
import subprocess
import time
import urllib.request
from unittest.mock import patch


def deny(*args, **kwargs):
    raise AssertionError('unexpected network access during offline scientific workflow')


def verify_api(root, expected, metadata):
    """Use the installed CLI's actual loopback server and paginated HTTP API."""
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    url=f'http://127.0.0.1:{port}'
    opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    def request(path, body=None, token=None):
        data=json.dumps(body).encode() if body is not None else None
        headers={'Content-Type':'application/json'}
        if token:headers['X-AetherBio-Token']=token
        with opener.open(urllib.request.Request(url+path,data=data,headers=headers),timeout=5) as response:
            return json.load(response)
    proc=subprocess.Popen([sys.executable,'-I','-m','aetherbio.cli','serve','--workspace',str(root/'studio'),'--port',str(port)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    try:
        for _ in range(150):
            if proc.poll() is not None:raise AssertionError('installed server exited')
            try:request('/health/ready');break
            except OSError:time.sleep(.1)
        else:raise AssertionError('installed server not ready')
        token=request('/api/v1/capabilities')['session_token']
        p=expected.project.model_dump(by_alias=True)
        rev=request('/api/v1/projects',{'project':p},token)['revision']
        assert rev==metadata['project_revision']
        jid=request('/api/v1/jobs',{'project_id':p['project_id'],'revision':rev},token)['id']
        for _ in range(300):
            j=request('/api/v1/jobs/'+jid)
            if j['status'] not in ('running','queued'):break
            time.sleep(.1)
        assert j['status']=='succeeded',j
        meta=request('/api/v1/runs/'+jid)
        for key in ('ids','units','status','model_hash'):assert meta[key]==metadata[key],key
        assert meta['revision']==metadata['project_revision']
        import numpy as np
        rows=[];times=[]
        for start in range(0,meta['rows'],17):
            page=request(f'/api/v1/runs/{jid}/arrays?start={start}&limit=17')
            assert page['ids']==metadata['ids'] and page['units']==metadata['units'] and page['total']==len(expected.time)
            rows.extend(page['values']);times.extend(page['time'])
        np.testing.assert_array_equal(rows,expected.states);np.testing.assert_array_equal(times,expected.time)
        return {'template':'reversible-transfer','pages':(meta['rows']+16)//17,'rows':meta['rows'],'revision':rev,'model_hash':meta['model_hash'],'exact_arrays':True}
    finally:
        proc.terminate()
        try:proc.wait(timeout=10)
        except subprocess.TimeoutExpired:proc.kill();proc.wait()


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
        help_run = subprocess.run([sys.executable, '-I', '-m', 'aetherbio.cli', '--help'], capture_output=True, text=True, check=True)
        assert all(command in help_run.stdout for command in ('doctor', 'validate', 'run', 'serve', 'exchange'))
        assert not help_run.stderr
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
            if name=='reversible-transfer':
                ex05=expected;metadata=json.loads((root/'run/result.json').read_text(encoding='utf-8'))
        os.chdir(Path.home())
    with tempfile.TemporaryDirectory(prefix='AetherBio installed API ') as temp:
        parity=verify_api(Path(temp),ex05,metadata)
    output.write_text(json.dumps({'version':importlib.metadata.version('aetherbio'),'python':sys.version,'network_denial':'socket.connect/connect_ex/getaddrinfo blocked; optional FFmpeg absent','source':str(source),'templates':results,'installed_api_parity':parity,'installed_help_verified':True},indent=2),encoding='utf-8')

if __name__ == '__main__':
    main()

from pathlib import Path
import json,sys,subprocess,shutil
import numpy as np
import pytest
from aetherbio.cli import example,main
from aetherbio.core import simulate
from aetherbio.schema import Project
from aetherbio.storage import save_revision,open_revision,RevisionConflict,ArtifactCorrupt,write_result,open_result,exchange,digest,read_json
from aetherbio.render import render,animate,timeline
from aetherbio.studio.api import create_app
from fastapi.testclient import TestClient

def test_revision_and_tamper(tmp_path):
    p=example('reversible-transfer');root=tmp_path/'projects';rev=save_revision(root,p,None);assert open_revision(root,p.project_id,rev)==p
    with pytest.raises(RevisionConflict):save_revision(root,p,None)
    q=p.model_copy(update={'title':'changed'});new=save_revision(root,q,rev);assert new!=rev;assert open_revision(root,p.project_id)==q;assert open_revision(root,p.project_id,rev)==p
    r=simulate(p);out=write_result(r,tmp_path/'run');loaded=open_result(out);np.testing.assert_array_equal(r.states,loaded.states)
    with pytest.raises(FileExistsError):write_result(r,out)
    (out/'diagnostics.json').write_text('{}');
    with pytest.raises(ArtifactCorrupt):open_result(out)

@pytest.mark.parametrize('name',['../x','..','/x','a/b','a\\b','CON','NUL','a:','a.','x\x00'])
def test_path_rejection(tmp_path,name):
    from aetherbio.storage import child
    with pytest.raises(ValueError):child(tmp_path,name)

def test_exports(tmp_path):
    r=simulate(example('reversible-transfer'));render(r,'trajectory',tmp_path/'plot.svg');assert 'mol/L' in (tmp_path/'plot.svg').read_text();render(r,'stoichiometry',tmp_path/'matrix.png');assert (tmp_path/'matrix.png').stat().st_size>1000
    path=exchange(r,'neutral',tmp_path/'packet');p=read_json(path/'exchange.json');hash_=p.pop('content_sha256');assert digest(p)==hash_;assert len((path/'states.csv').read_text().splitlines())==203
    f=timeline(r,30,10);assert len(f)==300 and f[-1]['observation_index']==100

def test_movie(tmp_path):
    r=simulate(example('stochastic-transfer'));out=tmp_path/'clip.mp4'
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):pytest.skip('optional video binaries unavailable')
    animate(r,{'fps':4,'duration':1,'resolution':[640,360]},out);assert out.stat().st_size>1000;assert read_json(out.with_suffix('.frames')/'video.json')['frames']==4
    from aetherbio.core import SCOPE
    meta=json.loads(subprocess.check_output([shutil.which('ffprobe'),'-v','error','-show_format','-of','json',str(out)],text=True));assert meta['format']['tags']['comment']==SCOPE

def test_cli(tmp_path):
    d=tmp_path/'lab';assert main(['new',str(d),'--template','reversible-transfer'])==0;assert main(['validate',str(d/'project.json')])==0;assert main(['run',str(d/'project.json'),'--out',str(tmp_path/'run')])==0;assert main(['analyze',str(tmp_path/'run'),'--kind','conservation'])==0;assert main(['run',str(d/'project.json'),'--out',str(tmp_path/'run')])!=0

def test_api(tmp_path):
    import time
    with TestClient(create_app(tmp_path),base_url='http://127.0.0.1:8772') as c:
        caps=c.get('/api/v1/capabilities');assert caps.status_code==200;token=caps.json()['session_token'];h={'X-AetherBio-Token':token};p=c.get('/api/v1/examples/reversible-transfer').json()
        assert c.post('/api/v1/validate',json=p).status_code==403;assert c.post('/api/v1/validate',json=p,headers={**h,'Origin':'https://evil.invalid'}).status_code==403
        assert c.get('/api/v1/capabilities',headers={'Host':'evil.invalid'}).status_code==403
        assert c.post('/api/v1/validate',json=p,headers=h).status_code==200;res=c.post('/api/v1/projects',json={'project':p},headers=h);assert res.status_code==200;rev=res.json()['revision'];assert c.post('/api/v1/projects',json={'project':p},headers=h).status_code==409
        j=c.post('/api/v1/jobs',json={'project_id':p['project_id'],'revision':rev},headers=h).json();jid=j['id']
        for _ in range(120):
            j=c.get('/api/v1/jobs/'+jid).json()
            if j['status'] not in ('running','queued'):break
            time.sleep(.1)
        assert j['status']=='succeeded',j
        a=c.get('/api/v1/runs/'+jid+'/arrays').json();np.testing.assert_allclose(a['values'],simulate(example('reversible-transfer')).states)

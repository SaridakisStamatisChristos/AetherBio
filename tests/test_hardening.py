import json, math, time, io, zipfile
from pathlib import Path
import numpy as np
import pytest
from aetherbio.cli import example
from aetherbio.core import compile_model,simulate
from aetherbio.schema import Project
from aetherbio.analysis import exact_left_nullspace,run_plan
from aetherbio.storage import write_result,open_result,open_exchange,exchange,ArtifactCorrupt,canonical,file_hash
from aetherbio.units import convert
from aetherbio.render import timeline,recorded_states,render_plate,render_ensemble
from aetherbio.studio.jobs import Jobs

def changed(p,fn):
    d=p.model_dump(by_alias=True);fn(d);return Project.model_validate(d)

def test_units_and_component_tolerances():
    assert convert(60,'min','s')==3600;assert convert(60,'min^-1','s^-1')==1
    assert convert(2,'mol/L','mol/L')==2
    for a,b in [('count','mol'),('dimensionless','s'),('mol/L','L'),('dimensionless^-1','s^-1')]:
        with pytest.raises(ValueError):convert(1,a,b)
    p=changed(example('reversible-transfer'),lambda d:d['experiment'].update(component_scales={'A':2.,'B':.1}));r=simulate(p);assert r.status=='succeeded';np.testing.assert_allclose(r.diagnostics['atol'],[2e-10,1e-11])
    with pytest.raises(ValueError):changed(p,lambda d:d['experiment'].update(component_scales={'A':1.}))

def test_exact_nullspace_oracle():
    c=compile_model(example('catalyst-incidence').model);S=c.stoichiometry;basis=exact_left_nullspace(S);assert len(basis)==2
    for v in basis:assert all(sum(int(a)*int(b) for a,b in zip(v,col))==0 for col in S.T)
    rng=np.random.default_rng(42)
    for _ in range(100):
        S=rng.integers(-2,3,(4,3));B=exact_left_nullspace(S);assert len(B)==4-np.linalg.matrix_rank(S)
        for v in B:assert all(sum(int(a)*int(b) for a,b in zip(v,col))==0 for col in S.T)

def test_refinement_and_stream_identity():
    p=example('reversible-transfer');result=run_plan(p,{'kind':'refinement','cases':[{'method':'RK45','rtol':1e-6},{'method':'DOP853','rtol':1e-9}]});assert len(result.cases)==2 and result.summary['reference_case']=='refine-001';assert result.summary['max_absolute_difference']['refine-000']<1e-5
    p=example('stochastic-decay');ids=[1,4,0,9];a={i:simulate(p,p.experiment.model_copy(update={'seed':42,'stream':[i]})).states for i in ids};b={i:simulate(p,p.experiment.model_copy(update={'seed':42,'stream':[i]})).states for i in reversed(ids)}
    for i in ids:np.testing.assert_array_equal(a[i],b[i])

def test_count_event_timing(monkeypatch):
    class RNG:
        def __init__(self,*args):self.u=iter([.5,0.])
        def random(self):return next(self.u)
    # One death, exact first event at the observation. No post-horizon update.
    p=example('stochastic-decay')
    def edit(d):d['model']['species'][0]['initial']=1;d['model']['reactions'][0]['rate']['k']=1.;d['experiment'].update(t_end=None,samples=None,times=[0.,math.log(2)])
    p=changed(p,edit);monkeypatch.setattr(np.random,'Generator',RNG);r=simulate(p);assert r.status=='succeeded';assert r.states[:,0].tolist()==[1,0];assert r.events[0][0]==math.log(2)
    q=changed(p,lambda d:d['experiment'].update(times=[0.,math.log(2)-1e-9]));r=simulate(q);assert r.states[:,0].tolist()==[1,1] and not r.events

def test_count_exact_and_neutral(tmp_path):
    p=example('stochastic-transfer');r=simulate(p);packet=exchange(r,'neutral',tmp_path/'packet');q=open_exchange(packet);np.testing.assert_array_equal(q.states,r.states);assert q.events==r.events
    t,y,b=recorded_states(q);assert y.dtype==np.int64;assert np.all(y.sum(axis=1)==1)
    with pytest.raises(ValueError):timeline(q,30,10,'linear')
    frames=timeline(q,30,10);assert len(frames)==300;assert frames[-1]['display_time']==q.time[-1]
    (packet/'states.csv').write_text('tampered');
    with pytest.raises(ArtifactCorrupt):open_exchange(packet)

def test_npz_header_bomb_rejected(tmp_path):
    r=simulate(example('reversible-transfer'));folder=write_result(r,tmp_path/'run');buf=io.BytesIO();np.lib.format.write_array_header_1_0(buf,{'descr':'<f8','fortran_order':False,'shape':(2**30,2)})
    with zipfile.ZipFile(folder/'arrays.npz','w') as z:z.writestr('time.npy',buf.getvalue());z.writestr('states.npy',buf.getvalue())
    manifest=json.loads((folder/'manifest.json').read_text());manifest['arrays.npz']=file_hash(folder/'arrays.npz');(folder/'manifest.json').write_bytes(canonical(manifest));(folder/'COMPLETE').write_bytes(canonical({'manifest_sha256':file_hash(folder/'manifest.json')}))
    with pytest.raises(ArtifactCorrupt):open_result(folder)

def test_cancel_and_durable_recovery(tmp_path):
    p=example('reversible-transfer');jobs=Jobs(tmp_path)
    try:
        j=jobs.submit(p,'a'*64);start=time.monotonic();q=jobs.cancel(j['id']);assert q['status']=='cancelled';assert time.monotonic()-start<5;assert not q['run_available'];assert jobs.cancel(j['id'])['status']=='cancelled'
    finally:jobs.close()
    jobs=Jobs(tmp_path)
    try:assert jobs.info(j['id'])['status']=='cancelled';assert not jobs.info(j['id'])['run_available']
    finally:jobs.close()

def test_plan_and_plate(tmp_path):
    r=simulate(example('reversible-transfer'));render_plate(r,['trajectory','stoichiometry'],tmp_path/'plate.png');assert (tmp_path/'plate.png').stat().st_size>10000
    p=run_plan(example('stochastic-decay'),{'kind':'replicates','replicates':5,'seed':42});render_ensemble(p.summary,tmp_path/'ensemble.svg');assert 'not a confidence interval' in (tmp_path/'ensemble.svg').read_text()

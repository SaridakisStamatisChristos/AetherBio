"""Independent acceptance checks for the A–F closure changes."""
from dataclasses import replace
import json, math, shutil, zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
import numpy as np
import pytest
from aetherbio.cli import example, examples, main
from aetherbio.schema import Project
from aetherbio.core import compile_model, simulate, analytic
from aetherbio.analysis import run_plan, summarize, equilibria
from aetherbio.render import render, render_plate, animate, timeline, presentation_tracks, frame_arrays, recorded_states
from aetherbio.storage import save_revision,open_revision,scientific,exchange,open_exchange,ArtifactCorrupt,digest,canonical,write_result,open_result
from aetherbio.units import convert
from aetherbio.errors import BackendUnavailable


def edited(p,fn):
    d=p.model_dump(by_alias=True);fn(d);return Project.model_validate(d)


@pytest.mark.parametrize('name',examples())
def test_gallery_schema_and_scientific_exports(name,tmp_path):
    from PIL import Image
    import jsonschema
    p=example(name);raw=p.model_dump(by_alias=True);jsonschema.Draft202012Validator(Project.model_json_schema(by_alias=True)).validate(raw)
    q=Project.model_validate_json(p.model_dump_json(by_alias=True));assert q==p
    r=simulate(q);assert r.status=='succeeded'
    svg=render(r,'trajectory',tmp_path/'plot.svg');png=render(r,{'kind':'trajectory','size':[7.2,12.8]},tmp_path/'portrait.png')
    root=ET.parse(svg).getroot();text=' '.join(root.itertext());assert p.title in text and all(unit in text for unit in r.units)
    with Image.open(png) as im:assert im.size==(720,1280) and im.getbbox()
    packet=exchange(r,'neutral',tmp_path/'packet');out=open_exchange(packet);np.testing.assert_array_equal(out.states,r.states);assert out.ids==r.ids and out.units==r.units
    schema_dir=Path(__file__).resolve().parents[1]/'schemas'
    for spec,file in [('result-v1.json',packet/'run/result.json'),('exchange-v1.json',packet/'exchange.json')]:jsonschema.Draft202012Validator(json.loads((schema_dir/spec).read_text())).validate(json.loads(file.read_text()))
    # Standalone CSV/NPZ parsing, independent of the application's readers.
    import csv
    with (packet/'states.csv').open(newline='',encoding='utf-8') as f:rows=list(csv.DictReader(f))
    with np.load(packet/'run'/'arrays.npz',allow_pickle=False) as data:
        np.testing.assert_array_equal(data['states'],r.states)
    assert len(rows)==len(r.time)*len(r.ids)
    for i,row in enumerate(rows):
        k,j=divmod(i,len(r.ids));assert row['state_id']==r.ids[j] and row['unit']==r.units[j];assert float(row['time'])==r.time[k]
        assert (int(row['value']) if r.states.dtype.kind in 'iu' else float(row['value']))==r.states[k,j]


def test_unit_conversion_property_100_cases():
    rng=np.random.default_rng(128);units={'s':1.,'min':60.,'h':3600.,'day':86400.}
    for _ in range(100):
        a,b=rng.choice(list(units),2);v=float(rng.uniform(.01,1e6));assert math.isclose(convert(v,a,b),v*units[a]/units[b],rel_tol=1e-14)
        assert math.isclose(convert(v,a+'^-1',b+'^-1'),v*units[b]/units[a],rel_tol=1e-14)
        with pytest.raises(ValueError):convert(v,a,'mol/L')


def test_independent_random_stoichiometric_oracle():
    rng=np.random.default_rng(923);base=example('reversible-transfer')
    for _ in range(100):
        d=base.model_dump(by_alias=True);m=d['model'];ids=['A','B','C','D'];m['species']=[{'id':i,'compartment':'well','initial':float(rng.uniform(.1,2.0)),'unit':'mol/L'} for i in ids];m['reactions']=[]
        for j in range(5):
            react={};prod={}
            for i in rng.choice(ids,int(rng.integers(0,3)),replace=True):react[str(i)]=react.get(str(i),0)+1
            for i in rng.choice(ids,int(rng.integers(1,3)),replace=True):prod[str(i)]=prod.get(str(i),0)+1
            order=sum(react.values());unit={0:'mol/L*s^-1',1:'s^-1',2:'L/mol*s^-1'}[order];m['reactions'].append({'id':f'r{j}','reactants':react,'products':prod,'rate':{'kind':'mass_action','k':float(rng.uniform(0,2)),'unit':unit}})
        p=Project.model_validate(d);c=compile_model(p.model);state=dict(zip(c.ids,c.initial));expected={i:0. for i in ids}
        for reaction in m['reactions']:
            rate=reaction['rate']['k']*math.prod(state[i]**a for i,a in reaction['reactants'].items())
            for i in ids:expected[i]+=(reaction['products'].get(i,0)-reaction['reactants'].get(i,0))*rate
        np.testing.assert_allclose(c.rhs(0,c.initial),[expected[i] for i in c.ids],rtol=1e-12,atol=1e-12)
        original=scientific(p);m['species'].reverse();m['reactions'].reverse();q=Project.model_validate(d);assert scientific(q)==original;np.testing.assert_array_equal(c.stoichiometry,compile_model(q.model).stoichiometry)


def test_stiff_linear_network_and_absorbing_count():
    base=example('reversible-transfer');raw=base.model_dump(by_alias=True);raw['model']['species']=[{'id':i,'compartment':'well','initial':v,'unit':'mol/L'} for i,v in [('A',2.),('B',3.)]]
    raw['model']['reactions']=[{'id':i,'reactants':{i:1},'products':{},'rate':{'kind':'mass_action','k':k,'unit':'s^-1'}} for i,k in [('A',1000.),('B',.2)]]
    for method in ('Radau','BDF'):
        raw['experiment'].update(method=method,t_end=2.,samples=101);r=simulate(Project.model_validate(raw));assert r.status=='succeeded';np.testing.assert_allclose(r.states,np.column_stack([2*np.exp(-1000*r.time),3*np.exp(-.2*r.time)]),atol=1e-5,rtol=1e-5)
    p=edited(example('stochastic-decay'),lambda d:d['model']['reactions'][0]['rate'].update(k=0.));r=simulate(p);assert r.status=='succeeded' and len(r.events)==0 and np.all(r.states==r.states[0])


def test_zero_growth_and_sweep_reference():
    p=example('logistic-growth');result=run_plan(p,{'kind':'sweep','axes':{'parameter:K':[5.,10.,20.],'initial:N':[0.,1.,2.,4.]}})
    assert len(result.cases)==12 and len(set(k for k,_ in result.cases))==12
    for _,r in result.cases:
        values={v.id:v.value for v in r.project.model.parameters};n=r.states[0,0];ref=np.zeros_like(r.time) if not n else values['K']/(1+(values['K']/n-1)*np.exp(-values['r']*r.time));np.testing.assert_allclose(r.states[:,0],ref,rtol=1e-6,atol=1e-6)
    p=edited(p,lambda d:next(v for v in d['model']['parameters'] if v['id']=='r').update(value=0.));assert all(c['classification']=='inconclusive_or_neutral' for c in equilibria(p)['candidates'])
    a=simulate(example('reversible-transfer'));b=simulate(edited(a.project,lambda d:d['experiment'].update(samples=11)))
    with pytest.raises(ValueError):summarize([('a',a),('b',b)])


def test_revision_interruption_keeps_last_pointer(tmp_path,monkeypatch):
    import aetherbio.storage as storage
    p=example('reversible-transfer');rev=save_revision(tmp_path,p,None);q=p.model_copy(update={'title':'new title'});real=storage.atomic
    def fail_pointer(path,data):
        if path.name=='current.json':raise OSError('injected interruption before pointer publication')
        return real(path,data)
    monkeypatch.setattr(storage,'atomic',fail_pointer)
    with pytest.raises(OSError):save_revision(tmp_path,q,rev)
    assert open_revision(tmp_path,p.project_id)==p


def test_exchange_traversal_and_vector_plate(tmp_path):
    p=example('reversible-transfer').model_copy(update={'title':'<script>unsafe</script>'});r=simulate(p);path=render_plate(r,['trajectory','rates'],tmp_path/'plate.svg',annotations={'trajectory':'recorded data'});root=ET.parse(path).getroot();text=' '.join(root.itertext());assert '<script>unsafe</script>' in text and 'recorded data' in text;assert all(not tag.tag.endswith('}script') for tag in root.iter())
    assert len([tag for tag in root.iter() if tag.tag.endswith('}image')])==0
    packet=exchange(r,'neutral',tmp_path/'packet');meta=json.loads((packet/'exchange.json').read_text());meta['artifact_paths']=['../escape'];meta.pop('content_sha256');meta['content_sha256']=digest(meta);(packet/'exchange.json').write_bytes(canonical(meta))
    with pytest.raises(ArtifactCorrupt):open_exchange(packet)


def test_presentation_tracks_and_missing_encoder(tmp_path,monkeypatch):
    r=simulate(example('stochastic-transfer'));rows=presentation_tracks(timeline(r,30,10),{'camera':[{'frame':0,'limits':{'x':[0.,10.],'y':[0.,2.]}},{'frame':299,'limits':{'x':[1.,9.],'y':[0.,1.]}}],'annotations':[{'frame':150,'text':'recorded event hold'}]});t,y,_=recorded_states(r)
    assert len(rows)==300 and rows[0]['annotation']=='' and rows[150]['annotation']=='recorded event hold';assert rows[-1]['axis_limits']['x']==[1.,9.]
    for i in (0,150,299):
        dt,dy=frame_arrays(t,y,rows[i]);assert dy.dtype==np.int64;assert np.all(dy.sum(axis=1)==1)
    monkeypatch.setattr(shutil,'which',lambda _:None)
    with pytest.raises(BackendUnavailable):animate(r,{'fps':4,'duration':1,'resolution':[640,360]},tmp_path/'missing.mp4')
    assert not (tmp_path/'missing.mp4').exists() and len(list((tmp_path/'missing.frames').glob('*.png')))==4


@pytest.mark.media
def test_movie_300_frames(tmp_path):
    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):pytest.fail('qualification video lane requires FFmpeg and ffprobe')
    r=simulate(example('reversible-transfer'));out=animate(r,{'fps':30,'duration':10,'resolution':[1280,720]},tmp_path/'movie.mp4');folder=out.with_suffix('.frames');m=json.loads((folder/'video.json').read_text());rows=json.loads((folder/'timeline.json').read_text());assert len(list(folder.glob('*.png')))==m['frames']==len(rows)==300;assert abs(float(m['probe']['duration'])-10)<=1/30;assert rows[0]['display_time']==r.time[0] and rows[-1]['display_time']==r.time[-1]


def test_twenty_cli_validation_cases(tmp_path,capsys):
    from aetherbio.sdk import validate
    valid=[example(n).model_dump(by_alias=True) for n in examples()]
    bad=example('reversible-transfer').model_dump(by_alias=True);bad['model']['species'][0]['initial']=-1
    bad2=example('logistic-growth').model_dump(by_alias=True);bad2['experiment']['samples']=0
    bad3=example('boolean-clock').model_dump(by_alias=True);bad3['model']['nodes'][0]['initial']=2
    for i,raw in enumerate(valid+[bad,bad2,bad3]):
        path=tmp_path/f'{i}.json';path.write_text(json.dumps(raw),encoding='utf-8');capsys.readouterr()
        if i<len(valid):
            expected=validate(raw);assert main(['validate',str(path)])==0;observed=json.loads(capsys.readouterr().out);assert observed==json.loads(json.dumps(expected))
        else:
            with pytest.raises(ValueError):validate(raw)
            assert main(['validate',str(path)])==2;assert json.loads(capsys.readouterr().err)['exit_code']==2


def test_published_schema_and_extreme_units():
    published=json.loads((Path(__file__).resolve().parents[1]/'schemas/project-v1.json').read_text(encoding='utf-8'));assert published==Project.model_json_schema(by_alias=True)
    with pytest.raises(ValueError):convert(1e308,'day','s')
    with pytest.raises(ValueError):convert(5e-324,'s','day')
    p=example('catalyst-incidence');before=p.model_dump_json(by_alias=True);c=compile_model(p.model);assert not c.initial.flags.writeable and not c.reactants.flags.writeable;assert p.model_dump_json(by_alias=True)==before


def test_population_boundary_permutation_and_stability_adversary(monkeypatch):
    from aetherbio.analysis import local_stability
    p=edited(example('predator-prey'),lambda d:next(s for s in d['model']['states'] if s['id']=='y').update(initial=0.));r=simulate(p);assert r.status=='succeeded';np.testing.assert_array_equal(r.states[:,1],0)
    q=edited(p,lambda d:(d['model']['states'].reverse(),d['model']['parameters'].reverse()));np.testing.assert_array_equal(r.states,simulate(q).states)
    c=compile_model(example('logistic-growth').model);assert abs(local_stability(c,[0.])['jacobian'][0][0]-.5)<1e-6
    with pytest.raises(ValueError):local_stability(c,[-1.])
    monkeypatch.setattr(np.linalg,'eigvals',lambda _:np.array([np.inf]));
    with pytest.raises(ValueError,match='nonfinite eigenvalue'):local_stability(c,[10.])


def test_markov_reference_and_saturation_conservation():
    from scipy.linalg import expm
    p=edited(example('stochastic-transfer'),lambda d:d['experiment'].update(samples=2,t_end=2.));generator=np.array([[-.4,.1],[.4,-.1]]);expected=float((expm(generator*2)@np.array([1.,0.]))[0]);values=[]
    for i in range(1600):
        r=simulate(p,p.experiment.model_copy(update={'seed':19,'stream':[i]}));assert r.status=='succeeded';values.append(int(r.states[-1,0]))
    assert abs(np.mean(values)-expected)<5*math.sqrt(expected*(1-expected)/len(values))
    r=simulate(example('enzyme-saturation'));assert r.status=='succeeded' and r.diagnostics['scaled_total_drift']<1e-7
    # Finite positive substrate and Km must not silently produce a zero rate via overflow.
    raw=example('enzyme-saturation').model_dump(by_alias=True);rate=raw['model']['reactions'][0]['rate'];rate.update(km=1e308);p=Project.model_validate(raw);c=compile_model(p.model);y=np.full(len(c.ids),1e308);assert math.isclose(c.rates(y)[0],rate['vmax']/2,rel_tol=1e-14)


def test_boolean_permutation_cap_and_compartment_limits():
    p=example('boolean-clock');q=edited(p,lambda d:d['model']['nodes'].reverse());np.testing.assert_array_equal(simulate(p).states,simulate(q).states)
    r=simulate(edited(p,lambda d:d['experiment'].update(event_cap=1)));assert r.status=='failed' and not r.diagnostics.get('cycle')
    p=edited(example('latent-compartments'),lambda d:next(v for v in d['model']['parameters'] if v['id']=='sigma').update(value=0.));r=simulate(p);assert r.status=='succeeded' and r.diagnostics['idealized_threshold'] is None
    I=r.ids.index('I');gamma=next(v.value for v in p.model.parameters if v.id=='gamma');np.testing.assert_allclose(r.states[:,I],r.states[0,I]*np.exp(-gamma*r.time),atol=1e-6)
    p=edited(example('closed-compartments'),lambda d:(next(s for s in d['model']['states'] if s['id']=='I').update(initial=0.),next(s for s in d['model']['states'] if s['id']=='S').update(initial=1.)));r=simulate(p);np.testing.assert_array_equal(r.states[:,r.ids.index('I')],0)
    with pytest.raises(ValueError):edited(p,lambda d:[s.update(initial=0.) for s in d['model']['states']])


def test_failed_integration_cli_nonzero_and_fingerprint(tmp_path,capsys):
    p=example('exponential-decay');p=edited(p,lambda d:d['experiment'].update(event_cap=1));path=tmp_path/'bad.json';path.write_text(p.model_dump_json(by_alias=True),encoding='utf-8');assert main(['run',str(path),'--out',str(tmp_path/'failed')])==4;out=open_result(tmp_path/'failed');assert out.status=='failed' and out.diagnostics.get('reason')
    q=example('reversible-transfer');refined=edited(q,lambda d:d['experiment'].update(rtol=1e-10));assert scientific(q)[0]==scientific(refined)[0] and scientific(q)[1]!=scientific(refined)[1]


def test_cancelled_animation_never_published(tmp_path):
    from aetherbio.studio.jobs import Jobs
    from aetherbio.storage import write_result
    p=example('reversible-transfer');source=write_result(simulate(p),tmp_path/'source')
    jobs=Jobs(tmp_path/'jobs')
    try:
        job=jobs.submit(p,'a'*64,'animation',{'source':str(source),'timeline':{'fps':30,'duration':10,'resolution':[1280,720]}})
        terminal=jobs.cancel(job['id'])
        assert terminal['status']=='cancelled' and not terminal['film_available']
        assert not (jobs.films/job['id']).exists()
        assert not (jobs.stage/job['id']).exists()
    finally:jobs.close()


@pytest.mark.parametrize('name', ['reversible-transfer','enzyme-saturation','catalyst-incidence','open-network','stochastic-decay','stochastic-transfer'])
def test_edited_reaction_gallery_roundtrip(name,tmp_path):
    p=example(name)
    def edit(d):
        rate=d['model']['reactions'][0]['rate'];rate['vmax' if 'vmax' in rate else 'k']*=1.5
    q=edited(p,edit);assert scientific(q)[0]!=scientific(p)[0]
    r=simulate(q);assert r.status=='succeeded'
    packet=exchange(r,'neutral',tmp_path/'packet');out=open_exchange(packet)
    np.testing.assert_array_equal(out.states,r.states);assert out.events==r.events


@pytest.mark.parametrize('name',examples())
@pytest.mark.parametrize('size',[(12.8,7.2),(7.2,12.8)])
def test_plot_data_axis_and_label_geometry(name,size):
    from aetherbio.render import _figure
    r=simulate(example(name));fig=_figure(r,size=size,axis_limits={'x':[float(r.time[0]),float(r.time[-1])]});ax=fig.axes[0]
    t,y,_=recorded_states(r) if r.project.experiment.method=='SSA' else (r.time,r.states,None)
    for j,line in enumerate(ax.lines):
        np.testing.assert_array_equal(line.get_xdata(),t);np.testing.assert_array_equal(line.get_ydata(),y[:,j])
    np.testing.assert_allclose(ax.get_xlim(),[r.time[0],r.time[-1]],rtol=0,atol=1e-12)
    fig.canvas.draw();renderer=fig.canvas.get_renderer()
    for labels in (ax.get_xticklabels(),ax.get_yticklabels()):
        boxes=[label.get_window_extent(renderer) for label in labels if label.get_visible() and label.get_text()]
        # Locator may provide off-axis labels that are not drawn; ignore those.
        inside=[b for b in boxes if b.x0>=0 and b.y0>=0 and b.x1<=fig.bbox.width and b.y1<=fig.bbox.height]
        assert all(not a.overlaps(b) for i,a in enumerate(inside) for b in inside[i+1:]),name
    fig.clear()

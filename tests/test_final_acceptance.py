"""Criterion-level tests closing the remaining A–F scientific gates.

Randomized checks use independent closed forms or structural properties, fixed
seeds, and 60 cases per applicable population/model invariant.
"""
from dataclasses import replace
import csv
import json
import math
from xml.etree import ElementTree as ET

import numpy as np
import pytest
from aetherbio.cli import example
from aetherbio.core import SCOPE, compile_model, simulate
from aetherbio.analysis import analyze, local_stability, run_plan, summarize
from aetherbio.schema import Project
from aetherbio.render import render, render_plate, animate, timeline
from aetherbio.storage import write_result, open_result, exchange, open_exchange


def edit(project, fn):
    raw=project.model_dump(by_alias=True);fn(raw);return Project.model_validate(raw)


@pytest.mark.parametrize('name', ['stochastic-decay','stochastic-transfer'])
def test_negative_count_rejected(name):
    with pytest.raises(ValueError):
        edit(example(name),lambda d:d['model']['species'][0].update(initial=-1))


@pytest.mark.parametrize('km',[0.,-1.,-1e-20])
def test_nonpositive_km_rejected(km):
    with pytest.raises(ValueError):
        edit(example('enzyme-saturation'),lambda d:d['model']['reactions'][0]['rate'].update(km=km))


def test_failed_solver_has_no_stability_claim():
    p=edit(example('exponential-decay'),lambda d:d['experiment'].update(event_cap=1))
    r=simulate(p);assert r.status=='failed'
    answer=analyze(r,'equilibria');assert answer['analysis_available'] is False
    assert 'candidates' not in answer and 'eigenvalues' not in answer and answer['reason']


def test_lv_complex_eigenvalues_independent_oracle():
    p=edit(example('predator-prey'),lambda d:[a.update(value={'alpha':.7,'gamma':1.3,'beta':.2,'delta':.4}[a['id']]) for a in d['model']['parameters']])
    c=compile_model(p.model);out=local_stability(c,[1.3/.4,.7/.2]);assert out['classification']=='inconclusive_or_neutral'
    eig=np.array(out['eigenvalues']);np.testing.assert_allclose(eig[:,0],0,atol=1e-5)
    np.testing.assert_allclose(np.sort(eig[:,1]),[-math.sqrt(.7*1.3),math.sqrt(.7*1.3)],atol=1e-5)


def test_boolean_nonzero_transient():
    p=edit(example('boolean-clock'),lambda d:d['model']['nodes'][1].update(initial=1))
    # Build a genuinely transient map: constant x=0, y copies x, start 11.
    p=edit(p,lambda d:(d['model']['nodes'][0].update(initial=1,inputs=[],table=[0]),d['model']['nodes'][1].update(initial=1)))
    r=simulate(p);assert r.status=='succeeded';np.testing.assert_array_equal(r.states[:4],[[1,1],[0,1],[0,0],[0,0]])
    assert r.diagnostics['cycle']=={'transient':2,'period':1}


POPULATION_EXAMPLES=('exponential-decay','logistic-growth','predator-prey','logistic-prey','competition')


def population_case(name,initial,coefficients):
    """Independent checks shared by deterministic and Hypothesis case generators."""
    def change(d):
        for s,v in zip(d['model']['states'],initial):s['initial']=float(v)
        for i,p in enumerate(d['model']['parameters']):
            v=coefficients[i];key=p['id']
            p['value']=float(4+4*v if key in ('K','Kx','Ky') else -.3+.6*v if key=='r' and name=='exponential-decay' else .05+.35*v)
        d['experiment'].update(t_end=3.,samples=31,method='DOP853')
    p=edit(example(name),change);r=simulate(p);assert r.status=='succeeded';assert np.min(r.states)>=-1e-8
    q=edit(p,lambda d:(d['model']['states'].reverse(),d['model']['parameters'].reverse()))
    np.testing.assert_array_equal(simulate(q).states,r.states)
    def minutes(d):
        d['model']['time_unit']='min'
        for a in d['model']['parameters']:
            if 's^-1' in a['unit']:a['value']*=60;a['unit']=a['unit'].replace('s^-1','min^-1')
        d['experiment']['t_end']/=60
    q=edit(p,minutes);rq=simulate(q);assert rq.status=='succeeded';np.testing.assert_allclose(rq.time,r.time,atol=1e-14);np.testing.assert_allclose(rq.states,r.states,rtol=1e-7,atol=1e-8)
    a={x.id:x.value for x in p.model.parameters};x=r.states[:,0]
    if name=='exponential-decay':np.testing.assert_allclose(x,x[0]*np.exp(a['r']*r.time),atol=1e-6,rtol=1e-6)
    elif name=='logistic-growth':
        target=a['K']/(1+(a['K']/x[0]-1)*np.exp(-a['r']*r.time));np.testing.assert_allclose(x,target,atol=1e-6,rtol=1e-6)
    elif name=='predator-prey':
        assert np.all(r.states>0);y=r.states[:,1];inv=a['delta']*x-a['gamma']*np.log(x)+a['beta']*y-a['alpha']*np.log(y);assert np.max(np.abs(inv-inv[0]))<1e-5
    elif name in ('logistic-prey','competition'):
        assert np.max(x)<=max(x[0],a['K'] if name=='logistic-prey' else a['Kx'])+1e-6
        if name=='competition':assert np.max(r.states[:,1])<=max(r.states[0,1],a['Ky'])+1e-6
    # Every generated model also exercises each independent zero-state boundary.
    for ident in r.ids:
        boundary=edit(p,lambda d:next(s for s in d['model']['states'] if s['id']==ident).update(initial=0.))
        rb=simulate(boundary);assert rb.status=='succeeded';np.testing.assert_array_equal(rb.states[:,rb.ids.index(ident)],0.)


@pytest.mark.parametrize('name',POPULATION_EXAMPLES)
def test_population_invariant_matrix_60_cases(name):
    rng=np.random.default_rng(20261206)
    for _ in range(60):population_case(name,rng.uniform(.2,3,2),rng.uniform(0,1,6))


@pytest.mark.parametrize('name',POPULATION_EXAMPLES)
def test_hypothesis_population_positivity_units_relabeling(name):
    pytest.importorskip('hypothesis')
    from hypothesis import given,settings,strategies as st
    finite=lambda lo,hi:st.floats(lo,hi,allow_nan=False,allow_infinity=False)
    @settings(max_examples=60,deadline=None,derandomize=True)
    @given(st.tuples(finite(.2,3),finite(.2,3)),st.lists(finite(0,1),min_size=6,max_size=6))
    def check(initial,coefficients):population_case(name,initial,coefficients)
    check()


@pytest.mark.parametrize('name',['reversible-transfer','enzyme-saturation','catalyst-incidence','closed-compartments','latent-compartments','negative-feedback'])
def test_other_continuous_family_invariants_60_cases(name):
    rng=np.random.default_rng(291)
    for _ in range(60):
        def change(d):
            m=d['model'];rows=m.get('species',m.get('states',[]))
            for row in rows:row['initial']=float(rng.uniform(.1,2.))
            d['experiment'].update(t_end=2.,samples=21)
        p=edit(example(name),change);r=simulate(p);assert r.status=='succeeded';assert np.min(r.states)>=-1e-8
        if name!='negative-feedback':np.testing.assert_allclose(r.states.sum(axis=1),r.states[0].sum(),rtol=1e-7,atol=1e-9)
        if name=='catalyst-incidence':np.testing.assert_allclose(r.states[:,r.ids.index('C')],r.states[0,r.ids.index('C')],atol=1e-10)
        if name=='negative-feedback':assert np.max(r.states)<=max(1.,r.states[0,0])+1e-6


def test_generic_reaction_and_boolean_properties_60_cases():
    rng=np.random.default_rng(807)
    for i in range(60):
        # Generic count transfer; total conserved exactly, no implicit conversion.
        p=edit(example('stochastic-transfer'),lambda d:d['model']['species'][0].update(initial=int(rng.integers(1,21))))
        r=simulate(p,p.experiment.model_copy(update={'seed':i}));assert r.status=='succeeded' and r.states.dtype==np.int64;np.testing.assert_array_equal(r.states.sum(axis=1),r.states[0].sum())
        # Independently apply two arbitrary unary Boolean truth tables simultaneously.
        x,y=map(int,rng.integers(0,2,2));a,b=rng.integers(0,2,(2,2)).tolist()
        p=edit(example('boolean-clock'),lambda d:(d['model']['nodes'][0].update(initial=x,inputs=['y'],table=a),d['model']['nodes'][1].update(initial=y,inputs=['x'],table=b)))
        r=simulate(p);expected=[(x,y)]
        for _ in range(len(r.time)-1):x,y=a[y],b[x];expected.append((x,y))
        np.testing.assert_array_equal(r.states,expected)


def test_sweep_order_and_incompatible_units():
    p=example('logistic-growth');axes={'parameter:K':[5.,10.,20.],'initial:N':[0.,1.,2.,4.]};a=run_plan(p,{'kind':'sweep','axes':axes});b=run_plan(p,{'kind':'sweep','axes':dict(reversed(list(axes.items())))})
    assert [i for i,_ in a.cases]==[i for i,_ in b.cases]
    for (_,x),(_,y) in zip(a.cases,b.cases):assert x.project==y.project;np.testing.assert_array_equal(x.states,y.states)
    r=simulate(p)
    with pytest.raises(ValueError,match='incompatible'):summarize([('first',r),('second',replace(r,units=('mol/L',)))])


@pytest.mark.parametrize('name',['closed-compartments','latent-compartments'])
def test_teaching_scope_all_export_surfaces(name,tmp_path):
    from PIL import Image
    r=simulate(example(name));assert r.status=='succeeded' and r.diagnostics['scope']==SCOPE
    folder=write_result(r,tmp_path/'run');assert open_result(folder).diagnostics['scope']==SCOPE
    for n in ('result.json','diagnostics.json'):assert json.loads((folder/n).read_text())['scope']==SCOPE
    for kind in ('summary','equilibria','conservation'):assert analyze(r,kind)['scope']==SCOPE
    packet=exchange(r,'neutral',tmp_path/'packet');assert open_exchange(packet).diagnostics['scope']==SCOPE
    assert json.loads((packet/'exchange.json').read_text())['scope']==SCOPE
    standalone=exchange(r,'csv',tmp_path/'data.csv')
    for p in (standalone,packet/'states.csv'):
        with p.open(newline='',encoding='utf-8') as f:assert all(row['scope']==SCOPE for row in csv.DictReader(f))
    for path in (render(r,'fractions',tmp_path/'plot.svg'),render_plate(r,['trajectory','fractions'],tmp_path/'plate.svg')):assert SCOPE in ' '.join(ET.parse(path).getroot().itertext())
    png=render(r,'trajectory',tmp_path/'plot.png')
    with Image.open(png) as im:assert im.info['Description']==SCOPE
    assert all(f['scope']==SCOPE for f in timeline(r,2,1))
    frames=animate(r,{'fps':2,'duration':1,'resolution':[1280,720]},tmp_path/'frames')
    for p in frames.glob('*.png'):
        with Image.open(p) as im:assert im.info['Description']==SCOPE
    assert all(f['scope']==SCOPE for f in json.loads((frames/'timeline.json').read_text()))


def test_neutral_scope_semantic_mismatch_even_if_rehashed(tmp_path):
    from aetherbio.storage import ArtifactCorrupt, digest
    p=exchange(simulate(example('closed-compartments')),'neutral',tmp_path/'packet');f=p/'exchange.json';meta=json.loads(f.read_text());meta.pop('content_sha256');meta['scope']='Empirical observation';meta['content_sha256']=digest(meta);f.write_text(json.dumps(meta))
    with pytest.raises(ArtifactCorrupt,match='scope'):open_exchange(p)

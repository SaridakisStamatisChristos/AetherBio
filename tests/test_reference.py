import math
from dataclasses import replace
import numpy as np
import pytest
from aetherbio.cli import example,examples
from aetherbio.schema import Project
from aetherbio.core import compile_model,simulate,hill
from aetherbio.analysis import analyze,equilibria,run_plan,summarize

def changed(p,fn):
    d=p.model_dump(by_alias=True);fn(d);return Project.model_validate(d)

def param(d,k,v):next(p for p in d['model']['parameters'] if p['id']==k)['value']=v

@pytest.mark.parametrize('name',examples())
def test_gallery(name):
    p=example(name);r=simulate(p);assert r.status=='succeeded';assert len(r.time)==p.experiment.samples;assert np.isfinite(r.states).all();assert np.min(r.states)>=-1e-8

@pytest.mark.parametrize('method,tol',[('RK45',1e-6),('DOP853',1e-7),('Radau',1e-6),('BDF',1e-5)])
def test_decay(method,tol):
    p=changed(example('exponential-decay'),lambda d:d['experiment'].update(method=method));r=simulate(p);assert np.max(abs(r.states[:,0]-10*np.exp(-.2*r.time)))<=tol

@pytest.mark.parametrize('n,r',[(0,1),(2,0),(20,.5),(2,.5),(10,1)])
def test_logistic(n,r):
    def edit(d):d['model']['states'][0]['initial']=n;param(d,'r',r)
    result=simulate(changed(example('logistic-growth'),edit));ref=np.zeros_like(result.time) if not n else 10/(1+(10/n-1)*np.exp(-r*result.time));np.testing.assert_allclose(result.states[:,0],ref,rtol=1e-6,atol=1e-6)

def test_time_conversion():
    p=example('logistic-growth');r=simulate(p)
    def edit(d):
        d['model']['time_unit']='min';d['experiment']['t_end']/=60
        for q in d['model']['parameters']:
            if q['id']=='r':q.update(value=q['value']*60,unit='min^-1')
    x=simulate(changed(p,edit));np.testing.assert_allclose(x.time,r.time,atol=1e-12);np.testing.assert_allclose(x.states,r.states,rtol=1e-10)

def test_lv():
    p=example('predator-prey');r=simulate(p);x,y=r.states.T;H=x-np.log(x)+y-np.log(y);assert np.max(abs(H-H[0]))<1e-5
    eq=equilibria(p)['candidates'][1];assert eq['classification']=='inconclusive_or_neutral';np.testing.assert_allclose(sorted(abs(complex(*v)) for v in eq['eigenvalues']),[1,1],rtol=1e-5)

def test_competition_singular():
    def edit(d):param(d,'axy',1);param(d,'ayx',1);param(d,'Ky',10)
    assert 'Singular' in ' '.join(equilibria(changed(example('competition'),edit))['notes'])

def test_logistic_stability():
    eq=equilibria(example('logistic-growth'))['candidates'];assert eq[0]['classification']=='unstable';assert eq[1]['classification']=='locally_asymptotically_stable'
    assert abs(eq[1]['jacobian'][0][0]+.5)<1e-6

def test_reaction_oracles():
    r=simulate(example('reversible-transfer'));a=.4+1.6*np.exp(-.5*r.time);np.testing.assert_allclose(r.states[:,0],a,atol=1e-6);np.testing.assert_allclose(r.states.sum(axis=1),2,atol=1e-8)
    c=compile_model(example('catalyst-incidence').model);np.testing.assert_array_equal(c.stoichiometry[:,0],[-1,1,0]);np.testing.assert_array_equal(c.reactants[:,0],[1,0,1]);np.testing.assert_array_equal(c.products[:,0],[0,1,1]);np.testing.assert_allclose(c.rhs(0,np.array([2,0,3.])),[-2.4,2.4,0]);assert not analyze(simulate(example('open-network')),'conservation')['total_conserved']

def test_two_reactants():
    def edit(d):d['model']['reactions']=[{'id':'pair','reactants':{'A':2},'products':{'B':1},'rate':{'kind':'count_mass_action','k':1.,'unit':'s^-1'}}]
    c=compile_model(changed(example('stochastic-transfer'),edit).model)
    for n,v in [(0,0),(1,0),(2,1),(5,10)]:assert c.rates(np.array([n,0]))[0]==v

@pytest.mark.parametrize('seed',range(100))
def test_count_conservation(seed):
    p=changed(example('stochastic-transfer'),lambda d:d['experiment'].update(seed=seed));r=simulate(p);assert r.status=='succeeded';assert r.states.dtype==np.int64;assert np.all(r.states.sum(axis=1)==1);assert all(t<=r.time[-1] for t,_ in r.events)

def test_count_distribution():
    p=changed(example('stochastic-decay'),lambda d:d['experiment'].update(t_end=math.log(2)/.2,samples=2));values=[]
    for i in range(4000):
        e=p.experiment.model_copy(update={'seed':42,'stream':[i]});r=simulate(p,e);assert r.status=='succeeded';values.append(r.states[-1,0])
    assert abs(np.mean(values)-10)<5*math.sqrt(5/4000);assert abs(np.var(values,ddof=1)-5)<1

def test_hill():
    assert hill(0,1,2)==0 and hill(1,1,2)==.5 and hill(1e300,1e-300,10)==1
    xs=np.geomspace(1e-10,1e10,100);assert np.all(np.diff([hill(x,1,3) for x in xs])>=0)
    q=equilibria(example('negative-feedback'))['candidates'][0];assert abs(q['state'][0]-(math.sqrt(5)-1)/2)<1e-7

@pytest.mark.parametrize('x,y',[(0,0),(0,1),(1,0),(1,1)])
def test_boolean(x,y):
    p=changed(example('boolean-clock'),lambda d:[n.update(initial=v) for n,v in zip(d['model']['nodes'],[x,y])]);r=simulate(p);expected=[]
    for _ in range(len(r.time)):expected.append([x,y]);x,y=1-x,x
    np.testing.assert_array_equal(r.states,expected);assert r.diagnostics['cycle']['period']==2

def test_hypothetical_compartments():
    for name in ['closed-compartments','latent-compartments']:
        p=changed(example(name),lambda d:param(d,'beta',0));r=simulate(p);assert np.max(abs(r.states.sum(axis=1)-1))<1e-7
        if name=='closed-compartments':np.testing.assert_allclose(r.states[:,1],.01*np.exp(-.1*r.time),atol=1e-7)
        q=simulate(changed(p,lambda d:param(d,'gamma',0)));assert q.diagnostics['idealized_threshold'] is None

def test_sweep_and_replicates():
    r=run_plan(example('logistic-growth'),{'kind':'sweep','axes':{'parameter:K':[3,4,5],'initial:N':[0,1,2,6]}});assert len(r.cases)==12;assert r.summary['counts']['succeeded']==12
    q=run_plan(example('stochastic-decay'),{'kind':'replicates','replicates':1});assert q.summary['sd'] is None
    failed=replace(q.cases[0][1],status='failed');s=summarize([*q.cases,('failed',failed)]);assert s['counts']['failed']==1 and s['counts']['succeeded']==1

def test_cap_and_zero_horizon():
    p=changed(example('exponential-decay'),lambda d:d['experiment'].update(event_cap=1));assert simulate(p).status=='failed'
    p=changed(p,lambda d:d['experiment'].update(t_end=0,samples=1));r=simulate(p);assert r.status=='succeeded';assert r.states.shape==(1,1)

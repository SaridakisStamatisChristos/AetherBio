import numpy as np
import pytest
from aetherbio.cli import example
from aetherbio.core import simulate,compile_model,hill
from aetherbio.schema import Project

def test_random_channel_oracle():
    rng=np.random.default_rng(42)
    for _ in range(100):
        raw=example('catalyst-incidence').model_dump(by_alias=True);a,b,c=rng.uniform(.01,5,3);k=float(rng.uniform(0,2));raw['model']['reactions'][0]['rate']['k']=k
        comp=compile_model(Project.model_validate(raw).model);y=np.array([a,b,c]);np.testing.assert_allclose(comp.rhs(0,y),[-k*a*c,k*a*c,0],rtol=1e-14,atol=1e-14)
        raw['model']['species'].reverse();comp2=compile_model(Project.model_validate(raw).model);np.testing.assert_array_equal(comp.stoichiometry,comp2.stoichiometry);np.testing.assert_allclose(comp.rhs(0,y),comp2.rhs(0,y))

def test_hypothesis_properties():
    h=pytest.importorskip('hypothesis');from hypothesis import given,settings,strategies as st
    @settings(max_examples=100,deadline=None)
    @given(st.floats(0,100,allow_nan=False,allow_infinity=False),st.floats(.1,100,allow_nan=False,allow_infinity=False),st.floats(0,2,allow_nan=False,allow_infinity=False))
    def logistic(n,K,r):
        d=example('logistic-growth').model_dump(by_alias=True);d['model']['states'][0]['initial']=n
        for p in d['model']['parameters']:p['value']=K if p['id']=='K' else r
        result=simulate(Project.model_validate(d));assert result.status=='succeeded';ref=np.zeros_like(result.time) if not n else K/(1+(K/n-1)*np.exp(-r*result.time));np.testing.assert_allclose(result.states[:,0],ref,rtol=1e-5,atol=1e-6)
    @settings(max_examples=100,deadline=None)
    @given(st.floats(0,1e6,allow_nan=False,allow_infinity=False),st.floats(0,1e6,allow_nan=False,allow_infinity=False),st.floats(.001,1000,allow_nan=False,allow_infinity=False),st.floats(1,20,allow_nan=False,allow_infinity=False))
    def monotone(x,y,K,n):
        assert 0<=hill(min(x,y),K,n)<=hill(max(x,y),K,n)<=1
    logistic();monotone()

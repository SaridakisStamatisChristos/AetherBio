import copy,json,math
import pytest
from aetherbio.cli import example
from aetherbio.schema import Project
from aetherbio.core import simulate
from aetherbio.storage import read_json,ArtifactCorrupt

def setpath(d,path,val):
    a=d
    for k in path[:-1]:a=a[k]
    a[path[-1]]=val

@pytest.mark.parametrize('name,path,value',[
('logistic-growth',['model','states',0,'initial'],-1),('logistic-growth',['model','states',0,'initial'],True),('logistic-growth',['model','states',0,'initial'],float('nan')),('logistic-growth',['model','states',0,'initial'],float('inf')),('logistic-growth',['model','parameters',1,'value'],0),('logistic-growth',['model','parameters',0,'unit'],'kg'),('logistic-growth',['model','parameters',0,'value'],-1),('logistic-growth',['experiment','method'],'SSA'),('logistic-growth',['experiment','samples'],0),('logistic-growth',['experiment','samples'],True),('logistic-growth',['experiment','t_end'],-1),('logistic-growth',['experiment','t_end'],float('inf')),('logistic-growth',['experiment','times'],[0.,0.]),('logistic-growth',['experiment','rtol'],0),('logistic-growth',['experiment','atol_scale'],0),('logistic-growth',['experiment','max_step'],0),('logistic-growth',['experiment','event_cap'],0),('logistic-growth',['experiment','seed'],-1),('reversible-transfer',['model','species',0,'id'],'../x'),('reversible-transfer',['model','species',1,'id'],'A'),('reversible-transfer',['model','species',0,'unit'],'count'),('reversible-transfer',['model','compartments',0,'volume'],0),('reversible-transfer',['model','reactions',0,'reactants'],{'A':1.5}),('reversible-transfer',['model','reactions',0,'reactants'],{'C':1}),('reversible-transfer',['model','reactions',0,'reactants'],{'A':2,'B':1}),('reversible-transfer',['model','reactions',0,'rate','kind'],'arbitrary'),('reversible-transfer',['model','reactions',0,'rate','k'],-1),('stochastic-transfer',['model','species',0,'initial'],1.5),('stochastic-transfer',['model','species',0,'initial'],2**63),('stochastic-transfer',['model','reactions',0,'rate','kind'],'mass_action'),('boolean-clock',['model','nodes',0,'initial'],True),('boolean-clock',['model','nodes',0,'table'],[0]),('boolean-clock',['model','nodes',0,'table'],[1,2]),('boolean-clock',['model','nodes',0,'inputs'],['missing']),('boolean-clock',['experiment','samples'],3),('negative-feedback',['model','parameters',2,'value'],0),('closed-compartments',['model','states',0,'unit'],'count')])
def test_invalid_schema(name,path,value):
    d=example(name).model_dump(by_alias=True);setpath(d,path,value)
    with pytest.raises(ValueError):Project.model_validate(d)

def test_duplicate_nonfinite_json(tmp_path):
    p=tmp_path/'bad.json';p.write_text('{"a":1,"a":2}')
    with pytest.raises(ArtifactCorrupt):read_json(p)
    p.write_text('{"a":NaN}')
    with pytest.raises(ArtifactCorrupt):read_json(p)

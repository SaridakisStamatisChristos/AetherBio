"""Versioned finite unit registry. Count, amount and abstract states are distinct."""
from __future__ import annotations
from dataclasses import dataclass
import math
from typing import cast
Dimensions=tuple[int,int,int,int,int]
VERSION='v1'
AVOGADRO=6.02214076e23
TIME={'s':1.,'min':60.,'h':3600.,'day':86400.,'dimensionless':1.}
@dataclass(frozen=True)
class Unit:
    dimensions:Dimensions
    scale:float

BASE={'s':Unit((0,0,1,0,0),1),'min':Unit((0,0,1,0,0),60),'h':Unit((0,0,1,0,0),3600),'day':Unit((0,0,1,0,0),86400),'mol':Unit((1,0,0,0,0),1),'L':Unit((0,1,0,0,0),1),'mol/L':Unit((1,-1,0,0,0),1),'count':Unit((0,0,0,1,0),1),'dimensionless':Unit((0,0,0,0,0),1),'abstract_time':Unit((0,0,0,0,1),1),'L/mol':Unit((-1,1,0,0,0),1)}
def unit(name:str)->Unit:
    """Resolve only the finite declared vocabulary and its typed inverse/rate forms."""
    if name in BASE:return BASE[name]
    if '*' in name:
        a,b=name.split('*',1);x,y=unit(a),unit(b);return Unit(cast(Dimensions,tuple(i+j for i,j in zip(x.dimensions,y.dimensions))),x.scale*y.scale)
    if name.endswith('^-1'):
        inverse=BASE['abstract_time'] if name=='dimensionless^-1' else BASE.get(name[:-3])
        if inverse is None:raise ValueError('unknown inverse unit: '+name)
        return Unit(cast(Dimensions,tuple(-i for i in inverse.dimensions)),1/inverse.scale)
    raise ValueError('unsupported unit: '+name)
def convert(value:float,source:str,target:str)->float:
    """Convert dimension-compatible scalar values, refusing silent loss of range."""
    if type(value) not in (int,float) or not math.isfinite(value):raise ValueError('finite scalar required')
    a,b=unit(source),unit(target)
    if a.dimensions!=b.dimensions:raise ValueError('incompatible unit dimensions')
    out=value*(a.scale/b.scale)
    if not math.isfinite(out) or (out==0 and value!=0):raise ValueError('unit conversion overflow or underflow')
    return out

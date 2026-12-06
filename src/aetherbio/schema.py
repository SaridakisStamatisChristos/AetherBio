"""Strict finite, declarative model contracts. No expression evaluation."""
from __future__ import annotations
from typing import Annotated, Literal
import math
from pydantic import BaseModel, ConfigDict, Field, model_validator

Token = Annotated[str, Field(pattern=r'^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$')]
Finite = Annotated[float, Field(allow_inf_nan=False)]
Nonneg = Annotated[float, Field(ge=0, allow_inf_nan=False)]
Positive = Annotated[float, Field(gt=0, allow_inf_nan=False)]
Count = Annotated[int, Field(ge=0, le=2**63-1)]
Stoich = Annotated[int, Field(ge=1, le=2)]
TimeUnit = Literal['s','min','h','day','dimensionless']
from .units import TIME, unit, convert

class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True, frozen=True, allow_inf_nan=False)

class Quantity(Strict):
    id: Token
    value: Finite
    unit: str

class State(Strict):
    id: Token
    initial: Nonneg
    unit: Literal['count','dimensionless']

class BaseModelFamily(Strict):
    time_unit: TimeUnit

class Population(BaseModelFamily):
    family: Literal['exponential','logistic','lotka_volterra','logistic_prey','competition','hill_feedback','sir_teaching','seir_teaching']
    states: list[State] = Field(min_length=1,max_length=4)
    parameters: list[Quantity] = Field(max_length=8)
    @model_validator(mode='after')
    def check(self):
        names = {
            'exponential':('N',), 'logistic':('N',), 'lotka_volterra':('x','y'),
            'logistic_prey':('x','y'), 'competition':('x','y'), 'hill_feedback':('x',),
            'sir_teaching':('S','I','R'), 'seir_teaching':('S','E','I','R')}
        pnames = {
            'exponential':('r',), 'logistic':('r','K'), 'lotka_volterra':('alpha','beta','delta','gamma'),
            'logistic_prey':('alpha','beta','delta','gamma','K'),
            'competition':('rx','ry','Kx','Ky','axy','ayx'), 'hill_feedback':('a','b','K','n'),
            'sir_teaching':('beta','gamma'), 'seir_teaching':('beta','gamma','sigma')}
        if set(s.id for s in self.states)!=set(names[self.family]) or len(self.states)!=len(names[self.family]):
            raise ValueError('incorrect or duplicate state IDs for family')
        if set(p.id for p in self.parameters)!=set(pnames[self.family]) or len(self.parameters)!=len(pnames[self.family]):
            raise ValueError('incorrect or duplicate parameter IDs')
        units={s.unit for s in self.states}
        if len(units)!=1: raise ValueError('mixed state units')
        u=next(iter(units)); inv=f'{self.time_unit}^-1'
        if self.family=='hill_feedback' and (u!='dimensionless' or self.time_unit!='dimensionless'):
            raise ValueError('Hill feedback requires dimensionless model')
        if self.family.endswith('_teaching') and (u!='dimensionless' or self.time_unit!='dimensionless'): raise ValueError('core compartment examples require dimensionless time and aggregate states')
        if self.family.endswith('_teaching') and (not math.isfinite(sum(s.initial for s in self.states)) or sum(s.initial for s in self.states)<=0): raise ValueError('finite positive total required')
        for p in self.parameters:
            expected = u if p.id in ('K','Kx','Ky') else 'dimensionless' if p.id in ('n','axy','ayx') else inv
            if self.family in ('lotka_volterra','logistic_prey') and p.id in ('beta','delta'):
                expected=f'{u}^-1*{inv}'
            if p.unit!=expected: raise ValueError(f'{p.id}: expected unit {expected}')
            if p.id=='n' and p.value<1: raise ValueError('Hill exponent >= 1')
            if p.id in ('K','Kx','Ky','b') or self.family in ('lotka_volterra','logistic_prey'):
                if p.value<=0: raise ValueError(f'{p.id}: must be positive')
            elif p.value<0 and self.family!='exponential': raise ValueError(f'{p.id}: must be nonnegative')
        return self

class Compartment(Strict):
    id: Token
    volume: Positive
    unit: Literal['L']
class Species(Strict):
    id: Token
    compartment: Token
    initial: Nonneg | Count
    unit: Literal['mol/L','count']
class MassAction(Strict):
    kind: Literal['mass_action','count_mass_action']
    k: Nonneg
    unit: str
class Saturation(Strict):
    kind: Literal['saturation']
    vmax: Nonneg
    km: Positive
    vmax_unit: str
    km_unit: Literal['mol/L']
class Reaction(Strict):
    id: Token
    reactants: dict[Token,Stoich]
    products: dict[Token,Stoich]
    rate: Annotated[MassAction|Saturation, Field(discriminator=None)]
class Network(BaseModelFamily):
    family: Literal['reaction_network']
    mode: Literal['concentration','count']
    compartments: list[Compartment] = Field(min_length=1,max_length=1)
    species: list[Species] = Field(min_length=1,max_length=256)
    reactions: list[Reaction] = Field(max_length=512)
    @model_validator(mode='after')
    def check(self):
        ids={s.id for s in self.species}; rids={r.id for r in self.reactions}
        if len(ids)!=len(self.species) or len(rids)!=len(self.reactions): raise ValueError('duplicate IDs')
        u='count' if self.mode=='count' else 'mol/L'
        for s in self.species:
            if s.compartment!=self.compartments[0].id or s.unit!=u: raise ValueError('invalid compartment or species unit')
            if self.mode=='count' and (type(s.initial) is not int or s.initial>2**63-1): raise ValueError('explicit int64 count required')
        if self.time_unit=='dimensionless': raise ValueError('reaction network needs physical time')
        t=self.time_unit+'^-1'
        for r in self.reactions:
            if not set(r.reactants)|set(r.products): raise ValueError('empty reaction')
            if (set(r.reactants)|set(r.products))-ids: raise ValueError('unknown species')
            order=sum(r.reactants.values())
            if order>2: raise ValueError('unsupported reaction order')
            if isinstance(r.rate,Saturation):
                if self.mode!='concentration' or order!=1 or sum(r.products.values())!=1 or r.rate.vmax_unit!='mol/L*'+t:
                    raise ValueError('invalid saturation convention')
            else:
                expected_kind='count_mass_action' if self.mode=='count' else 'mass_action'
                expected_unit= t if self.mode=='count' or order==1 else ('mol/L*'+t if order==0 else 'L/mol*'+t)
                if r.rate.kind!=expected_kind or r.rate.unit!=expected_unit: raise ValueError(f'{r.id}: incorrect rate convention/unit; expected {expected_kind} {expected_unit}')
        return self
class Node(Strict):
    id: Token
    initial: Literal[0,1]
    inputs: list[Token] = Field(max_length=8)
    table: list[Literal[0,1]] = Field(max_length=256)
    @model_validator(mode='before')
    @classmethod
    def binary(cls,v):
        if isinstance(v,dict) and (type(v.get('initial')) is not int or any(type(x) is not int for x in v.get('table',[]))):
            raise ValueError('strict binary integers required')
        return v
class Boolean(BaseModelFamily):
    family: Literal['boolean_network']
    time_unit: Literal['dimensionless']
    nodes: list[Node] = Field(min_length=1,max_length=256)
    @model_validator(mode='after')
    def check(self):
        ids={n.id for n in self.nodes}
        if len(ids)!=len(self.nodes): raise ValueError('duplicate node')
        for n in self.nodes:
            if set(n.inputs)-ids or len(set(n.inputs))!=len(n.inputs) or len(n.table)!=2**len(n.inputs): raise ValueError('invalid truth table')
        return self
class Trajectory(Strict):
    kind: Literal['trajectory']='trajectory'
    method: Literal['RK45','DOP853','Radau','BDF','SSA','boolean']
    t0: Finite=0.
    t_end: Finite|None=None
    samples: Annotated[int, Field(ge=1,le=100000)]|None=None
    times: list[Finite]|None=None
    rtol: Annotated[float,Field(ge=1e-12,le=1e-3)]=1e-8
    atol_scale: Positive=1e-10
    reference_scale: Positive=1.
    component_scales: dict[Token,Positive]|None=None
    max_step: Positive|None=None
    seed: Annotated[int, Field(ge=0,le=2**128-1)]=0
    stream: list[Annotated[int,Field(ge=0,le=2**32-1)]]=Field(default_factory=list,max_length=8)
    event_cap: Annotated[int,Field(ge=1,le=1000000)]=1000000
    @model_validator(mode='after')
    def grid(self):
        if self.times is not None:
            if self.samples is not None or self.t_end is not None or not 1<=len(self.times)<=100000 or any(b<=a for a,b in zip(self.times,self.times[1:])) or self.times[0]!=self.t0: raise ValueError('invalid explicit time grid')
        elif self.t_end is None or self.samples is None or self.t_end<self.t0 or ((self.t_end==self.t0)!=(self.samples==1)):
            raise ValueError('invalid inclusive time grid')
        return self
class Provenance(Strict):
    origin: Literal['synthetic_teaching']
    assumptions: list[str] = Field(min_length=1,max_length=32)
    source_refs: list[str] = Field(default_factory=list,max_length=32)
class Project(Strict):
    schema_: Literal['aetherbio.project/v1']=Field(alias='schema')
    project_id: Token
    title: Annotated[str, Field(min_length=1,max_length=256)]
    model: Annotated[Population|Network|Boolean, Field(discriminator='family')]
    experiment: Trajectory
    provenance: Provenance
    view: dict = Field(default_factory=dict)
    extensions: dict = Field(default_factory=dict)
    @model_validator(mode='after')
    def check(self):
        m=self.model; e=self.experiment
        if not math.isfinite(e.atol_scale*e.reference_scale) or e.atol_scale*e.reference_scale<=0:raise ValueError('invalid tolerance scale product')
        if e.component_scales is not None:
            ids={v.id for v in (m.species if isinstance(m,Network) else m.nodes if isinstance(m,Boolean) else m.states)}
            if set(e.component_scales)!=ids or any(not math.isfinite(e.atol_scale*v) or e.atol_scale*v<=0 for v in e.component_scales.values()):raise ValueError('component tolerance scales must match every state ID')
        expected='boolean' if isinstance(m,Boolean) else 'SSA' if isinstance(m,Network) and m.mode=='count' else 'ODE'
        if (e.method if e.method in ('boolean','SSA') else 'ODE')!=expected: raise ValueError('incompatible solver')
        if expected=='boolean':
            ts=e.times if e.times is not None else [e.t0,e.t_end]
            if any(not x.is_integer() or x<0 for x in ts): raise ValueError('Boolean ticks must be nonnegative integers')
            if e.times is None and e.samples!=int(e.t_end-e.t0)+1: raise ValueError('Boolean requires every tick')
            if e.times is not None and any(b-a!=1 for a,b in zip(ts,ts[1:])): raise ValueError('Boolean requires consecutive ticks')
        if any(':' not in k for k in self.extensions): raise ValueError('extensions must be namespaced')
        def inert(value,depth=0):
            if depth>16:raise ValueError('presentation metadata depth exceeded')
            if isinstance(value,dict):
                if len(value)>256 or any(type(k) is not str or len(k)>256 for k in value):raise ValueError('metadata object limit')
                for v in value.values():inert(v,depth+1)
            elif isinstance(value,list):
                if len(value)>4096:raise ValueError('metadata array limit')
                for v in value:inert(v,depth+1)
            elif isinstance(value,str):
                if len(value)>8192:raise ValueError('metadata string limit')
            elif type(value) is float and not math.isfinite(value):raise ValueError('nonfinite metadata')
            elif value is not None and type(value) not in (float,int,bool):raise ValueError('non-JSON metadata')
        inert(self.view);inert(self.extensions)
        return self

# Artifact metadata is independently schema-publishable. Binary contents and
# cross-artifact scientific consistency are verified in storage.open_result.
Hash = Annotated[str, Field(pattern=r'^[a-f0-9]{64}$')]
Terminal = Literal['succeeded','failed','cancelled']
class ArrayDescriptor(Strict):
    shape: list[Annotated[int,Field(ge=0,le=5_000_000)]] = Field(min_length=1,max_length=2)
    dtype: Literal['float64','int64']

class ResultMetadata(Strict):
    schema_: Literal['aetherbio.result/v1']=Field(alias='schema')
    run_id: str
    status: Terminal
    project_revision: Hash
    model_hash: Hash
    experiment_hash: Hash
    ids: list[Token]=Field(min_length=1,max_length=256)
    units: list[str]=Field(min_length=1,max_length=256)
    time_unit: Literal['s','dimensionless']
    scope: str
    arrays: dict[Literal['time','states','rates'],ArrayDescriptor]
    solver: Literal['RK45','DOP853','Radau','BDF','SSA','boolean']
    unit_registry: Literal['v1']
    environment: dict

class ExchangeMetadata(Strict):
    schema_: Literal['bio.exchange/v1']=Field(alias='schema')
    producer: Literal['AetherBio']
    source_model_hash: Hash
    experiment_hash: Hash
    project_revision: Hash|None=None  # earlier development packets remain readable
    units: dict[Token,str]
    time_unit: Literal['s','dimensionless']
    provenance: Provenance
    assumptions: list[str]
    diagnostic_status: Terminal
    method: Literal['RK45','DOP853','Radau','BDF','SSA','boolean']
    scope: str
    license: str
    artifact_paths: list[str]
    array_descriptors: dict[Literal['states','time'],list[int]]
    native_compatibility: Literal['UNVERIFIED']
    artifact_hashes: dict[str,Hash]
    content_sha256: Hash
    lossy_conversion: dict[str,str]|None=None

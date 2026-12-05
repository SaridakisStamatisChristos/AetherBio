"""Pure numerical compiler and bounded simulation kernels."""
from __future__ import annotations
from dataclasses import dataclass
from typing import Callable
import math
import numpy as np
from scipy.integrate import solve_ivp
import scipy
from scipy.special import expit
from scipy.linalg import null_space
from .schema import Project, Population, Network, Boolean, Saturation, TIME
from .errors import ResourceLimit
from .units import convert

SCOPE='Synthetic mathematical model prediction; not an empirical biological observation or clinical forecast.'

@dataclass(frozen=True)
class CompiledModel:
    ids: tuple[str,...]
    units: tuple[str,...]
    initial: np.ndarray
    rhs: Callable | None
    reaction_ids: tuple[str,...]=()
    reactants: np.ndarray | None=None
    products: np.ndarray | None=None
    rates: Callable | None=None
    exact_count: bool=False
    def __post_init__(self):
        for a in (self.initial,self.reactants,self.products):
            if a is not None: a.setflags(write=False)
    @property
    def stoichiometry(self):
        return None if self.reactants is None else self.products-self.reactants

@dataclass(frozen=True)
class RunResult:
    project: Project
    ids: tuple[str,...]
    units: tuple[str,...]
    time: np.ndarray
    states: np.ndarray
    status: str
    diagnostics: dict
    events: tuple[tuple[float,str],...]=()
    rates: np.ndarray | None=None
    def __post_init__(self):
        for a in (self.time,self.states,self.rates):
            if a is not None: a.setflags(write=False)

def hill(x:float,K:float,n:float)->float:
    if not all(math.isfinite(v) for v in (x,K,n)) or x<0 or K<=0 or n<1:raise ValueError('Hill domain violation')
    if x==0: return 0.
    return float(expit(n*(math.log(x)-math.log(K))))

def compile_model(m:Population|Network|Boolean)->CompiledModel:
    """Compile validated families into a canonical state order and pure evaluator."""
    # Revalidate to prevent mutable nested objects from bypassing initial validation.
    m=type(m).model_validate(m.model_dump())
    if isinstance(m,Boolean):
        nodes=sorted(m.nodes,key=lambda n:n.id)
        return CompiledModel(tuple(n.id for n in nodes),('dimensionless',)*len(nodes),np.array([n.initial for n in nodes],dtype=np.int64),None)
    scale=TIME[m.time_unit]
    if isinstance(m,Network):
        species=sorted(m.species,key=lambda s:s.id); reactions=sorted(m.reactions,key=lambda r:r.id)
        ids=tuple(s.id for s in species); index={s:i for i,s in enumerate(ids)}
        A=np.zeros((len(ids),len(reactions)),dtype=np.int64); B=A.copy()
        for j,r in enumerate(reactions):
            for k,v in r.reactants.items(): A[index[k],j]=v
            for k,v in r.products.items(): B[index[k],j]=v
        S=B-A; count=m.mode=='count'; incidence=[tuple((int(i),int(A[i,j])) for i in np.flatnonzero(A[:,j])) for j in range(len(reactions))]
        # Compile coefficient units once. Two indexed factors cover the bounded
        # zero/first/second-order vocabulary without a Python loop over channels.
        coefficients=np.array([convert(r.rate.vmax if isinstance(r.rate,Saturation) else r.rate.k,m.time_unit+'^-1','s^-1') for r in reactions])
        first=np.full(len(reactions),len(ids),dtype=np.intp);second=first.copy()
        sat=[]
        for j,r in enumerate(reactions):
            reactant_indices=[i for i,a in incidence[j] for _ in range(a)]
            if reactant_indices:first[j]=reactant_indices[0]
            if len(reactant_indices)==2:second[j]=reactant_indices[1]
            if isinstance(r.rate,Saturation):sat.append((j,reactant_indices[0],r.rate.km))
        def rates(y):
            if count:
                # Preserve exact integer combinatorics before conversion to propensity.
                if np.asarray(y).dtype.kind not in 'iu' or np.any(y<0):raise ValueError('integer count state required')
                out=[]
                for j,k in enumerate(coefficients):
                    v=float(k)
                    for i,a in incidence[j]:v*=math.comb(int(y[i]),a)
                    out.append(v)
                result=np.asarray(out,dtype=float)
            else:
                with np.errstate(over='raise',invalid='raise',divide='raise'):
                    padded=np.append(np.asarray(y,dtype=float),1.)
                    result=(coefficients*padded[first])*padded[second]
                    for j,i,km in sat:
                        c=float(y[i]);ratio=(1/(1+km/c) if c>=km else (c/km)/(1+c/km));result[j]=coefficients[j]*ratio
            if not np.all(np.isfinite(result)) or (count and np.any(result<0)):raise FloatingPointError('invalid rate')
            return result
        def rhs(t,y): return S@rates(y)
        return CompiledModel(ids,tuple(s.unit for s in species),np.array([s.initial for s in species],dtype=np.int64 if count else float),None if count else rhs,tuple(r.id for r in reactions),A,B,rates,count)
    ids=tuple({'exponential':['N'],'logistic':['N'],'lotka_volterra':['x','y'],'logistic_prey':['x','y'],'competition':['x','y'],'hill_feedback':['x'],'sir_teaching':['S','I','R'],'seir_teaching':['S','E','I','R']}[m.family])
    d={s.id:s for s in m.states}; p={p.id:p.value if p.id in ('K','Kx','Ky','n','axy','ayx') or m.time_unit=='dimensionless' else convert(p.value,m.time_unit+'^-1','s^-1') for p in m.parameters}
    y0=np.array([d[k].initial for k in ids],dtype=float); f=m.family
    def rhs(t,y):
        x=y[0]
        if f=='exponential': return np.array([p['r']*x])
        if f=='logistic': return np.array([p['r']*x*(1-x/p['K'])])
        if f in ('lotka_volterra','logistic_prey'):
            z=y[1]; g=1-x/p['K'] if f=='logistic_prey' else 1
            return np.array([p['alpha']*x*g-p['beta']*x*z,p['delta']*x*z-p['gamma']*z])
        if f=='competition':
            z=y[1]; return np.array([p['rx']*x*(1-(x+p['axy']*z)/p['Kx']),p['ry']*z*(1-(z+p['ayx']*x)/p['Ky'])])
        if f=='hill_feedback': return np.array([p['a']*(1-hill(float(x),p['K'],p['n']))-p['b']*x])
        # Hypothetical, closed, dimensionless aggregate teaching models only.
        N=float(sum(y0)); I=y[-2]; flow=p['beta']*(x/N)*I; removal=p['gamma']*I
        if f=='sir_teaching': return np.array([-flow,flow-removal,removal])
        progress=p['sigma']*y[1]; return np.array([-flow,flow-progress,progress-removal,removal])
    return CompiledModel(ids,tuple(d[k].unit for k in ids),y0,rhs)

def time_grid(project:Project)->np.ndarray:
    e=project.experiment
    t=np.array(e.times if e.times is not None else np.linspace(e.t0,e.t_end,e.samples),dtype=float)*TIME[project.model.time_unit]
    if not np.all(np.isfinite(t)) or np.any(np.diff(t)<=0): raise ValueError('invalid canonical time grid')
    return t

def analytic(project:Project,t:np.ndarray)->np.ndarray|None:
    m=project.model
    if not isinstance(m,Population) or m.family not in ('logistic','exponential'): return None
    p={p.id:p.value for p in m.parameters}; dt=(t-t[0])/TIME[m.time_unit]; n=m.states[0].initial
    if n==0: return np.zeros_like(dt)
    if m.family=='exponential': return n*np.exp(p['r']*dt)
    if p['r']==0: return np.full_like(dt,n)
    K=p['K']; e=np.exp(-p['r']*dt)
    # Convex combination of reciprocal populations, avoiding K/N overflow.
    with np.errstate(over='raise',divide='raise',invalid='raise'):
        return np.exp(-np.logaddexp(-p['r']*dt-math.log(n),np.log(-np.expm1(-p['r']*dt),where=dt>0,out=np.full_like(dt,-np.inf))-math.log(K)))

def conservation(c:CompiledModel,y:np.ndarray)->dict:
    S=c.stoichiometry
    if S is None: return {}
    if S.shape[1]==0: basis=np.eye(S.shape[0]); rank=0
    else:
        basis=null_space(S.T); rank=S.shape[0]-basis.shape[1]
    residual=basis.T@S
    singular=np.linalg.svd(S.astype(float),compute_uv=False) if S.shape[1] else np.empty(0)
    rank_threshold=max(S.shape)*np.finfo(float).eps*float(singular[0]) if len(singular) else 0.
    drift=(y.astype(float)-y[0].astype(float))@basis if len(y) else np.empty((0,basis.shape[1]))
    return {'rank':rank,'rank_threshold':rank_threshold,'basis':basis.tolist(),'null_residual_max':float(np.max(np.abs(residual),initial=0)), 'absolute_drift_max':float(np.max(np.abs(drift),initial=0)), 'scaled_drift_max':float(np.max(np.abs(drift)/np.maximum(1.,np.abs(y[0].astype(float)@basis)),initial=0)) if len(y) else 0., 'total_conserved':bool(np.all(S.sum(axis=0)==0)),'basis_kind':'numerical algebraic invariant'}

def simulate(project:Project,config=None,cancellation=None)->RunResult:
    """Run a validated project. Times returned in canonical seconds or dimensionless ticks."""
    p=Project.model_validate(project.model_dump(by_alias=True)); m=p.model; e=p.experiment
    if config is not None:
        raw=p.model_dump(by_alias=True); raw['experiment']=config.model_dump() if hasattr(config,'model_dump') else config
        p=Project.model_validate(raw); m=p.model; e=p.experiment
    c=compile_model(m); t=time_grid(p)
    if len(t)*(len(c.ids)+len(c.reaction_ids))>5_000_000: raise ResourceLimit('state and rate output budget exceeded')
    diag={'scope':SCOPE,'assumptions':p.provenance.assumptions,'method':e.method,'time_unit':'dimensionless' if m.time_unit=='dimensionless' else 's','requested_end':float(t[-1]),'numpy':np.__version__,'scipy':scipy.__version__,'unit_registry':'v1'}
    def cancelled(): return cancellation is not None and cancellation()
    def finish(tt,yy,status='succeeded',events=()):
        tt=np.asarray(tt,dtype=float); yy=np.asarray(yy,dtype=c.initial.dtype).reshape(-1,len(c.ids)); rates=None
        if len(yy):
            if not np.isfinite(yy).all():
                status='failed';diag['reason']='nonfinite trajectory';valid=np.isfinite(yy).all(axis=1);end=int(np.flatnonzero(~valid)[0]);tt=tt[:end];yy=yy[:end]
                if not len(yy):return RunResult(p,c.ids,c.units,tt,yy,status,diag,tuple(events))
            diag['reached_time']=float(tt[-1]); diag['negative_values']=int(np.sum(yy<0))
            if c.rates is not None and not c.exact_count and status=='succeeded':
                try: rates=np.stack([c.rates(row) for row in yy])
                except (ArithmeticError,ValueError) as ex: status='failed'; diag['reason']=str(ex)
            if c.stoichiometry is not None:
                diag['conservation']=conservation(c,yy)
                if not c.exact_count and diag['conservation']['scaled_drift_max']>1e-7:
                    status='failed';diag['reason']='algebraic invariant drift exceeded tolerance'
                if diag['conservation']['total_conserved']:
                    if c.exact_count:
                        total=sum(int(v) for v in c.initial); exact=all(sum(int(v) for v in row)==total for row in yy);diag['exact_total_conserved']=exact
                        if not exact:status='failed';diag['reason']='exact count conservation violation'
                    else:
                        total=float(c.initial.sum());drift=float(np.max(np.abs(yy.sum(axis=1)-total))/max(1.,abs(total)));diag['scaled_total_drift']=drift
                        if drift>1e-7:status='failed';diag['reason']='concentration conservation violation'
            if isinstance(m,Population) and m.family=='lotka_volterra' and np.all(yy>0):
                q={a.id:a.value for a in m.parameters};x,z=yy.T;H=q['delta']*x-q['gamma']*np.log(x)+q['beta']*z-q['alpha']*np.log(z);diag['lv_first_integral_drift']=float(np.max(np.abs(H-H[0]))) if np.isfinite(H).all() else None
                if diag['lv_first_integral_drift'] is None or not math.isfinite(diag['lv_first_integral_drift']):diag['lv_first_integral_drift']=None;status='failed';diag['reason']='nonfinite first integral'
            if isinstance(m,Population) and m.family.endswith('_teaching'):
                total=float(c.initial.sum()); drift=float(np.max(np.abs(yy.sum(axis=1)-total))/total); diag['population_drift']=drift
                if drift>1e-7: status='failed'; diag['reason']='population conservation violation'
                pp={a.id:a.value for a in m.parameters}; diag['idealized_threshold']=pp['beta']/pp['gamma'] if pp['gamma']>0 and pp.get('sigma',1)>0 else None
                if diag['idealized_threshold'] is not None and not math.isfinite(diag['idealized_threshold']):diag['idealized_threshold']=None;diag['threshold_note']='outside finite numeric range'
                diag['sampled_peak_I']=float(np.max(yy[:,-2]))
        return RunResult(p,c.ids,c.units,tt,yy,status,diag,tuple(events),rates)
    if cancelled(): return finish([],[],'cancelled')
    if isinstance(m,Boolean):
        nodes=sorted(m.nodes,key=lambda n:n.id); ix={name:i for i,name in enumerate(c.ids)}
        y=c.initial.copy(); rows=[y.copy()]; seen={tuple(y):0}; cycle=None
        for k in range(1,len(t)):
            if cancelled(): return finish(t[:len(rows)],rows,'cancelled')
            if k>e.event_cap: diag['reason']='tick budget exhausted'; return finish(t[:len(rows)],rows,'failed')
            y=np.array([n.table[sum(int(y[ix[i]])<<(len(n.inputs)-1-j) for j,i in enumerate(n.inputs))] for n in nodes],dtype=np.int64)
            key=tuple(y)
            if cycle is None and key in seen: cycle={'transient':seen[key],'period':k-seen[key]}
            seen.setdefault(key,k); rows.append(y.copy())
        diag['cycle']=cycle; return finish(t,rows)
    if c.exact_count:
        rng=np.random.Generator(np.random.PCG64(np.random.SeedSequence(e.seed,spawn_key=tuple(e.stream))))
        diag.update(seed=e.seed,stream=e.stream,bit_generator='PCG64'); y=c.initial.copy(); rows=[y.copy()]; events=[]; now=float(t[0]); j=1; S=c.stoichiometry
        while j<len(t):
            if cancelled(): return finish(t[:len(rows)],rows,'cancelled',events)
            try:
                a=c.rates(y); total=float(np.sum(a))
                if not math.isfinite(total): raise FloatingPointError('nonfinite total propensity')
                if total==0: rows.extend(y.copy() for _ in range(j,len(t))); break
                wait=-math.log1p(-float(rng.random()))/total; nxt=now+wait
                if not math.isfinite(nxt) or nxt<=now: raise FloatingPointError('event time resolution failure')
                while j<len(t) and t[j]<nxt: rows.append(y.copy()); j+=1
                if j==len(t): break
                if len(events)>=e.event_cap: diag['reason']='event budget exhausted'; return finish(t[:len(rows)],rows,'failed',events)
                u=float(rng.random())*total; eligible=np.flatnonzero(a>0); cumulative=np.cumsum(a)
                idx=int(np.searchsorted(cumulative,u,side='right'))
                if idx>=len(a) or a[idx]==0: idx=int(eligible[-1])
                updated=[int(y[i])+int(S[i,idx]) for i in range(len(y))]
                if np.any(y<c.reactants[:,idx]) or any(v<0 or v>2**63-1 for v in updated): raise ArithmeticError('integer transition out of domain')
                y=np.array(updated,dtype=np.int64); now=nxt; events.append((now,c.reaction_ids[idx]))
                while j<len(t) and t[j]==now: rows.append(y.copy()); j+=1
            except (ArithmeticError,ValueError) as ex:
                diag['reason']=str(ex); return finish(t[:len(rows)],rows,'failed',events)
        return finish(t,rows,events=events)
    atol=np.array([e.atol_scale*(e.component_scales[k] if e.component_scales is not None else e.reference_scale) for k in c.ids]); diag.update(rtol=e.rtol,atol=atol.tolist())
    if len(t)==1: return finish(t,[c.initial])
    nfev=0
    def checked_rhs(ti,y):
        nonlocal nfev
        nfev+=1
        if cancelled(): raise InterruptedError('cancelled')
        if nfev>e.event_cap: raise RuntimeError('evaluation budget exhausted')
        with np.errstate(over='raise',invalid='raise',divide='raise'):
            v=c.rhs(ti,y)
        if not np.all(np.isfinite(v)): raise FloatingPointError('nonfinite derivative')
        return v
    try:
        sol=solve_ivp(checked_rhs,(t[0],t[-1]),c.initial,t_eval=t,method=e.method,rtol=e.rtol,atol=atol,max_step=np.inf if e.max_step is None else e.max_step*TIME[m.time_unit])
        diag.update(nfev=sol.nfev,njev=sol.njev,message=sol.message)
        y=sol.y.T; ok=sol.success and len(sol.t)==len(t) and np.all(np.isfinite(y)) and np.all(y>=-10*atol)
        if not ok: diag['reason']='incomplete integration or invalid state'
        elif np.any(y<0): diag['warning']='small negative numerical states preserved'
        return finish(sol.t,y,'succeeded' if ok else 'failed')
    except (ArithmeticError,RuntimeError,ValueError) as ex:
        diag.update(reason=str(ex),nfev=nfev); return finish(t[:1],[c.initial],'failed')
    except InterruptedError:
        diag.update(reason='cancelled',nfev=nfev); return finish(t[:1],[c.initial],'cancelled')

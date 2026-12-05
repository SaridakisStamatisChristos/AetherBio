"""Independent diagnostic calculations and bounded experiment orchestration."""
from __future__ import annotations
from dataclasses import dataclass
from itertools import product
import math
import numpy as np
from scipy.optimize import brentq
from .schema import Project, Population, Network, Boolean
from .core import RunResult, compile_model, simulate, analytic, conservation, SCOPE


def local_stability(c, state, *, tolerance=1e-7):
    """Classify a verified equilibrium, not an arbitrary trajectory endpoint."""
    y=np.asarray(state,dtype=float)
    if c.rhs is None or y.shape!=c.initial.shape or not np.isfinite(y).all() or np.any(y<0):
        raise ValueError('invalid equilibrium candidate')
    f=c.rhs(0,y)
    residual=float(np.max(np.abs(f),initial=0))
    if not math.isfinite(residual) or residual>tolerance*max(1.,float(np.max(np.abs(y),initial=0))):
        return {'state':y.tolist(),'residual':residual,'classification':'not_equilibrium'}
    h=np.cbrt(np.finfo(float).eps)*np.maximum(1,np.abs(y)); J=np.empty((len(y),len(y)))
    for i,step in enumerate(h):
        plus=y.copy(); plus[i]+=step
        if y[i]>=step:
            minus=y.copy();minus[i]-=step; J[:,i]=(c.rhs(0,plus)-c.rhs(0,minus))/(2*step)
        else: J[:,i]=(c.rhs(0,plus)-f)/step
    if not np.isfinite(J).all():raise ValueError('nonfinite Jacobian')
    eig=np.linalg.eigvals(J)
    if not np.isfinite(eig).all():raise ValueError('nonfinite eigenvalue')
    scale=max(1.,float(np.max(np.abs(eig),initial=0))); threshold=tolerance*scale
    label='unstable' if np.any(eig.real>threshold) else 'locally_asymptotically_stable' if np.all(eig.real < -threshold) else 'inconclusive_or_neutral'
    return {'state':y.tolist(),'residual':residual,'classification':label,'jacobian':J.tolist(),'eigenvalues':[[float(v.real),float(v.imag)] for v in eig],'threshold':threshold,'steps':h.tolist()}


def equilibria(p:Project):
    """Analytic candidates for supported families; singular families remain nonunique."""
    m=p.model;c=compile_model(m.model_copy()); candidates=[]; notes=[]
    if isinstance(m,Population):
        q={a.id:a.value for a in m.parameters}; f=m.family
        if f=='exponential':
            candidates=[[0.]];notes+=['all states are equilibria'] if q['r']==0 else []
        elif f=='logistic':
            candidates=[[0.],[q['K']]];notes+=['all states are equilibria'] if q['r']==0 else []
        elif f in ('lotka_volterra','logistic_prey'):
            x=q['gamma']/q['delta'];y=q['alpha']/q['beta']
            candidates=[[0.,0.]]
            if f=='logistic_prey':
                candidates.append([q['K'],0.]);y*=1-x/q['K']
            if y>=0:candidates.append([x,y])
            if f=='lotka_volterra':notes.append('Positive ideal Lotka–Volterra orbits are not attractors; linearization alone is inconclusive.')
        elif f=='competition':
            candidates=[[0.,0.],[q['Kx'],0.],[0.,q['Ky']]]
            M=np.array([[1.,q['axy']],[q['ayx'],1.]])
            if abs(np.linalg.det(M))<=1e-12:notes.append('Singular competition equilibrium equations; no unique interior equilibrium claimed.')
            elif q['rx']>0 and q['ry']>0:
                x=np.linalg.solve(M,[q['Kx'],q['Ky']]);
                if np.all(x>=0):candidates.append(x.tolist())
            if q['rx']==0 or q['ry']==0:notes.append('Zero growth permits nonisolated equilibria.')
        elif f=='hill_feedback':
            upper=q['a']/q['b'];candidates=[[0. if upper==0 else brentq(lambda x:float(c.rhs(0,np.array([x]))[0]),0,upper)]]
        else:notes.append('No general equilibrium enumeration in this teaching family.')
    elif isinstance(m,Network) and m.mode=='concentration' and c.stoichiometry.shape==(2,2):
        S=c.stoichiometry
        if np.array_equal(S[:,0],-S[:,1]) and np.all(c.reactants.sum(axis=0)==1) and np.all(c.products.sum(axis=0)==1) and all(r.rate.kind=='mass_action' for r in m.reactions):
            rates=c.rates(np.ones(2));forward=sum(rates[j] for j in range(2) if S[0,j]==-1);reverse=sum(rates[j] for j in range(2) if S[0,j]==1)
            if forward+reverse>0:
                a=reverse*float(c.initial.sum())/(forward+reverse);candidates=[[a,float(c.initial.sum())-a]]
            else:notes.append('No unique equilibrium; rates are zero.')
    return {'candidates':[local_stability(c,x) for x in candidates],'notes':notes}


def _analyze(result:RunResult,request='summary'):
    """Derive diagnostics from a successful trajectory only, with explicit method."""
    if result.status!='succeeded':return {'status':result.status,'reason':result.diagnostics.get('reason'),'analysis_available':False}
    p=result.project;c=compile_model(p.model);y=result.states;t=result.time
    if request=='conservation':return {**conservation(c,y),**{k:v for k,v in result.diagnostics.items() if k.endswith('drift')}}
    if request=='equilibria':return equilibria(p)
    if request=='analytic':
        ref=analytic(p,t)
        if ref is None:raise ValueError('analytic overlay unavailable for model')
        if not np.isfinite(ref).all():raise ValueError('nonfinite analytic reference')
        return {'time':t.tolist(),'reference':ref.tolist(),'max_absolute_error':float(np.max(np.abs(y[:,0]-ref)))}
    if request=='phase':
        if c.rhs is None or len(c.ids)>2:raise ValueError('phase view requires 1D or 2D smooth model')
        bounds=np.maximum(np.max(y,axis=0)*1.25,1.);axes=[np.linspace(0,b,21) for b in bounds];points=np.array(list(product(*axes)));vectors=np.stack([c.rhs(0,x) for x in points]);return {'points':points.tolist(),'vectors':vectors.tolist(),'ids':c.ids,'units':c.units,'equilibria':equilibria(p)}
    if request!='summary':raise ValueError('unsupported analysis')
    return {**result.diagnostics,'state_min':y.min(axis=0).tolist(),'state_max':y.max(axis=0).tolist()}


def analyze(result:RunResult,request='summary'):
    """Include scientific applicability and assumptions in every exported analysis."""
    return {**_analyze(result,request),'scope':SCOPE,'assumptions':result.project.provenance.assumptions}


@dataclass(frozen=True)
class PlanResult:
    cases: tuple[tuple[str,RunResult],...]
    summary: dict


def summarize(cases):
    """Summarize only successful aligned cases; empirical spread, not confidence."""
    counts={s:sum(r.status==s for _,r in cases) for s in ('succeeded','failed','cancelled')};ok=[r for _,r in cases if r.status=='succeeded'];out={'counts':counts,'case_status':{i:r.status for i,r in cases},'band_kind':'empirical sample quantiles (linear); not confidence intervals'}
    if not ok:return out
    ref=ok[0]
    for r in ok:
        if r.ids!=ref.ids or r.units!=ref.units or r.project.model.family!=ref.project.model.family or getattr(r.project.model,'mode',None)!=getattr(ref.project.model,'mode',None) or r.diagnostics['time_unit']!=ref.diagnostics['time_unit'] or not np.array_equal(r.time,ref.time):raise ValueError('incompatible comparison grid or model')
    a=np.stack([r.states for r in ok]);out.update(time=ref.time.tolist(),time_unit=ref.diagnostics['time_unit'],ids=ref.ids,units=ref.units,mean=a.mean(axis=0).tolist(),sd=a.std(axis=0,ddof=1).tolist() if len(a)>1 else None,quantiles=np.quantile(a,[.05,.5,.95],axis=0,method='linear').tolist());return out


def run_plan(project:Project,plan:dict)->PlanResult:
    """Run explicit finite one/two-axis sweeps or named seeded replicates."""
    if not isinstance(plan,dict):raise ValueError('plan must be object')
    kind=plan.get('kind');raw=project.model_dump(by_alias=True);cases=[]
    if kind=='replicates':
        if set(plan)-{'kind','replicates','seed'} or project.experiment.method!='SSA':raise ValueError('replicates require SSA and explicit count')
        n=plan.get('replicates'); seed=plan.get('seed',project.experiment.seed)
        if type(n) is not int or not 1<=n<=200 or type(seed) is not int or not 0<=seed<2**128:raise ValueError('invalid replicate count/seed')
        for i in range(n):cases.append((f'replicate-{i:03d}',project.model_copy(update={'experiment':project.experiment.model_copy(update={'seed':seed,'stream':[0,i]})})))
    elif kind=='sweep':
        if set(plan)!={'kind','axes'} or not isinstance(plan['axes'],dict) or not 1<=len(plan['axes'])<=2:raise ValueError('one or two named axes required')
        if isinstance(project.model,Boolean) or (isinstance(project.model,Population) and project.model.family.endswith('_teaching')):raise ValueError('sweeps supported for benign population, generic reaction and abstract feedback families only; no transmission parameter optimization')
        axes=sorted(plan['axes'].items());params={p.id for p in project.model.parameters} if isinstance(project.model,Population) else set();states={s.id for s in (project.model.states if isinstance(project.model,Population) else project.model.species)}
        rates={f'{r.id}.{k}' for r in project.model.reactions for k in ('k','vmax','km') if hasattr(r.rate,k)} if isinstance(project.model,Network) else set()
        for k,values in axes:
            prefix,sep,name=k.partition(':')
            if not sep or not ((prefix=='parameter' and name in params) or (prefix=='initial' and name in states) or (prefix=='rate' and name in rates)):raise ValueError('unknown sweep axis')
            if not isinstance(values,list) or not values or len(values)>200 or any(type(v) not in (int,float) or not math.isfinite(v) for v in values) or len(set(values))!=len(values):raise ValueError('invalid sweep values')
        if math.prod(len(v) for _,v in axes)>200:raise ValueError('case budget exceeded')
        import copy
        for i,values in enumerate(product(*(v for _,v in axes))):
            d=copy.deepcopy(raw)
            for (k,_),v in zip(axes,values):
                prefix,name=k.split(':')
                if prefix=='rate':
                    rid,key=name.split('.');next(row for row in d['model']['reactions'] if row['id']==rid)['rate'][key]=v
                else:
                    rows=d['model']['parameters' if prefix=='parameter' else ('states' if 'states' in d['model'] else 'species')];next(row for row in rows if row['id']==name)['value' if prefix=='parameter' else 'initial']=v
            cases.append((f'case-{i:03d}',Project.model_validate(d)))
    elif kind=='refinement':
        if set(plan)!={'kind','cases'} or project.experiment.method in ('SSA','boolean') or not isinstance(plan['cases'],list) or not 2<=len(plan['cases'])<=20:raise ValueError('refinement requires 2–20 explicit ODE configurations')
        for i,cfg in enumerate(plan['cases']):
            if not isinstance(cfg,dict) or set(cfg)-{'method','rtol','atol_scale','max_step'}:raise ValueError('invalid refinement case')
            import copy
            d=copy.deepcopy(raw);d['experiment'].update(cfg);cases.append((f'refine-{i:03d}',Project.model_validate(d)))
    else:raise ValueError('unsupported plan kind')
    from .core import time_grid
    budget=0
    for _,p in cases:
        c=compile_model(p.model);budget+=len(time_grid(p))*(len(c.ids)+len(c.reaction_ids))
    if budget>5_000_000:raise ValueError('plan output budget exceeded')
    # The plan-wide event budget bounds the retained event ledger as well as arrays.
    # Effective per-case caps are recorded in each immutable project; no omitted case.
    from dataclasses import replace
    event_budget=1_000_000;used_events=0;run_list=[]
    for i,p in cases:
        if p.experiment.method=='SSA':
            remaining=event_budget-used_events
            if remaining<=0:
                r=simulate(p,cancellation=lambda:True);r=replace(r,status='failed',diagnostics={**r.diagnostics,'reason':'plan event budget exhausted before case'})
            else:
                cap=min(p.experiment.event_cap,remaining)
                effective=p.model_copy(update={'experiment':p.experiment.model_copy(update={'event_cap':cap})})
                r=simulate(effective);used_events+=len(r.events)
                if r.status=='failed' and cap<p.experiment.event_cap and r.diagnostics.get('reason')=='event budget exhausted':r=replace(r,diagnostics={**r.diagnostics,'reason':'plan event budget exhausted within case'})
        else:r=simulate(p)
        run_list.append((i,r))
    runs=tuple(run_list);summary=summarize(runs) if kind=='replicates' else {'case_status':{i:r.status for i,r in runs},'counts':{s:sum(r.status==s for _,r in runs) for s in ('succeeded','failed','cancelled')}}
    summary['event_budget']=event_budget;summary['retained_events']=used_events
    if kind=='refinement':
        valid=[(i,r) for i,r in runs if r.status=='succeeded']
        if valid:
            ref_id,ref=valid[-1];summary['reference_case']=ref_id;summary['comparison_kind']='numerical agreement, not proof of biological validity';summary['max_absolute_difference']={i:float(np.max(np.abs(r.states-ref.states))) for i,r in valid}
    return PlanResult(runs,summary)


def exact_left_nullspace(stoichiometry):
    """Bounded rational RREF oracle for exact integer left-null vectors.

    Large general symbolic structural analysis belongs to Campaign H.
    """
    from fractions import Fraction
    from math import gcd,lcm
    S=np.asarray(stoichiometry)
    if S.ndim!=2 or S.dtype.kind not in 'iu' or max(S.shape,default=0)>16:raise ValueError('exact oracle limited to small integer matrices')
    m,n=S.shape;A=[[Fraction(int(v)) for v in row] for row in S.T];piv=[];row=0
    for col in range(m):
        k=next((k for k in range(row,n) if A[k][col]),None)
        if k is None:continue
        A[row],A[k]=A[k],A[row];v=A[row][col];A[row]=[x/v for x in A[row]]
        for i in range(n):
            if i!=row and A[i][col]:
                q=A[i][col];A[i]=[x-q*y for x,y in zip(A[i],A[row])]
        piv.append(col);row+=1
        if row==n:break
    basis=[]
    for free in (i for i in range(m) if i not in piv):
        v=[Fraction(0)]*m;v[free]=Fraction(1)
        for i,col in enumerate(piv):v[col]=-A[i][free]
        denom=lcm(*(x.denominator for x in v));z=[int(x*denom) for x in v];g=gcd(*z);basis.append([x//g for x in z])
    return basis

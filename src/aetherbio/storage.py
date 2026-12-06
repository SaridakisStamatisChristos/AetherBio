"""Content-addressed revisions and immutable, checked result bundles."""
from __future__ import annotations
import csv, hashlib, json, os, re, shutil, tempfile, zipfile, importlib.metadata, sys, platform
from pathlib import Path
from contextlib import contextmanager
import numpy as np
import math
from .schema import Project, ResultMetadata, ExchangeMetadata
from pydantic import ValidationError
from .core import RunResult, compile_model, SCOPE

from .errors import RevisionConflict, ArtifactCorrupt

def canonical(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,allow_nan=False,separators=(',',':')).encode('utf-8')
def digest(value):return hashlib.sha256(canonical(value)).hexdigest()
def file_hash(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def environment():
    from . import __version__
    versions={'aetherbio':__version__,**{n:importlib.metadata.version(n) for n in ('numpy','scipy','pydantic')}}
    return {'versions':versions,'python':sys.version,'platform':platform.platform(),'environment_digest':digest(versions)}
def scientific(project):
    p=project.model_dump(by_alias=True);m=p['model']
    for k in ('states','parameters','species','reactions','nodes','compartments'):
        if k in m:m[k]=sorted(m[k],key=lambda x:x['id'])
    return digest(m),digest(p['experiment'])
def safe_id(s):
    if not isinstance(s,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}',s):raise ValueError('invalid identifier')
    if s.upper() in {'CON','PRN','AUX','NUL',*(f'COM{i}' for i in range(1,10)),*(f'LPT{i}' for i in range(1,10))}:raise ValueError('reserved identifier')
    return s

def child(base,name):
    safe_id(name);p=base/name
    if p.is_symlink():raise ArtifactCorrupt('symlink path forbidden')
    return p

def atomic(path,data):
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix='.stage-')
    try:
        with os.fdopen(fd,'wb') as f:f.write(data);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)

def read_json(path,limit=8_000_000):
    if path.is_symlink() or path.stat().st_size>limit:raise ArtifactCorrupt('unsafe or oversized JSON')
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d:raise ArtifactCorrupt('duplicate JSON key')
            d[k]=v
        return d
    def invalid(x):raise ArtifactCorrupt('nonfinite JSON value')
    return json.loads(path.read_text(encoding='utf-8'),object_pairs_hook=pairs,parse_constant=invalid)

def load_project(path)->Project:
    return Project.model_validate(read_json(Path(path)))

@contextmanager
def exclusive(path):
    try:fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    except FileExistsError as e:raise RevisionConflict('workspace busy; explicit recovery required') from e
    try:yield
    finally:os.close(fd);path.unlink()

def save_revision(workspace,project,expected_revision):
    """Compare-and-swap revision pointer; immutable payload before pointer."""
    p=Project.model_validate(project.model_dump(by_alias=True));root=Path(workspace);root.mkdir(parents=True,exist_ok=True)
    if root.is_symlink():raise ArtifactCorrupt('symlink workspace')
    folder=child(root,p.project_id);folder.mkdir(exist_ok=True);revs=child(folder,'revisions');revs.mkdir(exist_ok=True)
    pointer=folder/'current.json'
    with exclusive(folder/'write.lock'):
        old=read_json(pointer)['revision'] if pointer.exists() else None
        if old!=expected_revision:raise RevisionConflict('stale expected revision')
        data=p.model_dump(by_alias=True);rev=digest(data);target=revs/(rev+'.json')
        if target.is_symlink():raise ArtifactCorrupt('symlink revision')
        if target.exists():
            if digest(read_json(target))!=rev:raise ArtifactCorrupt('revision content mismatch')
        else:atomic(target,canonical(data))
        atomic(pointer,canonical({'revision':rev}))
        return rev

def open_revision(workspace,project_id,revision=None):
    root=Path(workspace);folder=child(root,project_id)
    if revision is None:revision=read_json(folder/'current.json')['revision']
    if not re.fullmatch('[a-f0-9]{64}',revision):raise ValueError('invalid revision hash')
    data=read_json(child(folder,'revisions')/(revision+'.json'))
    if digest(data)!=revision:raise ArtifactCorrupt('revision hash mismatch')
    return Project.model_validate(data)

def write_result(result:RunResult,destination):
    """Publish immutable result via staged same-parent directory and manifest."""
    dst=Path(destination);dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.exists() or dst.is_symlink():raise FileExistsError(dst)
    stage=Path(tempfile.mkdtemp(prefix='.run-',dir=dst.parent))
    try:
        p=result.project.model_dump(by_alias=True);mh,eh=scientific(result.project)
        arrays={'time':result.time,'states':result.states}
        if result.rates is not None:arrays['rates']=result.rates
        np.savez_compressed(stage/'arrays.npz',**arrays)
        atomic(stage/'project.json',canonical(p));atomic(stage/'diagnostics.json',canonical(result.diagnostics))
        with (stage/'events.csv').open('w',newline='',encoding='utf-8') as f:
            w=csv.writer(f);w.writerow(['event_index','time','reaction_id']);w.writerows((i,t,r) for i,(t,r) in enumerate(result.events))
        info={'schema':'aetherbio.result/v1','run_id':dst.name,'status':result.status,'project_revision':digest(p),'model_hash':mh,'experiment_hash':eh,'ids':result.ids,'units':result.units,'time_unit':result.diagnostics['time_unit'],'scope':SCOPE,'arrays':{k:{'shape':v.shape,'dtype':str(v.dtype)} for k,v in arrays.items()},'solver':result.project.experiment.method,'unit_registry':'v1','environment':environment()}
        atomic(stage/'result.json',canonical(info))
        manifest={p.name:file_hash(p) for p in stage.iterdir()};atomic(stage/'manifest.json',canonical(manifest))
        atomic(stage/'COMPLETE',canonical({'manifest_sha256':file_hash(stage/'manifest.json')}))
        # A destination reservation prevents concurrent publishers from replacing a completed result.
        with exclusive(dst.parent/('.'+dst.name+'.publish.lock')):
            if dst.exists() or dst.is_symlink():raise FileExistsError(dst)
            os.rename(stage,dst)
    finally:
        if stage.exists():shutil.rmtree(stage)
    return dst

def open_result(path)->RunResult:
    """Verify hashes, bounded archives, shapes, domains and provenance before loading."""
    root=Path(path)
    if root.is_symlink() or not root.is_dir():raise ArtifactCorrupt('invalid result directory')
    expected={'arrays.npz','project.json','diagnostics.json','events.csv','result.json'}
    manifest=read_json(root/'manifest.json');complete=read_json(root/'COMPLETE')
    if set(manifest)!=expected or complete.get('manifest_sha256')!=file_hash(root/'manifest.json'):raise ArtifactCorrupt('manifest mismatch')
    for k,v in manifest.items():
        f=root/k
        if f.is_symlink() or not f.is_file() or f.stat().st_size>128_000_000 or file_hash(f)!=v:raise ArtifactCorrupt('artifact mismatch: '+k)
    p=load_project(root/'project.json');meta=read_json(root/'result.json');diag=read_json(root/'diagnostics.json');c=compile_model(p.model);mh,eh=scientific(p)
    try:ResultMetadata.model_validate(meta)
    except ValidationError as exc:raise ArtifactCorrupt('invalid result metadata schema') from exc
    if meta['scope']!=SCOPE or diag.get('scope')!=SCOPE or diag.get('assumptions')!=p.provenance.assumptions:raise ArtifactCorrupt('scientific scope or assumptions mismatch')
    if meta['schema']!='aetherbio.result/v1' or meta['project_revision']!=digest(p.model_dump(by_alias=True)) or meta['model_hash']!=mh or meta['experiment_hash']!=eh or tuple(meta['ids'])!=c.ids or tuple(meta['units'])!=c.units or meta['status'] not in ('succeeded','failed','cancelled'):raise ArtifactCorrupt('metadata mismatch')
    f=root/'arrays.npz'
    with zipfile.ZipFile(f) as z:
        names=z.namelist();allowed={'time.npy','states.npy','rates.npy'}
        if set(names)-allowed or len(set(names))!=len(names) or not {'time.npy','states.npy'}<=set(names) or sum(i.file_size for i in z.infolist())>128_000_000:raise ArtifactCorrupt('invalid array archive')
    with zipfile.ZipFile(f) as z:
        from numpy.lib import format as fmt
        for name in z.namelist():
            with z.open(name) as stream:
                version=fmt.read_magic(stream)
                if version==(1,0):shape,_,dtype=fmt.read_array_header_1_0(stream)
                elif version==(2,0):shape,_,dtype=fmt.read_array_header_2_0(stream)
                else:raise ArtifactCorrupt('unsupported NPY header')
                if dtype.hasobject or dtype.kind not in 'fiu' or len(shape)>2 or any(type(v) is not int or v<0 for v in shape) or math.prod(shape)*dtype.itemsize>128_000_000:raise ArtifactCorrupt('invalid array header')
                if math.prod(shape)*dtype.itemsize!=z.getinfo(name).file_size-stream.tell():raise ArtifactCorrupt('array size/header mismatch')
    with np.load(f,allow_pickle=False) as z:
        a={k:z[k] for k in z.files}
    for k,v in a.items():
        if v.dtype.kind not in 'fiu' or not np.isfinite(v).all() or meta['arrays'].get(k)!={'shape':list(v.shape),'dtype':str(v.dtype)}:raise ArtifactCorrupt('invalid array metadata')
    t,y=a['time'],a['states']
    if t.ndim!=1 or y.shape!=(len(t),len(c.ids)) or len(t)*len(c.ids)>5_000_000 or np.any(np.diff(t)<=0) or y.dtype!=c.initial.dtype:raise ArtifactCorrupt('invalid trajectory shape or order')
    if 'rates' in a and a['rates'].shape!=(len(t),len(c.reaction_ids)):raise ArtifactCorrupt('invalid rate shape')
    from .core import time_grid
    grid=time_grid(p)
    if len(t)>len(grid) or not np.array_equal(t,grid[:len(t)]):raise ArtifactCorrupt('invalid or unaligned trajectory grid')
    if len(y) and not np.array_equal(y[0],c.initial):raise ArtifactCorrupt('initial state mismatch')
    if meta['status']=='succeeded' and len(t)!=len(grid):raise ArtifactCorrupt('incomplete successful trajectory')
    if c.exact_count and np.any(y<0):raise ArtifactCorrupt('negative integer count')
    if p.experiment.method=='boolean' and np.any((y!=0)&(y!=1)):raise ArtifactCorrupt('nonbinary state')
    events=[]
    with (root/'events.csv').open(newline='',encoding='utf-8') as f:
        for row in csv.DictReader(f):
            ti=float(row['time']);r=row['reaction_id']
            if len(events)>=p.experiment.event_cap or int(row['event_index'])!=len(events) or not np.isfinite(ti) or not grid[0]<ti<=grid[-1] or r not in c.reaction_ids or (events and ti<=events[-1][0]):raise ArtifactCorrupt('invalid event stream')
            events.append((ti,r))
    if c.exact_count:
        state=[int(v) for v in c.initial];S=c.stoichiometry;ix={r:i for i,r in enumerate(c.reaction_ids)};k=0
        for ti,observed in zip(t,y):
            while k<len(events) and events[k][0]<=ti:
                j=ix[events[k][1]]
                if any(v<int(a) for v,a in zip(state,c.reactants[:,j])):raise ArtifactCorrupt('infeasible recorded event')
                state=[v+int(delta) for v,delta in zip(state,S[:,j])]
                if any(v<0 or v>2**63-1 for v in state):raise ArtifactCorrupt('invalid recorded integer transition')
                k+=1
            if state!=observed.tolist():raise ArtifactCorrupt('event and observation mismatch')
        if meta['status']=='succeeded' and k!=len(events):raise ArtifactCorrupt('unconsumed events')
    return RunResult(p,c.ids,c.units,t,y,meta['status'],diag,tuple(events),a.get('rates'))

def exchange(result,target_format,destination):
    """Write neutral evidence packet or long-form CSV; no native adapter claims."""
    dst=Path(destination)
    if target_format=='csv':
        with dst.open('x',encoding='utf-8',newline='') as f:
            w=csv.writer(f);w.writerow(['run_id','time','state_id','value','unit','valid','scope']);w.writerows((result.project.project_id,t,s,v.item(),u,result.status=='succeeded',SCOPE) for t,row in zip(result.time,result.states) for s,v,u in zip(result.ids,row,result.units))
        return dst
    if target_format!='neutral':raise ValueError('unsupported exchange format')
    if dst.exists():raise FileExistsError(dst)
    dst.mkdir(parents=True)
    try:
        write_result(result,dst/'run');exchange(result,'csv',dst/'states.csv');mh,eh=scientific(result.project)
        payload={'schema':'bio.exchange/v1','producer':'AetherBio','source_model_hash':mh,'experiment_hash':eh,'project_revision':digest(result.project.model_dump(by_alias=True)),'lossy_conversion':{'neutral':'none for stored run artifacts','states.csv':'state observations only; event history, rates and diagnostics require the run bundle'},'units':dict(zip(result.ids,result.units)),'time_unit':result.diagnostics['time_unit'],'provenance':result.project.provenance.model_dump(),'assumptions':result.project.provenance.assumptions,'diagnostic_status':result.status,'method':result.project.experiment.method,'scope':SCOPE,'license':'synthetic model data; rights not independently attested','artifact_paths':['run/manifest.json','states.csv'],'array_descriptors':{'states':list(result.states.shape),'time':list(result.time.shape)},'native_compatibility':'UNVERIFIED'}
        payload['artifact_hashes']={k:file_hash(dst/k) for k in payload['artifact_paths']};payload['content_sha256']=digest(payload);atomic(dst/'exchange.json',canonical(payload))
    except Exception:
        shutil.rmtree(dst);raise
    return dst


def open_exchange(destination):
    """Verify neutral packet schema, hashes, artifact paths and contained run."""
    root=Path(destination);data=read_json(root/'exchange.json')
    try:ExchangeMetadata.model_validate(data)
    except ValidationError as exc:raise ArtifactCorrupt('invalid exchange metadata schema') from exc
    checksum=data.pop('content_sha256',None)
    if data.get('schema')!='bio.exchange/v1' or checksum!=digest(data) or data.get('artifact_paths')!=['run/manifest.json','states.csv']:raise ArtifactCorrupt('invalid exchange schema or content hash')
    if set(data.get('artifact_hashes',{}))!=set(data['artifact_paths']):raise ArtifactCorrupt('invalid exchange artifact inventory')
    for key in data['artifact_paths']:
        target=root/key
        if any(p.is_symlink() for p in (target,target.parent,root)) or file_hash(target)!=data['artifact_hashes'][key]:raise ArtifactCorrupt('exchange artifact mismatch')
    run=open_result(root/'run');mh,eh=scientific(run.project)
    if data['scope']!=SCOPE or data['assumptions']!=run.project.provenance.assumptions or data['provenance']!=run.project.provenance.model_dump():raise ArtifactCorrupt('exchange scope or provenance mismatch')
    if data['source_model_hash']!=mh or data['experiment_hash']!=eh or data.get('project_revision',digest(run.project.model_dump(by_alias=True)))!=digest(run.project.model_dump(by_alias=True)) or data['diagnostic_status']!=run.status or data['units']!=dict(zip(run.ids,run.units)):raise ArtifactCorrupt('exchange metadata mismatch')
    return run

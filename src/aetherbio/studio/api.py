"""Loopback-only API; bounded requests, server-side numerical operations."""
from __future__ import annotations
from contextlib import asynccontextmanager
from pathlib import Path
import asyncio,json,secrets,uuid
from fastapi import FastAPI,HTTPException,Request
from fastapi.responses import FileResponse,JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import ValidationError
from ..cli import examples,example,doctor
from ..schema import Project
from ..core import compile_model
from ..storage import save_revision,open_revision,open_result,child,read_json,digest,RevisionConflict,ArtifactCorrupt,scientific
from ..analysis import analyze
from ..render import render, render_plate, presentation_tracks
from .jobs import Jobs


def create_app(workspace:Path,port=8772):
    root=Path(workspace).resolve();root.mkdir(parents=True,exist_ok=True);projects=root/'projects';projects.mkdir(exist_ok=True);jobs=Jobs(root);exports=root/'exports';exports.mkdir(exist_ok=True);token=secrets.token_urlsafe(32)
    @asynccontextmanager
    async def life(app):
        async def tick():
            while True:
                with jobs.lock:jobs._refresh()
                await asyncio.sleep(.2)
        task=asyncio.create_task(tick());yield;task.cancel();jobs.close()
    app=FastAPI(lifespan=life,docs_url=None,redoc_url=None,openapi_url=None)
    @app.middleware('http')
    async def guard(req:Request,call_next):
        hosts={f'127.0.0.1:{port}',f'localhost:{port}'};host=req.headers.get('host','');origin=req.headers.get('origin')
        if host not in hosts or (origin and origin not in {'http://'+h for h in hosts}):return JSONResponse({'detail':'invalid local host/origin'},403)
        if req.method not in ('GET','HEAD'):
            if req.headers.get('x-aetherbio-token')!=token:return JSONResponse({'detail':'session token required'},403)
            try:length=int(req.headers.get('content-length','-1'))
            except ValueError:return JSONResponse({'detail':'invalid content length'},400)
            if length<0 or length>2_000_000:return JSONResponse({'detail':'bounded content length required'},413)
        res=await call_next(req);res.headers.update({'Content-Security-Policy':"default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'",'X-Content-Type-Options':'nosniff','Cache-Control':'no-store'});return res
    @app.exception_handler(ValidationError)
    async def val(req,exc):return JSONResponse({'detail':exc.errors(include_context=False,include_input=False,include_url=False)},422)
    @app.exception_handler(RevisionConflict)
    async def conflict(req,exc):return JSONResponse({'detail':str(exc)},409)
    @app.exception_handler(ArtifactCorrupt)
    async def corrupt(req,exc):return JSONResponse({'detail':'corrupt artifact'},409)
    @app.exception_handler(ValueError)
    async def value(req,exc):return JSONResponse({'detail':str(exc)},422)
    @app.exception_handler(FileNotFoundError)
    async def missing(req,exc):return JSONResponse({'detail':'not found'},404)
    @app.exception_handler(KeyError)
    async def key(req,exc):return JSONResponse({'detail':'not found'},404)
    @app.get('/health/live')
    def live():return {'status':'live'}
    @app.get('/health/ready')
    def ready():return {'status':'ready','core':doctor(root)['core']}
    def run_path(id):
        if '--' in id:
            plan,case=id.split('--',1);return child(child(jobs.plans,plan),case)
        return child(jobs.runs,id)
    @app.get('/api/v1/capabilities')
    def capabilities():return {**doctor(root),'session_token':token,'plots':['trajectory','phase','stoichiometry','rates','conservation','analytic','boolean','fractions']}
    @app.get('/api/v1/examples')
    def gallery():return examples()
    @app.get('/api/v1/examples/{name}')
    def get_example(name:str):return example(name).model_dump(by_alias=True)
    @app.get('/api/v1/projects')
    def list_projects():return [{'id':p.name,'revision':read_json(p/'current.json')['revision']} for p in sorted(projects.iterdir())[:100] if p.is_dir() and not p.is_symlink() and (p/'current.json').is_file()]
    @app.get('/api/v1/projects/{id}/revisions/{rev}')
    def revision(id:str,rev:str):return open_revision(projects,id,rev).model_dump(by_alias=True)
    @app.post('/api/v1/projects')
    def new(body:dict):
        if set(body)!={'project'}:raise ValueError('project required')
        p=Project.model_validate(body['project']);return {'revision':save_revision(projects,p,None)}
    @app.post('/api/v1/projects/{id}/revisions')
    def save(id:str,body:dict):
        if set(body)!={'project','expected_revision'}:raise ValueError('expected revision required')
        p=Project.model_validate(body['project'])
        if p.project_id!=id:raise ValueError('project ID mismatch')
        return {'revision':save_revision(projects,p,body['expected_revision'])}
    @app.post('/api/v1/validate')
    def validate(body:dict):
        from ..sdk import validate
        p=Project.model_validate(body);c=compile_model(p.model);return {**validate(p),'reaction_ids':c.reaction_ids,'reactants':None if c.reactants is None else c.reactants.tolist(),'products':None if c.products is None else c.products.tolist(),'stoichiometry':None if c.stoichiometry is None else c.stoichiometry.tolist()}
    @app.post('/api/v1/jobs')
    def run(body:dict):
        if set(body)-{'project_id','revision','plan'} or not {'project_id','revision'}<=set(body):raise ValueError('saved revision required')
        p=open_revision(projects,body['project_id'],body['revision'])
        try:return jobs.submit(p,body['revision'],'plan' if 'plan' in body else 'trajectory',body.get('plan'))
        except OverflowError as e:raise HTTPException(429,str(e))
    @app.get('/api/v1/jobs/{id}')
    def job(id:str):return jobs.info(id)
    @app.get('/api/v1/jobs/{id}/events')
    def job_events(id:str,after:int=-1):
        # Event cursor refers only to the current durable state; no fabricated percentage.
        j=jobs.info(id);index={'queued':0,'running':1,'succeeded':2,'failed':2,'cancelled':2}[j['status']]
        return {'events':[{'index':index,'status':j['status'],'reason':j['reason']}] if index>after else [],'next':index}
    @app.get('/api/v1/plans/{id}')
    def plan_info(id:str):return read_json(child(jobs.plans,id)/'plan.json')
    @app.get('/api/v1/plans/{id}/cases')
    def plan_cases(id:str):
        path=child(jobs.plans,id);summary=read_json(path/'plan.json');return [{'case_id':k,'status':v,'run_id':id+'--'+k} for k,v in summary['case_status'].items()]
    @app.get('/api/v1/runs')
    def list_runs():
        return [{'id':p.name,'title':open_result(p).project.title} for p in sorted(jobs.runs.iterdir())[:100] if p.is_dir() and not p.is_symlink()]
    @app.post('/api/v1/imports')
    def import_project(body:dict):
        # JSON only; external model formats remain G–L.
        p=Project.model_validate(body);return {'revision':save_revision(projects,p,None),'project_id':p.project_id}
    @app.post('/api/v1/animations')
    def animation(body:dict):
        if set(body)!={'run_id','timeline'}:raise ValueError('run and timeline required')
        source=run_path(body['run_id']);r=open_result(source)
        from ..render import timeline
        spec=body['timeline']
        if not isinstance(spec,dict) or set(spec)-{'fps','duration','resolution','mapping','camera','annotations','theme','annotation','axis_limits'}:raise ValueError('invalid timeline settings')
        presentation_tracks(timeline(r,spec.get('fps',30),spec.get('duration',10),spec.get('mapping','nearest')),spec)
        if spec.get('resolution',[1920,1080]) not in ([1920,1080],[1080,1920],[1280,720],[720,1280],[640,360]) or spec.get('theme','light') not in ('light','dark'):raise ValueError('invalid presentation dimensions/theme')
        try:return jobs.submit(r.project,digest(r.project.model_dump(by_alias=True)),'animation',{'source':str(source),'timeline':spec})
        except OverflowError as e:raise HTTPException(429,str(e))
    @app.get('/api/v1/films/{id}')
    def film(id:str):
        path=child(jobs.films,id)/'result.mp4'
        if not path.is_file() or path.is_symlink():raise HTTPException(404)
        return FileResponse(path,filename='aetherbio.mp4',media_type='video/mp4')
    @app.post('/api/v1/jobs/{id}/cancel')
    def cancel(id:str):return jobs.cancel(id)
    @app.get('/api/v1/runs/{id}')
    def info(id:str):
        r=open_result(run_path(id));return {'ids':r.ids,'units':r.units,'status':r.status,'diagnostics':r.diagnostics,'revision':digest(r.project.model_dump(by_alias=True)),'rows':len(r.time),'model':r.project.model.family,'mode':getattr(r.project.model,'mode',None),'title':r.project.title,'model_hash':scientific(r.project)[0]}
    @app.get('/api/v1/runs/{id}/arrays')
    def arrays(id:str,start:int=0,limit:int=1000,field:str='states'):
        if not 0<=start<=100000 or not 1<=limit<=1000 or field not in ('states','rates'):raise ValueError('invalid page')
        r=open_result(run_path(id));a=r.states if field=='states' else r.rates
        if a is None:raise ValueError('array unavailable')
        return {'time':r.time[start:start+limit].tolist(),'values':a[start:start+limit].tolist(),'ids':r.ids if field=='states' else compile_model(r.project.model).reaction_ids,'units':r.units if field=='states' else ['mol/L/s']*a.shape[1],'total':len(r.time),'scope':r.diagnostics['scope'],'time_unit':r.diagnostics['time_unit'],'exact_values':[[str(int(v)) for v in row] for row in a[start:start+limit]] if a.dtype.kind in 'iu' else None}
    @app.get('/api/v1/runs/{id}/analysis/{kind}')
    def analysis(id:str,kind:str):return analyze(open_result(run_path(id)),kind)
    @app.post('/api/v1/plan-exports')
    def plan_export(body:dict):
        if set(body)!={'plan_id','format'} or body['format'] not in ('svg','png'):raise ValueError('invalid ensemble export')
        from ..render import render_ensemble
        summary=read_json(child(jobs.plans,body['plan_id'])/'plan.json');name=uuid.uuid4().hex+'.'+body['format'];render_ensemble(summary,exports/name);return {'url':'/api/v1/download/'+name}
    @app.post('/api/v1/exports')
    def export(body:dict):
        if set(body)-{'run_id','kind','format','settings','panels'} or not {'run_id','kind','format'}<=set(body) or body['format'] not in ('svg','png','csv','neutral'):raise ValueError('invalid export')
        r=open_result(run_path(body['run_id']));fmt=body['format'];name=uuid.uuid4().hex+'.'+('zip' if fmt=='neutral' else fmt);dst=exports/name
        if fmt in ('csv','neutral'):
            from ..storage import exchange
            if fmt=='csv':exchange(r,'csv',dst)
            else:
                import tempfile,zipfile
                with tempfile.TemporaryDirectory(dir=exports) as temp:
                    packet=exchange(r,'neutral',Path(temp)/'packet')
                    with zipfile.ZipFile(dst,'x',compression=zipfile.ZIP_DEFLATED) as z:
                        for path in sorted(packet.rglob('*')):
                            if path.is_file():z.write(path,path.relative_to(packet).as_posix())
        else:
            settings=body.get('settings',{})
            if not isinstance(settings,dict) or set(settings)-{'theme','annotation','axis_limits','size'}:raise ValueError('invalid plot settings')
            if settings.get('theme','light') not in ('light','dark'):raise ValueError('invalid theme')
            presentation_tracks([{'frame':0}],settings)
            size=settings.get('size',[12.8,7.2] if body['kind']!='plate' else [19.2,10.8])
            if size not in ([12.8,7.2],[7.2,12.8],[19.2,10.8],[10.8,19.2]):raise ValueError('unsupported plot size')
            if body['kind']=='plate':
                panels=body.get('panels')
                if not isinstance(panels,list) or not 1<=len(panels)<=4 or any(not isinstance(k,str) for k in panels) or len(set(panels))!=len(panels):raise ValueError('one to four distinct panels required')
                render_plate(r,panels,dst,size=tuple(size),theme=settings.get('theme','light'),annotations={k:settings.get('annotation') for k in panels},axis_limits={k:settings.get('axis_limits') for k in panels})
            else:render(r,{'kind':body['kind'],**settings},dst)
        return {'url':'/api/v1/download/'+name}
    @app.get('/api/v1/download/{name}')
    def download(name:str):
        import re
        if not re.fullmatch(r'[a-f0-9]{32}\.(svg|png|csv|zip)',name):raise ValueError('invalid export ID')
        p=exports/name
        if p.is_symlink() or not p.is_file():raise HTTPException(404)
        return FileResponse(p,filename=name)
    app.mount('/',StaticFiles(directory=Path(__file__).parent/'static',html=True),name='studio')
    return app

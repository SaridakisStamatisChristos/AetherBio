"""Installed entrypoint for reproducible local experiments."""
from __future__ import annotations
import argparse,json,sys,shutil,importlib.resources,importlib.metadata
from pathlib import Path
from pydantic import ValidationError
from . import sdk
from .storage import canonical,ArtifactCorrupt,RevisionConflict,read_json
from .core import SCOPE
from .errors import AetherBioError

def examples():return sorted(p.name[:-5] for p in importlib.resources.files('aetherbio').joinpath('examples').iterdir() if p.name.endswith('.json'))
def example(name):
    if name not in examples():raise ValueError('unknown example')
    from .schema import Project
    return Project.model_validate_json(importlib.resources.files('aetherbio').joinpath('examples',name+'.json').read_text(encoding='utf-8'))
def doctor(workspace=None):
    import importlib, tempfile
    names=('numpy','scipy','pydantic','matplotlib','fastapi','uvicorn','networkx','psutil')
    for name in names:importlib.import_module(name)
    root=Path(workspace).resolve() if workspace is not None else Path.cwd()
    with tempfile.TemporaryFile(dir=root):pass
    return {'core':True,'scope':SCOPE,'python':sys.version.split()[0],'workspace_writable':True,'versions':{n:importlib.metadata.version(n) for n in names},'ffmpeg':bool(shutil.which('ffmpeg')),'ffprobe':bool(shutil.which('ffprobe'))}
def output(obj,path=None):
    data=canonical(obj)+b'\n'
    if path:
        with Path(path).open('xb') as f:f.write(data)
    else:sys.stdout.buffer.write(data)
def parser():
    p=argparse.ArgumentParser(prog='aetherbio',description=SCOPE);sub=p.add_subparsers(dest='command',required=True)
    d=sub.add_parser('doctor');d.add_argument('--json',action='store_true')
    d=sub.add_parser('examples');d.add_argument('action',choices=['list'])
    d=sub.add_parser('new');d.add_argument('directory');d.add_argument('--template',required=True)
    d=sub.add_parser('validate');d.add_argument('project')
    for name in ('run','plan'):
        d=sub.add_parser(name);d.add_argument('project');d.add_argument('--out',required=True)
        if name=='plan':d.add_argument('--plan',required=True)
    d=sub.add_parser('analyze');d.add_argument('run');d.add_argument('--kind',default='summary');d.add_argument('--out')
    d=sub.add_parser('render');d.add_argument('run');d.add_argument('--plot',default='trajectory');d.add_argument('--format',choices=['svg','png']);d.add_argument('--out',required=True)
    d=sub.add_parser('animate');d.add_argument('run');d.add_argument('--fps',type=int,default=30);d.add_argument('--duration',type=float,default=10);d.add_argument('--out',required=True);d.add_argument('--draft',action='store_true')
    d=sub.add_parser('exchange');d.add_argument('run');d.add_argument('--format',choices=['neutral','csv'],default='neutral');d.add_argument('--out',required=True)
    d=sub.add_parser('recover');d.add_argument('--workspace',required=True)
    d=sub.add_parser('serve');d.add_argument('--workspace',required=True);d.add_argument('--port',type=int,default=8772)
    return p

def main(argv=None):
    a=parser().parse_args(argv)
    try:
        c=a.command
        if c=='doctor':output(doctor())
        elif c=='examples':output(examples())
        elif c=='new':
            p=example(a.template);dst=Path(a.directory);dst.mkdir(parents=True,exist_ok=False);output(p.model_dump(by_alias=True),dst/'project.json');output({'project':str(dst/'project.json')})
        elif c=='validate':output(sdk.validate(sdk.load_project(a.project)))
        elif c=='run':
            r=sdk.simulate(sdk.load_project(a.project));sdk.write_result(r,a.out);output({'status':r.status,'diagnostics':r.diagnostics});return 0 if r.status=='succeeded' else 5 if r.status=='cancelled' else 4
        elif c=='plan':
            r=sdk.run_plan(sdk.load_project(a.project),read_json(Path(a.plan)));dst=Path(a.out);dst.mkdir(parents=True,exist_ok=False)
            for i,run in r.cases:sdk.write_result(run,dst/i)
            output(r.summary,dst/'plan.json');output({'counts':r.summary['counts']});return 0 if r.summary['counts']['failed']==r.summary['counts']['cancelled']==0 else 4
        elif c=='analyze':output(sdk.analyze(sdk.open_result(a.run),a.kind),a.out)
        elif c=='render':
            if a.format and Path(a.out).suffix!='.'+a.format:raise ValueError('format/suffix mismatch')
            sdk.render(sdk.open_result(a.run),a.plot,a.out)
        elif c=='animate':sdk.animate(sdk.open_result(a.run),{'fps':a.fps,'duration':a.duration,'resolution':[1280,720] if a.draft else [1920,1080]},a.out)
        elif c=='exchange':sdk.exchange(sdk.open_result(a.run),a.format,a.out)
        elif c=='recover':
            from .studio.jobs import recover_workspace
            output({'recovered':recover_workspace(a.workspace)})
        elif c=='serve':
            import uvicorn
            from .studio.api import create_app
            if not 1024<=a.port<=65535:raise ValueError('invalid port')
            uvicorn.run(create_app(Path(a.workspace),a.port),host='127.0.0.1',port=a.port)
        return 0
    except AetherBioError as e:code=e.exit_code;message=str(e)
    except OSError as e:code=6;message=str(e)
    except (ValidationError,ValueError,TypeError) as e:code=2;message=str(e)
    except (ImportError,RuntimeError) as e:code=3;message=str(e)
    except ArithmeticError as e:code=4;message=str(e)
    print(json.dumps({'error':message,'exit_code':code}),file=sys.stderr);return code
if __name__=='__main__':raise SystemExit(main())

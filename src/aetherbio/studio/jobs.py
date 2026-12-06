"""Bounded portable spawn workers. The parent alone publishes terminal artifacts."""
from __future__ import annotations
from dataclasses import dataclass
import multiprocessing as mp
from pathlib import Path
import shutil,threading,time,uuid,os
import psutil
from ..schema import Project
from ..core import simulate
from ..analysis import run_plan
from ..storage import write_result,open_result,atomic,canonical,read_json,child,ArtifactCorrupt,file_hash
from ..render import animate


def worker(project,stage,kind='trajectory',spec=None):
    try:_execute_worker(project,stage,kind,spec)
    except Exception as exc:
        atomic(Path(stage)/'worker-error.json',canonical({'type':type(exc).__name__,'reason':str(exc)[:1000]}))
        raise


def _execute_worker(project,stage,kind='trajectory',spec=None):
    p=Project.model_validate(project);stage=Path(stage)
    if kind=='trajectory':write_result(simulate(p),stage/'result')
    elif kind=='plan':
        plan=run_plan(p,spec);folder=stage/'result';folder.mkdir()
        for case,r in plan.cases:write_result(r,folder/case)
        atomic(folder/'plan.json',canonical(plan.summary));atomic(folder/'COMPLETE',b'plan\n')
    elif kind=='animation':
        r=open_result(spec['source']);animate(r,spec['timeline'],stage/'result.mp4')
    else:raise ValueError('unsupported job kind')

@dataclass
class Job:
    id:str
    project:dict
    revision:str
    kind:str='trajectory'
    spec:dict|None=None
    status:str='queued'
    reason:str|None=None
    process:object=None
    started:float=0.

class Jobs:
    def __init__(self,root):
        self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True)
        if self.root.is_symlink():raise ArtifactCorrupt('symlink workspace')
        self.stage=child(self.root,'staging');self.stage.mkdir(exist_ok=True);self.runs=child(self.root,'runs');self.runs.mkdir(exist_ok=True);self.plans=child(self.root,'plans');self.plans.mkdir(exist_ok=True);self.films=child(self.root,'films');self.films.mkdir(exist_ok=True);self.records=child(self.root,'job-records');self.records.mkdir(exist_ok=True);self.recovery=child(self.root,'interrupted');self.recovery.mkdir(exist_ok=True)
        # Exclusive session ownership; an active parent must not have its stages removed by another server.
        self.lease=self.root/'jobs.lock'
        try:self.fd=os.open(self.lease,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
        except FileExistsError as e:raise ArtifactCorrupt('workspace job service already active or interrupted; explicit recovery required') from e
        try:
            os.write(self.fd,str(os.getpid()).encode());os.fsync(self.fd)
            for path in self.stage.iterdir():
                if path.is_dir() and not path.is_symlink():path.rename(self.recovery/(path.name+'-'+uuid.uuid4().hex))
            self.jobs={};self.lock=threading.RLock();self.ctx=mp.get_context('spawn')
            for path in self.records.glob('*.json'):
                d=read_json(path)
                if d.get('status') in ('queued','running'):
                    d.update(status='failed',reason='interrupted session; rerun from immutable initial configuration');atomic(path,canonical(d))
        except Exception:
            os.close(self.fd);self.lease.unlink();raise
    def _record(self,j):
        atomic(self.records/(j.id+'.json'),canonical({'id':j.id,'status':j.status,'revision':j.revision,'kind':j.kind,'reason':j.reason}))
    def _stop(self,j):
        p=j.process
        if p:
            if p.is_alive():
                # Stop the child and any media encoder it owns.
                try:
                    for c in psutil.Process(p.pid).children(recursive=True):c.terminate()
                except psutil.Error:pass
                p.terminate();p.join(2)
                if p.is_alive():p.kill();p.join()
            p.join();p.close();j.process=None
    def _refresh(self):
        for j in self.jobs.values():
            if j.status!='running':continue
            p=j.process
            if p.is_alive():
                try:
                    process=psutil.Process(p.pid);rss=process.memory_info().rss+sum(c.memory_info().rss for c in process.children(recursive=True))
                except psutil.Error:rss=0
                budget=300 if j.kind=='animation' else 120
                if time.monotonic()-j.started>budget or rss>768*1024**2:
                    j.status='failed';j.reason='worker time or RSS budget exhausted';self._stop(j)
                else:continue
            folder=self.stage/j.id
            if j.status=='running':
                p.join()
                try:
                    if p.exitcode!=0:
                        error=folder/'worker-error.json';raise ValueError(read_json(error)['reason'] if error.is_file() else 'worker exited nonzero')
                    if j.kind=='trajectory':
                        result=open_result(folder/'result');(folder/'result').rename(self.runs/j.id);j.status=result.status;j.reason=result.diagnostics.get('reason')
                    elif j.kind=='plan':
                        plan=folder/'result'
                        if (plan/'COMPLETE').read_bytes()!=b'plan\n':raise ArtifactCorrupt('incomplete plan')
                        result=read_json(plan/'plan.json')
                        for case,status in result['case_status'].items():
                            if open_result(child(plan,case)).status!=status:raise ArtifactCorrupt('plan case status mismatch')
                        plan.rename(self.plans/j.id);j.status='succeeded' if result['counts']['failed']==result['counts']['cancelled']==0 else 'failed';j.reason=None if j.status=='succeeded' else 'one or more plan cases failed'
                    else:
                        if not (folder/'result.mp4').is_file():raise ValueError('video output absent')
                        report=read_json(folder/'result.frames'/'video.json')
                        if report['sha256']!=file_hash(folder/'result.mp4'):raise ArtifactCorrupt('video checksum mismatch')
                        folder.rename(self.films/j.id);j.status='succeeded'
                except Exception as e:j.status='failed';j.reason=str(e)
                p.close();j.process=None
            if folder.exists():
                if j.kind=='animation' and (folder/'result.frames').is_dir() and j.status=='failed':folder.rename(self.recovery/j.id)
                else:shutil.rmtree(folder,ignore_errors=True)
            self._record(j)
        if not any(j.status=='running' for j in self.jobs.values()):
            j=next((j for j in self.jobs.values() if j.status=='queued'),None)
            if j:
                folder=self.stage/j.id;folder.mkdir();j.process=self.ctx.Process(target=worker,args=(j.project,str(folder),j.kind,j.spec),daemon=True);j.process.start();j.status='running';j.started=time.monotonic();self._record(j)
    def submit(self,project,revision,kind='trajectory',spec=None):
        with self.lock:
            self._refresh()
            if sum(j.status=='queued' for j in self.jobs.values())>=8:raise OverflowError('queue full')
            if len(self.jobs)>=256:raise OverflowError('session job history limit; restart after saving results')
            j=Job(uuid.uuid4().hex,project.model_dump(by_alias=True),revision,kind,spec);self.jobs[j.id]=j;self._record(j);self._refresh();return self.info(j.id)
    def info(self,jid):
        with self.lock:
            self._refresh();child(self.records,jid)
            if jid in self.jobs:
                j=self.jobs[jid];data={'id':jid,'status':j.status,'revision':j.revision,'kind':j.kind,'reason':j.reason}
            else:data=read_json(self.records/(jid+'.json'))
            return {**data,'run_available':(self.runs/jid).is_dir(),'plan_available':(self.plans/jid).is_dir(),'film_available':(self.films/jid/'result.mp4').is_file()}
    def cancel(self,jid):
        with self.lock:
            if jid not in self.jobs:return self.info(jid)
            j=self.jobs[jid]
            if j.status in ('queued','running'):
                j.status='cancelled';j.reason='user cancelled';self._stop(j);shutil.rmtree(self.stage/j.id,ignore_errors=True);self._record(j)
            return self.info(jid)
    def close(self):
        with self.lock:
            for j in self.jobs.values():
                if j.status in ('queued','running'):
                    j.status='cancelled';j.reason='session closed';self._stop(j);shutil.rmtree(self.stage/j.id,ignore_errors=True);self._record(j)
            if self.fd is not None:os.close(self.fd);self.fd=None;self.lease.unlink()


def recover_workspace(workspace):
    """Recover a stale process lease only after checking no recorded PID is alive."""
    root=Path(workspace);lock=root/'jobs.lock'
    if lock.is_symlink():raise ArtifactCorrupt('unsafe workspace lease')
    if not lock.exists():return False
    try:pid=int(lock.read_text())
    except (ValueError,OSError) as exc:raise ArtifactCorrupt('unreadable lease; inspect manually') from exc
    if psutil.pid_exists(pid):raise ArtifactCorrupt('recorded process still exists; recovery refused')
    lock.unlink();return True

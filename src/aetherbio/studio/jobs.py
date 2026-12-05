"""Single-worker spawned jobs; parent owns terminal publication."""
from __future__ import annotations
from dataclasses import dataclass
import multiprocessing as mp
from pathlib import Path
import shutil,threading,time,uuid
from ..schema import Project
from ..core import simulate
from ..storage import write_result,open_result


def worker(project,stage):
    p=Project.model_validate(project);r=simulate(p);write_result(r,Path(stage)/'result')

@dataclass
class Job:
    id:str
    project:dict
    revision:str
    status:str='queued'
    reason:str|None=None
    process:object=None
    started:float=0.

class Jobs:
    def __init__(self,root):
        self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True);self.stage=self.root/'staging';self.stage.mkdir(exist_ok=True);self.runs=self.root/'runs';self.runs.mkdir(exist_ok=True)
        for p in self.stage.iterdir():
            if p.is_dir() and not p.is_symlink():shutil.rmtree(p)
        self.jobs={};self.lock=threading.RLock();self.ctx=mp.get_context('spawn')
    def _refresh(self):
        for j in self.jobs.values():
            if j.status!='running':continue
            p=j.process
            if p.is_alive():
                if time.monotonic()-j.started>120:
                    p.terminate();p.join(2)
                    if p.is_alive():p.kill();p.join()
                    j.status='failed';j.reason='worker time budget exhausted'
                else:continue
            p.join();folder=self.stage/j.id
            if j.status=='running':
                try:
                    if p.exitcode!=0:raise ValueError('worker exited nonzero')
                    result=open_result(folder/'result');(folder/'result').rename(self.runs/j.id);j.status=result.status;j.reason=result.diagnostics.get('reason')
                except Exception as e:j.status='failed';j.reason=str(e)
            shutil.rmtree(folder,ignore_errors=True);p.close();j.process=None
        if not any(j.status=='running' for j in self.jobs.values()):
            j=next((j for j in self.jobs.values() if j.status=='queued'),None)
            if j:
                folder=self.stage/j.id;folder.mkdir();j.process=self.ctx.Process(target=worker,args=(j.project,str(folder)),daemon=True);j.process.start();j.status='running';j.started=time.monotonic()
    def submit(self,project,revision):
        with self.lock:
            self._refresh()
            if sum(j.status=='queued' for j in self.jobs.values())>=8:raise OverflowError('queue full')
            if len(self.jobs)>=256:raise OverflowError('session job history limit; restart after saving results')
            j=Job(uuid.uuid4().hex,project.model_dump(by_alias=True),revision);self.jobs[j.id]=j;self._refresh();return self.info(j.id)
    def info(self,jid):
        with self.lock:
            self._refresh();j=self.jobs[jid];return {'id':jid,'status':j.status,'revision':j.revision,'reason':j.reason,'run_available':(self.runs/jid).is_dir()}
    def cancel(self,jid):
        with self.lock:
            j=self.jobs[jid]
            if j.status in ('queued','running'):
                j.status='cancelled';j.reason='user cancelled'
                if j.process:
                    p=j.process
                    if p.is_alive():p.terminate();p.join(2)
                    if p.is_alive():p.kill();p.join()
                    p.join();p.close();j.process=None
                shutil.rmtree(self.stage/j.id,ignore_errors=True)
            return self.info(jid)
    def close(self):
        with self.lock:
            for j in self.jobs.values():
                if j.status=='queued':j.status='cancelled'
            for j in list(self.jobs.values()):
                if j.status=='running':self.cancel(j.id)

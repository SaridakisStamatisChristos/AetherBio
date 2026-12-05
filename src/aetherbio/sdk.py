"""Public local scientific SDK. No implicit network, RNG, or global workspace."""
from .schema import Project
from .core import compile_model, simulate, RunResult
from .analysis import analyze, run_plan, PlanResult
from .storage import load_project, save_revision, open_revision, open_result, write_result, exchange, open_exchange
from .render import render, animate, render_plate, render_ensemble

def validate(project:Project|dict)->dict:
    """Validate complete project, including compile and canonical time conversion."""
    from .core import time_grid
    p=Project.model_validate(project.model_dump(by_alias=True) if isinstance(project,Project) else project)
    c=compile_model(p.model);t=time_grid(p)
    return {'valid':True,'ids':c.ids,'units':c.units,'samples':len(t)}

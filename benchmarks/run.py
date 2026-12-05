"""Raw measured timing, no comparisons with unmeasured baselines."""
import argparse,json,platform,sys,time,statistics,tracemalloc,os
from aetherbio.cli import example
from aetherbio.core import simulate
from aetherbio.storage import canonical
import numpy as np
import scipy
from pathlib import Path

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);a=p.parse_args();rows=[]
    for name in ('logistic-growth','reversible-transfer','stochastic-decay','boolean-clock'):
        project=example(name);trials=[]
        for i in range(6):
            tracemalloc.start();start=time.perf_counter();result=simulate(project);elapsed=time.perf_counter()-start;_,peak=tracemalloc.get_traced_memory();tracemalloc.stop()
            if result.status!='succeeded':raise RuntimeError('invalid workload result')
            trials.append({'seconds':elapsed,'python_traced_peak_bytes':peak,'output_bytes':result.time.nbytes+result.states.nbytes,'samples':len(result.time),'phase':'first invocation' if i==0 else 'warm'})
        times=[r['seconds'] for r in trials[1:]];rows.append({'template':name,'seed':project.experiment.seed,'trials':trials,'warm_median_seconds':statistics.median(times),'warm_range_seconds':[min(times),max(times)],'warm_p95_seconds':float(np.quantile(times,.95))})
    out={'scope':'simulation only; Python traced allocation, not process RSS; first invocation not a fresh interpreter','platform':platform.platform(),'cpu':platform.processor(),'python':sys.version,'numpy':np.__version__,'scipy':scipy.__version__,'threads':{k:os.environ.get(k) for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS')},'workloads':rows}
    with Path(a.out).open('xb') as f:f.write(canonical(out))
if __name__=='__main__':main()

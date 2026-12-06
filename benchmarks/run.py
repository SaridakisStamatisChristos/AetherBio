"""P01–P07 engineering workloads; each raw observation is correctness gated.
P05 is measured in the real browser by tests/test_browser.py, not here.
"""
from __future__ import annotations
import argparse,json,math,os,platform,statistics,subprocess,sys,tempfile,threading,time
from pathlib import Path


def cold():
    start=time.perf_counter()
    import aetherbio.core, aetherbio.render, aetherbio.cli
    print(json.dumps({'cold_import_seconds':time.perf_counter()-start}))


def network_fixture(states=100):
    from aetherbio.cli import example
    from aetherbio.schema import Project
    p=example('reversible-transfer').model_dump(by_alias=True)
    p['project_id']=f'benchmark-ring-{states}';p['title']='Synthetic conservative transfer ring'
    p['model']['species']=[{'id':f'S{i}','compartment':'well','initial':2.0 if i==0 else .1,'unit':'mol/L'} for i in range(states)]
    p['model']['reactions']=[{'id':f'R{i}_{d}','reactants':{f'S{i}':1},'products':{f'S{(i+d)%states}':1},'rate':{'kind':'mass_action','k':.1 if d==1 else .2,'unit':'s^-1'}} for i in range(states) for d in (-1,1)]
    p['experiment'].update(samples=1001,rtol=1e-8)
    return Project.model_validate(p)


def measured(fn):
    import psutil
    p=psutil.Process();stop=threading.Event()
    def rss():
        n=p.memory_info().rss
        for child in p.children(recursive=True):
            try:n+=child.memory_info().rss
            except (psutil.NoSuchProcess,psutil.AccessDenied):pass
        return n
    baseline=rss();peak=[baseline]
    def watch():
        while not stop.wait(.005):peak[0]=max(peak[0],rss())
    watcher=threading.Thread(target=watch,daemon=True);watcher.start();start=time.perf_counter()
    try:out=fn();elapsed=time.perf_counter()-start
    finally:stop.set();watcher.join()
    return dict(seconds=elapsed,baseline_rss_bytes=baseline,peak_sampled_rss_bytes=max(peak[0],rss()),incremental_rss_bytes=max(0,max(peak[0],rss())-baseline),**out)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--out');parser.add_argument('--workloads',default='P01,P02,P03,P04,P06,P07');parser.add_argument('--cold',action='store_true');parser.add_argument('--one',choices=['P01','P02','P03','P04','P06','P07'],help=argparse.SUPPRESS);args=parser.parse_args()
    if args.cold:return cold()
    if not args.out and not args.one:parser.error('--out required')
    for key in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS'):os.environ[key]='1'
    cold_result=None
    if not args.one:
        cold_start=time.perf_counter();cold_result=json.loads(subprocess.check_output([sys.executable,__file__,'--cold'],text=True));cold_result['cold_process_seconds']=time.perf_counter()-cold_start
    import numpy as np, scipy, psutil
    from scipy.linalg import expm
    from aetherbio.cli import example
    from aetherbio.core import simulate,compile_model
    from aetherbio.analysis import run_plan
    from aetherbio.render import render_plate,animate
    from aetherbio.schema import Project
    def edited(name,**changes):
        raw=example(name).model_dump(by_alias=True);raw['experiment'].update(changes);return Project.model_validate(raw)
    p1=edited('reversible-transfer',samples=1001,rtol=1e-8);p2=network_fixture();p3=example('stochastic-decay');p4=edited('logistic-growth',samples=1001)
    initial=np.asarray([s.initial for s in p2.model.species]);m=np.zeros((100,100))
    for i in range(100):m[i,i]=-.3;m[(i+1)%100,i]=.1;m[(i-1)%100,i]=.2
    independent_final=(expm(m*10)@initial)[[int(x[1:]) for x in compile_model(p2.model).ids]]
    def ode(p,reference):
        r=simulate(p);assert r.status=='succeeded';err=float(np.max(np.abs(r.states[-1]-reference)));assert err<2e-6
        return {'max_final_absolute_error':err,'samples':len(r.time),'states':len(r.ids),'output_bytes':r.time.nbytes+r.states.nbytes}
    def death():
        final=[];size=0
        for i in range(1000):
            p=p3.model_copy(update={'experiment':p3.experiment.model_copy(update={'seed':42,'stream':[0,i]})});r=simulate(p);assert r.status=='succeeded' and len(r.time)==101 and np.issubdtype(r.states.dtype,np.integer) and np.all(np.diff(r.states[:,0])<=0);final.append(int(r.states[-1,0]));size+=r.states.nbytes+r.time.nbytes
        expected=20*math.exp(-2);se=math.sqrt(20*math.exp(-2)*(1-math.exp(-2))/1000);error=abs(float(np.mean(final))-expected);assert error<=5*se
        return {'replicates':1000,'seed':42,'samples_per_run':101,'sample_mean_final':float(np.mean(final)),'expected_mean_final':expected,'output_bytes':size}
    def sweep():
        rates=[.05*(i+1) for i in range(20)];r=run_plan(p4,{'kind':'sweep','axes':{'parameter:r':rates}});assert len(r.cases)==20;size=0;err=0
        for rate,(_,v) in zip(rates,r.cases):
            assert v.status=='succeeded' and len(v.time)==1001;err=max(err,float(np.max(np.abs(v.states[:,0]-10/(1+4*np.exp(-rate*v.time))))));size+=v.states.nbytes+v.time.nbytes
        assert err<2e-6;return {'cases':20,'samples_per_case':1001,'maximum_absolute_error':err,'output_bytes':size}
    r=simulate(p1)
    def still():
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'plate.png';render_plate(r,['trajectory','conservation'],path);assert Image.open(path).size==(1920,1080);return {'pixels':[1920,1080],'panels':2,'output_bytes':path.stat().st_size}
    def film():
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'draft.mp4';animate(r,{'fps':30,'duration':10,'resolution':[1280,720]},path);v=json.loads((Path(d)/'draft.frames/video.json').read_text());assert v['frames']==300;return {'frames':300,'pixels':[1280,720],'output_bytes':path.stat().st_size}
    targets={'P01':(.25,64),'P02':(3,256),'P03':(8,256),'P04':(4,None),'P06':(2,None),'P07':(180,None)}
    funcs={'P01':lambda:ode(p1,np.array([.4+1.6*math.exp(-5),1.6-1.6*math.exp(-5)])),'P02':lambda:ode(p2,independent_final),'P03':death,'P04':sweep,'P06':still,'P07':film}
    if args.one:
        print(json.dumps(measured(funcs[args.one]),allow_nan=False));return
    rows=[]
    for k in args.workloads.split(','):
        cold_start=time.perf_counter();cold_trial=json.loads(subprocess.check_output([sys.executable,__file__,'--one',k],text=True));cold_trial['process_elapsed_seconds']=time.perf_counter()-cold_start
        fn=funcs[k];warmup=measured(fn);trials=[measured(fn) for _ in range(5)];t=[x['seconds'] for x in trials];med=statistics.median(t);sec,mb=targets[k]
        row={'id':k,'cold_trial':cold_trial,'warmup':warmup,'trials':trials,'warm_median_seconds':med,'warm_range_seconds':[min(t),max(t)],'warm_p95_seconds':float(np.quantile(t,.95,method='linear')),'budget_seconds':sec,'budget_incremental_rss_mb':mb,'budget_met':med<sec and (mb is None or max(x['incremental_rss_bytes'] for x in trials)<mb*1_000_000)};rows.append(row);print(k,med,row['budget_met'],flush=True)
    # Independent phase timings do not subtract noisy durations or pretend the
    # public simulate() entry point bypasses validation/compilation.
    from aetherbio.storage import write_result,open_result
    phase=[]
    for name,p in [('P01',p1),('P02',p2)]:
        samples=[]
        for trial in range(5):
            with tempfile.TemporaryDirectory() as d:
                start=time.perf_counter();compiled=compile_model(p.model);compile_seconds=time.perf_counter()-start
                start=time.perf_counter();result=simulate(p);simulation_seconds=time.perf_counter()-start
                assert result.status=='succeeded' and compiled.ids==result.ids
                start=time.perf_counter();path=write_result(result,Path(d)/'result');serialization_seconds=time.perf_counter()-start
                start=time.perf_counter();reopened=open_result(path);validated_read_seconds=time.perf_counter()-start
                np.testing.assert_array_equal(reopened.states,result.states)
                samples.append({'standalone_compile_seconds':compile_seconds,'simulate_including_compile_seconds':simulation_seconds,'serialize_seconds':serialization_seconds,'validated_read_seconds':validated_read_seconds,'bundle_bytes':sum(f.stat().st_size for f in path.iterdir() if f.is_file())})
        phase.append({'id':name,'trials':samples})
    out={'phase_timings':phase,'scope':'synthetic benign math only; peak process and child RSS sampled at 5ms, may miss brief spikes; five warm observations, linear quantile','cold_start':cold_result,'platform':platform.platform(),'cpu':platform.processor() or (next((line.split(':',1)[1].strip() for line in Path('/proc/cpuinfo').read_text().splitlines() if line.startswith('model name')),platform.machine()) if Path('/proc/cpuinfo').is_file() else os.environ.get('PROCESSOR_IDENTIFIER',platform.machine())),'logical_cpus':os.cpu_count(),'physical_cpus':psutil.cpu_count(logical=False),'ram_bytes':psutil.virtual_memory().total,'python':sys.version,'numpy':np.__version__,'scipy':scipy.__version__,'blas':np.__config__.show(mode='dicts'),'threads':{k:os.environ[k] for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS')},'workloads':rows}
    with Path(args.out).open('x',encoding='utf-8') as f:json.dump(out,f,indent=2,default=str,allow_nan=False)
if __name__=='__main__':main()

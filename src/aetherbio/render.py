"""Authoritative plots and observation-frame animation, entirely local."""
from __future__ import annotations
from pathlib import Path
import math, json, shutil, subprocess
import numpy as np
from .core import RunResult, compile_model, SCOPE
from .analysis import analyze
from .storage import canonical, atomic, file_hash, scientific
from .errors import BackendUnavailable


def recorded_states(result:RunResult):
    """Return exact SSA event states when a verified event history is present.

    Other families retain the recorded observation grid; no inferred events.
    """
    c=compile_model(result.project.model)
    if not c.exact_count:return result.time,result.states,'recorded observations'
    y=[int(v) for v in c.initial];ts=[float(result.time[0])];ys=[y.copy()];index={r:i for i,r in enumerate(c.reaction_ids)};S=c.stoichiometry
    for t,r in result.events:
        j=index[r];y=[v+int(delta) for v,delta in zip(y,S[:,j])];ts.append(t);ys.append(y.copy())
    if ts[-1]<result.time[-1]:ts.append(float(result.time[-1]));ys.append(y.copy())
    return np.array(ts),np.array(ys,dtype=np.int64),'exact recorded events (right-continuous)'

def _figure(result,kind='trajectory',theme='light',size=(12.8,7.2),upto=None,frame=None,annotation=None,axis_limits=None):
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib import rc_context
    from .schema import Boolean
    dark=theme=='dark';bg='#101820' if dark else '#ffffff';fg='#f1f5f9' if dark else '#172532'
    with rc_context({'text.color':fg,'axes.labelcolor':fg,'xtick.color':fg,'ytick.color':fg,'axes.edgecolor':fg,'svg.fonttype':'none','text.parse_math':False}):
        fig=Figure(figsize=size,facecolor=bg,layout='constrained');FigureCanvasAgg(fig);ax=fig.add_subplot(111,facecolor=bg)
        y=result.states;t=result.time;units=result.units; c=compile_model(result.project.model);limit=len(t) if upto is None else upto+1
        if result.status!='succeeded':raise ValueError('cannot publish failed trajectory as valid scientific plot')
        if kind=='trajectory':
            discrete=c.exact_count or isinstance(result.project.model,Boolean)
            if c.exact_count and len(result.events)<=100000:
                t,y,basis=recorded_states(result)
            else:basis='recorded observations (between-sample hold)' if discrete else 'recorded solver output'
            if frame is not None:
                display_time=frame['display_time'];limit=int(np.searchsorted(t,display_time,side='right'));draw_t=t[:limit];draw_y=y[:limit]
                if len(draw_t)==0:draw_t=t[:1];draw_y=y[:1]
                if display_time>draw_t[-1]:
                    if frame['mapping']=='linear presentation interpolation':
                        v=np.array([np.interp(display_time,t,y[:,i]) for i in range(y.shape[1])])
                    else:v=draw_y[-1]
                    draw_t=np.append(draw_t,display_time);draw_y=np.vstack([draw_y,v])
            else:
                limit=len(t) if upto is None else min(len(t),upto+1);draw_t=t[:limit];draw_y=y[:limit]
            for i,(s,u) in enumerate(zip(result.ids,units)):
                ax.plot(draw_t,draw_y[:,i],label=f'{s} [{u}]',drawstyle='steps-post' if discrete else 'default',linestyle=['-','--','-.',':'][i%4])
            ax.set_xlabel('Time ['+result.diagnostics['time_unit']+']');ax.set_ylabel('State value');ax.legend(labelcolor=fg,loc='best',fontsize=8)
            if frame is not None or upto is not None:
                ax.set_xlim(t[0],t[-1] if t[-1]>t[0] else t[0]+1);low=float(y.min());high=float(y.max());pad=max((high-low)*.05,.05);ax.set_ylim(low-pad,high+pad);x=frame['display_time'] if frame else t[upto];ax.axvline(x,color='#999999',linestyle=':')
            ax.text(.01,.01,basis if frame is None else frame['mapping']+' | t='+format(frame['display_time'],'.6g'),transform=ax.transAxes,color=fg,fontsize=8)
        elif kind=='analytic':
            data=analyze(result,'analytic');ax.plot(t,y[:,0],label='Numerical');ax.plot(t,data['reference'],label='Closed form',linestyle='--');ax.set_xlabel('Time ['+result.diagnostics['time_unit']+']');ax.set_ylabel(result.ids[0]+' ['+units[0]+']');ax.legend(labelcolor=fg)
        elif kind=='boolean':
            if not isinstance(result.project.model,Boolean):raise ValueError('Boolean raster requires Boolean model')
            ax.imshow(y.T,aspect='auto',interpolation='nearest',vmin=0,vmax=1,cmap='binary');ax.set_yticks(range(len(result.ids)),result.ids);ax.set_xlabel('Recorded tick index');ax.set_title('Binary state (white 0, black 1)')
        elif kind=='fractions':
            if not result.project.model.family.endswith('_teaching'):raise ValueError('fraction plot only for hypothetical compartment models')
            N=float(y[0].sum())
            for i,name in enumerate(result.ids):ax.plot(t,y[:,i]/N,label=name)
            ax.set_xlabel('Time [dimensionless]');ax.set_ylabel('Fraction of declared total');ax.set_ylim(0,1);ax.legend(labelcolor=fg)
        elif kind=='phase':
            data=analyze(result,'phase');pts=np.asarray(data['points']);vec=np.asarray(data['vectors'])
            if len(result.ids)==1:ax.plot(pts[:,0],vec[:,0]);ax.axhline(0,color='#777777');ax.set_ylabel('Derivative')
            else:
                ax.quiver(pts[:,0],pts[:,1],vec[:,0],vec[:,1],alpha=.35);ax.plot(y[:,0],y[:,1]);ax.set_ylabel(f'{result.ids[1]} [{units[1]}]')
            ax.set_xlabel(f'{result.ids[0]} [{units[0]}]')
            for eq in data['equilibria']['candidates']:
                if eq['classification']!='not_equilibrium':ax.scatter(eq['state'][0],eq['state'][1] if len(result.ids)==2 else 0,marker='D',label=eq['classification'])
        elif kind=='stoichiometry':
            S=c.stoichiometry
            if S is None or not S.shape[1]:raise ValueError('no reaction matrix')
            lim=max(1,int(np.max(np.abs(S))));im=ax.imshow(S,cmap='coolwarm',vmin=-lim,vmax=lim,aspect='auto');fig.colorbar(im,ax=ax,label='Net stoichiometric coefficient');ax.set_xticks(range(len(c.reaction_ids)),c.reaction_ids,rotation=35,ha='right');ax.set_yticks(range(len(c.ids)),c.ids)
            if S.size<=200:
                for i,j in np.ndindex(S.shape):ax.text(j,i,str(S[i,j]),ha='center',va='center')
        elif kind=='rates':
            if result.rates is None:raise ValueError('rates unavailable')
            for j,name in enumerate(c.reaction_ids):ax.plot(t,result.rates[:,j],label=name)
            ax.set_xlabel('Time [s]');ax.set_ylabel('Event rate [mol/L/s]');ax.legend(labelcolor=fg)
        elif kind=='conservation':
            if c.stoichiometry is None:raise ValueError('no stoichiometric invariant basis')
            from scipy.linalg import null_space
            basis=null_space(c.stoichiometry.T);res=(y.astype(float)-y[0])@basis
            if not basis.shape[1]:raise ValueError('no algebraic conservation relation')
            for i in range(res.shape[1]):ax.plot(t,res[:,i],label=f'Basis {i}')
            ax.axhline(0,color='#777777');ax.set_xlabel('Time [s]');ax.set_ylabel('Algebraic invariant drift');ax.legend(labelcolor=fg)
        else:raise ValueError('unsupported plot')
        if axis_limits is not None:
            if 'x' in axis_limits:ax.set_xlim(*axis_limits['x'])
            if 'y' in axis_limits:ax.set_ylim(*axis_limits['y'])
        if annotation:ax.text(.02,.98,annotation,transform=ax.transAxes,va='top',color=fg,fontsize=8,wrap=True)
        ax.grid(alpha=.15);ax.set_title(result.project.title+' — '+kind.replace('-',' '),color=fg);mh,_=scientific(result.project);fig.suptitle(SCOPE,fontsize=9,color=fg);fig.text(.01,.005,f'Method: {result.project.experiment.method} | Model: {mh[:12]} | Declared assumptions: '+ '; '.join(result.project.provenance.assumptions)[:140],fontsize=6,color=fg);return fig

def render(result:RunResult,PlotSpec,destination):
    """Write SVG or PNG without overwriting existing artifacts."""
    dst=Path(destination);spec={'kind':PlotSpec} if isinstance(PlotSpec,str) else PlotSpec
    if dst.suffix.lower() not in ('.svg','.png'):raise ValueError('expected SVG or PNG')
    fig=_figure(result,spec.get('kind','trajectory'),spec.get('theme','light'),tuple(spec.get('size',[12.8,7.2])),annotation=spec.get('annotation'),axis_limits=spec.get('axis_limits'))
    with dst.open('xb') as f:fig.savefig(f,format=dst.suffix[1:],dpi=100)
    fig.clear();return dst

def timeline(result:RunResult,fps=30,duration=10,mapping='nearest'):
    """Explicit integer-frame mapping with no fractional discrete states."""
    if type(fps) is not int or not 1<=fps<=60 or not math.isfinite(duration) or duration<=0 or fps*duration>1800:raise ValueError('invalid frame budget')
    if result.status!='succeeded' or not len(result.time):raise ValueError('successful trajectory required')
    if mapping not in ('nearest','hold','linear'):raise ValueError('unknown timeline mapping')
    n=round(fps*duration)
    if n<1 or abs(n-fps*duration)>1e-9:raise ValueError('duration must contain integer frames')
    from .schema import Boolean
    c=compile_model(result.project.model);discrete=c.exact_count or isinstance(result.project.model,Boolean)
    if discrete and mapping=='linear':raise ValueError('discrete state cannot be interpolated')
    exact=c.exact_count and len(result.events)<=100000
    t,y,basis=recorded_states(result) if exact else (result.time,result.states,'recorded observations')
    ts=np.linspace(result.time[0],result.time[-1],n);ix=np.searchsorted(t,ts,side='right')-1;rows=[]
    for i,(v,k) in enumerate(zip(ts,ix)):
        k=int(k);display=float(v)
        if discrete or mapping=='hold':display=float(v);label='exact event hold' if exact else 'previous recorded observation (between-sample hold)'
        elif mapping=='nearest':
            if k+1<len(t) and t[k+1]-v<v-t[k]:k+=1
            display=float(t[k]);label='nearest recorded solver observation'
        else:label='linear presentation interpolation'
        rows.append({'frame':i,'presentation_time':i/fps,'requested_model_time':float(v),'observation_index':k,'recorded_model_time':float(t[k]),'display_time':display,'mapping':label,'state_basis':basis})
    return rows

def animate(result:RunResult,TimelineSpec,output):
    """Render integer frame timeline; optional video with verified frame count."""
    dst=Path(output);spec=TimelineSpec;fps=spec.get('fps',30);duration=spec.get('duration',10);rows=timeline(result,fps,duration,spec.get('mapping','nearest'));size=spec.get('resolution',[1920,1080])
    if size not in ([1920,1080],[1080,1920],[1280,720],[720,1280],[640,360]):raise ValueError('unsupported resolution')
    if dst.exists():raise FileExistsError(dst)
    frames=dst.with_suffix('.frames') if dst.suffix=='.mp4' else dst;frames.mkdir(parents=True,exist_ok=False)
    for row in rows:
        i=row['frame'];fig=_figure(result,size=(size[0]/100,size[1]/100),frame=row,annotation=spec.get('annotation'),axis_limits=spec.get('axis_limits'));fig.savefig(frames/f'{i:06d}.png',dpi=100);fig.clear()
    atomic(frames/'timeline.json',canonical(rows))
    if dst.suffix!='.mp4':return frames
    ff=shutil.which('ffmpeg');probe=shutil.which('ffprobe')
    if not ff or not probe:raise BackendUnavailable('FFmpeg/ffprobe unavailable; numbered observation frames retained')
    tmp=dst.with_name('.'+dst.stem+'.partial.mp4');cmd=[ff,'-hide_banner','-loglevel','error','-n','-framerate',str(fps),'-i',str(frames/'%06d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-frames:v',str(len(rows)),str(tmp)]
    try:
        subprocess.run(cmd,check=True,timeout=300);info=json.loads(subprocess.check_output([probe,'-v','error','-count_frames','-show_streams','-of','json',str(tmp)],timeout=30));v=next(s for s in info['streams'] if s['codec_type']=='video')
        if int(v['nb_read_frames'])!=len(rows) or abs(float(v['duration'])-duration)>1/fps or [v['width'],v['height']]!=size:raise RuntimeError('video qualification mismatch')
        if dst.exists():raise FileExistsError(dst)
        tmp.rename(dst);atomic(frames/'video.json',canonical({'frames':len(rows),'fps':fps,'sha256':file_hash(dst),'probe':v,'command':cmd,'ffmpeg_version':subprocess.check_output([ff,'-version'],timeout=15,text=True).splitlines()[0]}));return dst
    finally:
        if tmp.exists():tmp.unlink()


def render_plate(result:RunResult,kinds,destination,*,size=(19.2,10.8),theme='light'):
    """Compose publication plate from independently rendered authoritative panels."""
    if not 1<=len(kinds)<=4:raise ValueError('one to four panels required')
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    import io
    from PIL import Image
    fig=Figure(figsize=size,layout='constrained');FigureCanvasAgg(fig)
    for i,kind in enumerate(kinds):
        panel=_figure(result,kind,theme,(size[0]/(2 if len(kinds)>1 else 1),size[1]/(2 if len(kinds)>2 else 1)))
        buf=io.BytesIO();panel.savefig(buf,format='png',dpi=120);buf.seek(0)
        ax=fig.add_subplot(2 if len(kinds)>2 else 1,2 if len(kinds)>1 else 1,i+1);ax.imshow(np.array(Image.open(buf)));ax.set_axis_off();panel.clear()
    dst=Path(destination)
    if dst.suffix!='.png':raise ValueError('raster plate requires PNG; individual plots retain vector SVG')
    with dst.open('xb') as f:fig.savefig(f,format='png',dpi=100)
    fig.clear();return dst


def render_ensemble(summary,destination):
    """Draw declared empirical quantiles, excluding explicitly failed cases."""
    if 'quantiles' not in summary:raise ValueError('no successful ensemble')
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    fig=Figure(figsize=(12.8,7.2),layout='constrained');FigureCanvasAgg(fig);ax=fig.add_subplot(111);t=np.array(summary['time']);q=np.array(summary['quantiles']);mean=np.array(summary['mean'])
    for j,(name,u) in enumerate(zip(summary['ids'],summary['units'])):
        line,=ax.plot(t,mean[:,j],label=f'{name} mean [{u}]');ax.fill_between(t,q[0,:,j],q[2,:,j],color=line.get_color(),alpha=.18)
    ax.set_xlabel('Time (canonical basis)');ax.set_ylabel('State');ax.set_title('Empirical 5–95% sample spread, not a confidence interval');ax.legend();fig.suptitle(SCOPE,fontsize=9);dst=Path(destination)
    if dst.suffix not in ('.png','.svg'):raise ValueError('unsupported plot format')
    with dst.open('xb') as f:fig.savefig(f,format=dst.suffix[1:],dpi=100)
    fig.clear();return dst

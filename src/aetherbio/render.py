"""Authoritative plots and observation-frame animation, entirely local."""
from __future__ import annotations
from pathlib import Path
import math, json, shutil, subprocess
import numpy as np
from .core import RunResult, compile_model, SCOPE
from .analysis import analyze
from .storage import canonical, atomic, file_hash


def _figure(result,kind='trajectory',theme='light',size=(12.8,7.2),upto=None):
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib import rc_context
    from .schema import Boolean
    dark=theme=='dark';bg='#101820' if dark else '#ffffff';fg='#f1f5f9' if dark else '#172532'
    with rc_context({'text.color':fg,'axes.labelcolor':fg,'xtick.color':fg,'ytick.color':fg,'axes.edgecolor':fg,'svg.fonttype':'none'}):
        fig=Figure(figsize=size,facecolor=bg,layout='constrained');FigureCanvasAgg(fig);ax=fig.add_subplot(111,facecolor=bg)
        y=result.states;t=result.time;units=result.units; c=compile_model(result.project.model);limit=len(t) if upto is None else upto+1
        if result.status!='succeeded':raise ValueError('cannot publish failed trajectory as valid scientific plot')
        if kind=='trajectory':
            discrete=c.exact_count or isinstance(result.project.model,Boolean)
            for i,(s,u) in enumerate(zip(result.ids,units)):
                ax.plot(t[:limit],y[:limit,i],label=f'{s} [{u}]',drawstyle='steps-post' if discrete else 'default',linestyle=['-','--','-.',':'][i%4])
            ax.set_xlabel('Time ['+result.diagnostics['time_unit']+']');ax.set_ylabel('State value');ax.legend(labelcolor=fg)
            if upto is not None:
                ax.set_xlim(t[0],t[-1] if t[-1]>t[0] else t[0]+1);low=float(y.min());high=float(y.max());pad=max((high-low)*.05,.05);ax.set_ylim(low-pad,high+pad);ax.axvline(t[upto],color='#999999',linestyle=':')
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
        ax.grid(alpha=.15);ax.set_title(result.project.title+' — '+kind.replace('-',' '),color=fg);fig.suptitle(SCOPE,fontsize=9,color=fg);return fig

def render(result:RunResult,PlotSpec,destination):
    """Write SVG or PNG without overwriting existing artifacts."""
    dst=Path(destination);spec={'kind':PlotSpec} if isinstance(PlotSpec,str) else PlotSpec
    if dst.suffix.lower() not in ('.svg','.png'):raise ValueError('expected SVG or PNG')
    fig=_figure(result,spec.get('kind','trajectory'),spec.get('theme','light'),tuple(spec.get('size',[12.8,7.2])))
    with dst.open('xb') as f:fig.savefig(f,format=dst.suffix[1:],dpi=100)
    fig.clear();return dst

def timeline(result:RunResult,fps=30,duration=10):
    if type(fps) is not int or not 1<=fps<=60 or not math.isfinite(duration) or duration<=0 or fps*duration>1800:raise ValueError('invalid frame budget')
    if result.status!='succeeded' or not len(result.time):raise ValueError('successful trajectory required')
    n=round(fps*duration)
    if n<1 or abs(n-fps*duration)>1e-9:raise ValueError('duration must contain integer frames')
    ts=np.linspace(result.time[0],result.time[-1],n);ix=np.searchsorted(result.time,ts,side='right')-1
    return [{'frame':i,'presentation_time':i/fps,'requested_model_time':float(t),'observation_index':int(k),'recorded_model_time':float(result.time[k]),'mapping':'previous recorded observation (not exact event timing)'} for i,(t,k) in enumerate(zip(ts,ix))]

def animate(result:RunResult,TimelineSpec,output):
    """Render integer frame timeline; optional video with verified frame count."""
    dst=Path(output);spec=TimelineSpec;fps=spec.get('fps',30);duration=spec.get('duration',10);rows=timeline(result,fps,duration);size=spec.get('resolution',[1920,1080])
    if size not in ([1920,1080],[1080,1920],[1280,720],[720,1280],[640,360]):raise ValueError('unsupported resolution')
    if dst.exists():raise FileExistsError(dst)
    frames=dst.with_suffix('.frames') if dst.suffix=='.mp4' else dst;frames.mkdir(parents=True,exist_ok=False)
    for row in rows:
        i=row['frame'];fig=_figure(result,size=(size[0]/100,size[1]/100),upto=row['observation_index']);fig.savefig(frames/f'{i:06d}.png',dpi=100);fig.clear()
    atomic(frames/'timeline.json',canonical(rows))
    if dst.suffix!='.mp4':return frames
    ff=shutil.which('ffmpeg');probe=shutil.which('ffprobe')
    if not ff or not probe:raise RuntimeError('FFmpeg/ffprobe unavailable; numbered observation frames retained')
    tmp=dst.with_name('.'+dst.stem+'.partial.mp4');cmd=[ff,'-hide_banner','-loglevel','error','-n','-framerate',str(fps),'-i',str(frames/'%06d.png'),'-c:v','libx264','-pix_fmt','yuv420p','-frames:v',str(len(rows)),str(tmp)]
    try:
        subprocess.run(cmd,check=True,timeout=300);info=json.loads(subprocess.check_output([probe,'-v','error','-count_frames','-show_streams','-of','json',str(tmp)],timeout=30));v=next(s for s in info['streams'] if s['codec_type']=='video')
        if int(v['nb_read_frames'])!=len(rows) or abs(float(v['duration'])-duration)>1/fps or [v['width'],v['height']]!=size:raise RuntimeError('video qualification mismatch')
        if dst.exists():raise FileExistsError(dst)
        tmp.rename(dst);atomic(frames/'video.json',canonical({'frames':len(rows),'fps':fps,'sha256':file_hash(dst),'probe':v,'command':cmd}));return dst
    finally:
        if tmp.exists():tmp.unlink()

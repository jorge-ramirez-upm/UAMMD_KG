"""Regenerate the corresponding R9 closure figure from its adjacent CSVs."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

FIGURE = None
DATA = Path(__file__).resolve().parents[1]
FONT = 9
DPI = 180
COLORS = ('#3a668a','#ad653a','#567342')
WEAK = 'F04_N010_RP080_EE04_EA04'
MODES = ('FS_total','FS_inter','FS_distinct','heterogeneous','CM')


def rows(name):
    with (DATA/f'{name}.csv').open(newline='') as stream:
        return list(csv.DictReader(stream))


def num(value):
    return float(value) if value else np.nan


def connectivity():
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    source=rows('prediction_mae')
    for j,scope in enumerate(('all','without_EE04')):
        selected={r['model']:float(r['mae']) for r in source
                  if r['sample']=='matched_snapshot_mean' and r['scope']==scope}
        axes[0].bar(np.arange(5)+(j-.5)*.34,[selected[m] for m in MODES],width=.34,
                    label=('All 15','Without EE04')[j],color=COLORS[j])
    axes[0].set(yscale='log',ylabel='Mean absolute giant-fraction error',xticks=range(5),
                xticklabels=['FS total','FS inter','FS distinct','Remaining F','CM'])
    axes[0].tick_params(axis='x',labelrotation=30)
    axes[0].legend(frameon=False)
    for record in rows('CM_vs_B_history'):
        weak=record['system']==WEAK
        axes[1].plot(float(record['B']),float(record['CM']),'o',ms=4,color=COLORS[int(weak)])
    axes[1].plot([.6,1],[.6,1],color='.5',lw=.8)
    axes[1].set(xlabel='Degree-preserving null giant fraction',
                ylabel='Analytical configuration-model giant fraction')
    return fig


def winding():
    fig,axes=plt.subplots(1,2,figsize=(10,4),layout='constrained')
    ranks=[r for r in rows('winding_rank_history') if r['system']==WEAK]
    for j,rep in enumerate(('r001','r002','r003')):
        sub={int(r['rank']):float(r['probability']) for r in ranks if r['replica']==rep}
        axes[0].bar(np.arange(4)+(j-1)*.25,[sub[k] for k in range(4)],
                    width=.24,label=rep,color=COLORS[j])
    axes[0].set(xlabel='Maximum component winding rank',ylabel='EE04 snapshot fraction',xticks=range(4))
    axes[0].legend(frameon=False)
    data=[r for r in rows('nonwrapping_vs_R4') if r['system']==WEAK]
    for j,weight in enumerate(('number','star')):
        selected=[float(r['TV']) for r in data if r['weight']==weight]
        axes[1].bar(np.arange(3)+(j-.5)*.35,selected,width=.34,color=COLORS[j],label=weight)
    axes[1].set(xticks=range(3),xticklabels=['r001','r002','r003'],
                ylabel='EE04 distribution total variation')
    axes[1].legend(frameon=False)
    return fig


def structure():
    metrics=('clustering','assortativity','bridge_fraction','articulation_fraction','core2','core3')
    records=rows('observed_and_null_system')
    lookup={(r['system'],r['metric'],r['group']):r for r in records if r['group'] in ('observed','A','B')}
    systems=sorted({s for s,_,_ in lookup})
    fig,axes=plt.subplots(2,3,figsize=(14,9),layout='constrained')
    for ax,metric in zip(axes.flat,metrics):
        for j,group in enumerate(('observed','A','B')):
            for i,sid in enumerate(systems):
                r=lookup[sid,metric,group]
                y=i+(j-1)*.23
                m,lo,hi=[num(r[k]) for k in ('mean','lo95','hi95')]
                ax.plot(m,y,'o',color=COLORS[j],ms=3)
                if np.isfinite(lo) and np.isfinite(hi):
                    ax.hlines(y,lo,hi,color=COLORS[j],lw=.8)
            ax.plot([],[],'o',color=COLORS[j],label=('Observed','Null A','Null B')[j])
        ax.set(title=metric.replace('_',' '),yticks=range(len(systems)),
               yticklabels=[s.removeprefix('F04_N010_RP080_') for s in systems]
               if ax in (axes[0,0],axes[1,0]) else [])
        ax.invert_yaxis()
    axes[0,0].legend(frameon=False)
    return fig


def overlap():
    fig,axes=plt.subplots(1,3,figsize=(12,4),layout='constrained',sharey=True)
    records=rows('overlap_clustering')
    for j,(ax,series) in enumerate(zip(axes,('density','arm_length','functionality'))):
        subset=sorted((r for r in records if r['series']==series),key=lambda r:float(r['value']))
        for r in subset:
            x,y=[num(r[k]) for k in ('overlap','excess')]
            x0,x1,y0,y1=[num(r[k]) for k in ('overlap_lo95','overlap_hi95','excess_lo95','excess_hi95')]
            ax.hlines(y,x0,x1,color=COLORS[j],lw=.8)
            ax.vlines(x,y0,y1,color=COLORS[j],lw=.8)
            ax.plot(x,y,'o',color=COLORS[j],markerfacecolor=COLORS[j]
                    if r['reference_status']=='qualified' else 'none')
            ax.annotate(f"{float(r['value']):g}",(x,y),xytext=(4,4),
                        textcoords='offset points',fontsize=8)
        ax.set(title=series.replace('_',' '),xlabel=r'$\rho_p/\rho_p^*$')
    axes[0].set_ylabel('Observed clustering − degree-preserving null')
    fig.supxlabel('Open symbols use provisional dilute radii',fontsize=9)
    return fig


if __name__=='__main__':
    plt.rcParams.update({'font.size':FONT})
    figure=dict(connectivity=connectivity,winding=winding,network_structure=structure,
                overlap_clustering=overlap)[FIGURE]()
    for suffix in ('pdf','png'):
        figure.savefig(Path(__file__).with_suffix('.'+suffix),dpi=DPI)

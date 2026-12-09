"""Regenerate the corresponding R9 figure from published CSV tables."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

FIGURE = None
DATA = Path(__file__).resolve().parent.parent
FIGSIZE = (13, 9)
FONT = 9
DPI = 180
FORMATS = ('pdf','png')
COLORS = ('#386a8b','#ae5b34','#536c3d','#816193','#b08729')
MODELS = {'FS_total':'FS total','FS_inter':'FS interstar','FS_distinct':'FS distinct',
          'heterogeneous':'Remaining functionality','CM':'Configuration model'}


def rows(name):
    with (DATA/f'{name}.csv').open(newline='') as stream:
        return list(csv.DictReader(stream))


def number(row,key):
    return float(row[key]) if row[key] else np.nan


def point(ax,x,row,color,orientation='vertical'):
    val,lo,hi = (number(row,k) for k in ('mean','lo95','hi95'))
    if orientation=='vertical':
        ax.plot(x,val,'o',color=color,ms=3)
        ax.vlines(x,lo,hi,color=color,lw=.8)
    else:
        ax.plot(val,x,'o',color=color,ms=3)
        ax.hlines(x,lo,hi,color=color,lw=.8)


def abbreviated(key):
    return key.removeprefix('F04_N010_RP080_')


def branching():
    fig,axes = plt.subplots(2,1,figsize=FIGSIZE,layout='constrained')
    source = rows('system_predictions')
    index={(r['system'],r['sample'],r['model'],r['statistic']):r for r in source}
    systems=sorted({r['system'] for r in source})
    x=np.arange(len(systems))
    for j,(model,title) in enumerate(MODELS.items()):
        color=COLORS[j]
        offset=(j-2)*.12
        for i,system in enumerate(systems):
            k=(system,'matched_snapshot_mean',model)
            point(axes[0],x[i]+offset,index[(*k,'predicted_giant')],color)
            point(axes[1],x[i]+offset,index[(*k,'prediction_minus_observed')],color)
        axes[0].plot([],[],'o',color=color,label=title,ms=4)
    seen=[number(index[s,'matched_snapshot_mean','CM','observed_largest'],'mean') for s in systems]
    axes[0].plot(x,seen,'k_',ms=11,label='Observed largest component')
    axes[0].set_ylabel('Star fraction')
    axes[0].legend(frameon=False,ncol=3)
    axes[1].axhline(0,color='.55',lw=.8)
    axes[1].set_ylabel('Prediction − observed')
    for ax in axes:
        ax.set(xticks=x,xticklabels=[abbreviated(s) for s in systems])
        ax.tick_params(axis='x',labelrotation=50)
    return fig


def spatial():
    fig,axes=plt.subplots(2,2,figsize=FIGSIZE,layout='constrained')
    metrics={(r['system'],r['metric']):r for r in rows('system_metrics')
             if r['group']=='spatial' and r['statistic']=='value'}
    systems=sorted({s for s,_ in metrics})
    fields=('wrap_x','wrap_y','wrap_z','wrap_any','wrap_xyz','wrapping_fraction')
    matrix=np.array([[number(metrics[s,k],'mean') for k in fields] for s in systems])
    ax=axes[0,0]
    image=ax.imshow(matrix,vmin=0,vmax=1,aspect='auto',cmap='viridis')
    ax.set(yticks=np.arange(len(systems)),yticklabels=[abbreviated(s) for s in systems],
           xticks=np.arange(len(fields)),xticklabels=['x','y','z','any','all axes','wrapping mass'])
    fig.colorbar(image,ax=ax,label='Probability or fraction')
    for j,k in enumerate(('max_rank','full_max_rank')):
        for i,s in enumerate(systems):
            point(axes[0,1],i+(j-.5)*.24,metrics[s,k],COLORS[j],orientation='horizontal')
        axes[0,1].plot([],[],'o',color=COLORS[j],label=['Interstar','Full bonded'][j])
    axes[0,1].set(xlabel='Mean maximum winding rank',yticks=range(len(systems)),yticklabels=[],
                  xlim=(-.05,3.05))
    axes[0,1].invert_yaxis()
    axes[0,1].legend(frameon=False)
    dist=rows('system_distributions')
    samples=['F04_N010_RP080_EE04_EA04','F04_N010_RP080_EE08_EA04',
             'F04_N010_RP080_EE12_EA04','F04_N040_RP080_EE08_EA04']
    for ax,weight in zip(axes[1],('number','star')):
        for j,s in enumerate(samples):
            for kind,ls in [('nonwrap','-'),('finite','--')]:
                subset=sorted((int(r['size']),number(r,'mean')) for r in dist if r['system']==s
                              and r['model']=='observed' and r['quantity']==f'{kind}_{weight}')
                if not subset:
                    continue
                bins=np.zeros(subset[-1][0])
                for size,value in subset:
                    bins[size-1]=value
                bins[bins<=0]=np.nan
                ax.plot(np.arange(1,len(bins)+1),bins,ls=ls,color=COLORS[j],marker='.',
                        ms=2,label=s if kind=='nonwrap' else None)
        ax.set(xscale='log',yscale='log',xlabel='Cluster size (stars)',
               ylabel=f'{weight.capitalize()}-weighted probability')
    axes[1,0].legend(frameon=False,fontsize=7)
    axes[1,1].set_title('Solid: nonwrapping · dashed: one largest removed')
    return fig


def nulls():
    fig,axes=plt.subplots(2,3,figsize=FIGSIZE,layout='constrained')
    metrics={(r['system'],r['group'],r['metric']):r for r in rows('system_metrics')
             if r['group'] in ('observed_minus_A','observed_minus_B') and r['statistic']=='value'}
    systems=sorted({s for s,_,_ in metrics})
    for metric,ax in zip(('largest_fraction','assortativity','clustering',
                         'bridge_fraction','articulation_fraction','core2'),axes.flat):
        for j,model in enumerate(('A','B')):
            for i,s in enumerate(systems):
                point(ax,i+(j-.5)*.27,metrics[s,'observed_minus_'+model,metric],COLORS[j],
                      orientation='horizontal')
            ax.plot([],[],'o',color=COLORS[j],label=f'Null {model}')
        ax.axvline(0,color='.6',lw=.6)
        ax.set(yticks=range(len(systems)),yticklabels=[abbreviated(s) for s in systems]
               if ax in (axes[0,0],axes[1,0]) else [],
               xlabel='Observed − null',title=metric.replace('_',' '))
        ax.invert_yaxis()
    axes[0,0].legend(frameon=False)
    return fig


def main():
    plt.rcParams.update({'font.size':FONT})
    fig={'branching_predictions':branching,'spatial_wrapping':spatial,
         'randomized_networks':nulls}[FIGURE]()
    for suffix in FORMATS:
        fig.savefig(Path(__file__).with_suffix('.'+suffix),dpi=DPI)


if __name__=='__main__':
    main()

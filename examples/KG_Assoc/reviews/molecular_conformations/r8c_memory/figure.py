"""Regenerate the corresponding PDF and PNG from the saved R8c CSVs."""
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

FIGURE = None
HERE = Path(__file__).resolve().parent
DATA = HERE.parent
DPI = 180
FONT = 9
COLORS = ('#28638e','#b45328','#5c7837')
LABELS = {'arm_vector':'Whole-arm vector',
          'extension_squared':'Squared extension','bend_cosine':'Bending cosine'}
MODES = tuple(LABELS)
PARTNERS = ('same_sticker','same_partner_star','different_star','intrastar_different_sticker')
PARTNER_LABELS = ('Same sticker','New sticker / same star','Different star','Intrastar / new sticker')
CENTRAL = 'F04_N010_RP080_EE08_EA04'


def table(name, predicate=lambda row: True):
    with (DATA/f'{name}.csv').open(newline='') as stream:
        return [r for r in csv.DictReader(stream) if predicate(r)]


def num(row,key):
    return float(row[key]) if row[key] else np.nan


def primary(row):
    return row['window']=='primary' and row['dilution']=='O010' and row['partner']=='all'


def estimates():
    return {(r['system'],r['mode']):r for r in table('memory',primary)}


def series(title):
    return [(float(r['value']),r['system']) for r in table('series',lambda r:r['series']==title)]


def point(ax,x,record,color,key='memory',marker='o',filled=True,label=None):
    value,lo,hi = (num(record,column) for column in (key,key+'_lo95',key+'_hi95'))
    if np.isfinite(value):
        if np.isfinite(lo) and np.isfinite(hi):
            ax.vlines(x,lo,hi,color=color,alpha=.8)
        ax.plot(x,value,marker,linestyle='none',color=color,
                markerfacecolor=color if filled else 'none',label=label)


def comparison(ax,title,lookup):
    points = series(title)
    for i,mode in enumerate(MODES):
        x = np.array([a for a,_ in points])
        rows = [lookup[system,mode] for _,system in points]
        ax.plot(x,[num(r,'memory') for r in rows],'-',lw=.8,color=COLORS[i],label=LABELS[mode])
        for xpos,r in zip(x,rows):
            point(ax,xpos,r,COLORS[i],filled=r['volume_qualification']=='equivalent')
    ax.axhline(0,color='.55',lw=.65)
    ax.set(xlabel={'Ea':r'$E_a$','Ee':r'$E_e$','arm_length':'Arm length N',
                   'functionality':'Functionality','density':r'Polymer density ($\sigma^{-3}$)'}[title],
           ylabel='Remaining reference correlation',xticks=x)


def energy(title):
    fig,ax = plt.subplots(figsize=(6,4),layout='constrained')
    comparison(ax,title,estimates())
    ax.legend(frameon=False)
    return fig


def architectures():
    fig,axes = plt.subplots(1,3,figsize=(11,3.8),layout='constrained')
    lookup = estimates()
    for ax,title in zip(axes,('functionality','arm_length','density')):
        comparison(ax,title,lookup)
    axes[0].legend(frameon=False)
    return fig


def survival_panel():
    fig,axes = plt.subplots(1,2,figsize=(10,4),sharey=True,layout='constrained')
    lookup = estimates()
    for ax,title in zip(axes,('Ea','Ee')):
        points = dict((system,x) for x,system in series(title))
        rows = table('completed_durations',lambda r:r['partner']=='all' and r['system'] in points)
        for system,x in points.items():
            curves = []
            for rep in ('r001','r002','r003'):
                block = [r for r in rows if r['system']==system and r['replica']==rep]
                if block:
                    curves.append((np.array([int(r['age']) for r in block]),
                                   np.array([float(r['survival_completed']) for r in block])))
            grid = np.unique(np.concatenate([t for t,_ in curves]+[np.array([0])]))
            y = []
            for t,s in curves:
                ind = np.searchsorted(t,grid,side='right')
                y.append(np.r_[1,s][ind])
            ax.step(grid,np.mean(y,axis=0),where='post',label=f'{title}={x:g}')
        for i,mode in enumerate(MODES):
            t = num(lookup[CENTRAL,mode],'tau')
            if np.isfinite(t):
                ax.axvline(t,ls='--',color=COLORS[i],lw=.8,label=LABELS[mode])
        ax.set(xscale='symlog',xlabel='Free residence (τ)',ylim=(0,1.02))
        ax.legend(frameon=False,fontsize=7)
    axes[0].set_ylabel('Completed-event fraction beyond time')
    return fig


def partners():
    fig,axes = plt.subplots(1,3,figsize=(11,4),layout='constrained')
    cases = dict((system,x) for x,system in series('Ea'))
    values = {(r['system'],r['mode'],r['partner']):r for r in table(
          'memory',lambda r:r['dilution']=='O010' and r['window']=='primary' and
          r['partner'] in PARTNERS and r['system'] in cases)}
    for ax,mode in zip(axes,MODES):
        for i,(cause,label) in enumerate(zip(PARTNERS,PARTNER_LABELS)):
            color = plt.get_cmap('tab10')(i)
            x = np.array(list(cases.values()))+(i-1.5)*.11
            ax.plot(x,[num(values[system,mode,cause],'memory') for system in cases],
                    color=color,lw=.8,label=label)
            for xpos,system in zip(x,cases):
                row = values[system,mode,cause]
                point(ax,xpos,row,color,filled=(int(row['history_count'])==3 and
                                                row['volume_qualification']=='equivalent'))
        ax.axhline(0,color='.55',lw=.65)
        ax.set(title=LABELS[mode],xlabel=r'$E_a$',ylabel='Remaining reference correlation',
               xticks=list(cases.values()))
    axes[0].legend(frameon=False,fontsize=7)
    return fig


def volumes():
    fig,axes = plt.subplots(1,3,figsize=(12,5.5),sharey=True,layout='constrained')
    rows = table('contrasts',lambda r:r['comparison']=='O010_minus_O020' and r['partner']=='all')
    for ax,mode in zip(axes,MODES):
        group = [r for r in rows if r['mode']==mode]
        for j,r in enumerate(group):
            value,lo,hi = (num(r,key) for key in ('difference','lo95','hi95'))
            ax.plot(value,j,'o',color=COLORS[MODES.index(mode)],ms=3)
            if np.isfinite(lo) and np.isfinite(hi):
                ax.hlines(j,lo,hi,color=COLORS[MODES.index(mode)])
        ax.axvline(0,color='.55',lw=.65)
        ax.set(title=LABELS[mode],xlabel='O010 − O020 memory',yticks=range(len(group)),
               yticklabels=[r['system'] for r in group])
    return fig


def after():
    fig,ax = plt.subplots(figsize=(7,6),layout='constrained')
    lookup = estimates()
    names = sorted({case for case,_ in lookup})
    data = np.array([[num(lookup[system,mode],'p_after_tau') for mode in MODES] for system in names])
    grid = ax.imshow(data,aspect='auto',vmin=0,vmax=1,cmap='viridis')
    for y,system in enumerate(names):
        for x,mode in enumerate(MODES):
            v = data[y,x]
            marker = '' if lookup[system,mode]['volume_qualification']=='equivalent' else '*'
            ax.text(x,y,f'{100*v:.0f}%{marker}' if np.isfinite(v) else '—',
                    ha='center',va='center',color='black' if v>.62 else 'white',fontsize=8)
    ax.set(xticks=range(3),xticklabels=list(LABELS.values()),yticks=range(len(names)),yticklabels=names,
           xlabel='* Reference time pending two-volume qualification')
    fig.colorbar(grid,ax=ax,label='Completed-event fraction beyond 1/e')
    return fig


def main():
    plt.rcParams.update({'font.size':FONT})
    plots = dict(residence=survival_panel,memory_vs_Ea=lambda:energy('Ea'),
                 memory_vs_Ee=lambda:energy('Ee'),architecture=architectures,
                 partner_outcomes=partners,volume_sensitivity=volumes,after_relaxation=after)
    figure = plots[FIGURE]()
    for suffix in ('pdf','png'):
        figure.savefig(HERE/f'{Path(__file__).stem}.{suffix}',dpi=DPI)


if __name__=='__main__':
    main()

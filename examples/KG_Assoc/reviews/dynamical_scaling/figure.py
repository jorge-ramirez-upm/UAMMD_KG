"""Regenerate this R10 figure from its sibling attempt's tables directory."""
from collections import defaultdict
import csv
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve()
TABLES = HERE.parents[2] / 'tables'
OUTPUT_FORMATS = ('pdf', 'png')
COLORS = ('#386cb0', '#7a5195', '#cc5500', '#22856a', '#8e2430')
CENTRAL = 'F04_N010_RP080'
MODE = {'bond': 'continuous bond', 'partner': 'sticker partner'}


def rows(name):
    with (TABLES/f'{name}.csv').open(newline='') as stream:
        return list(csv.DictReader(stream))


def grouped(data, *cols):
    out = defaultdict(list)
    for row in data:
        out[tuple(row[c] for c in cols)].append(row)
    return out


def series(name):
    return sorted(((float(r['value']), r['system_id']) for r in rows('controlled_series')
                   if r['series'] == name))


def value(row, key):
    return float(row[key]) if row[key] else np.nan


def line(ax, selected, x, y, **style):
    selected = sorted((r for r in selected if r[x] != ''), key=lambda r: float(r[x]))
    if selected:
        ax.plot([value(r,x) for r in selected], [value(r,y) for r in selected], **style)


def superposition():
    data = grouped(rows('stress_curves'), 'system_id', 'replica')
    fig, axes = plt.subplots(2, 5, figsize=(16, 6), squeeze=False)
    for i, (ea, sid) in enumerate(series('Ea')):
        color = COLORS[i]
        for j, field in enumerate(('G', 'delta_G')):
            for k, (x, label) in enumerate((('time', 'Time (τ)'),
                                           ('t_over_tau_bond', 't / bond 1/e lifetime'),
                                           ('t_over_tau_partner', 't / partner 1/e time'),
                                           ('t_over_tau_free', 't / free sticker 1/e time'),
                                           ('t_over_tau_edge', 't / edge 1/e lifetime'))):
                ax = axes[j,k]
                for rep in ('r001', 'r002', 'r003'):
                    subset = [r for r in data[sid,rep] if int(r['n_pairs']) >= 100
                              and int(r['reference_n_pairs']) >= 100 and float(r['time']) >= 32.]
                    style = dict(color=color, alpha=.68, linewidth=1,
                                 label=f'Ea={ea:g}' if rep == 'r001' and (j,k) == (0,0) else None)
                    line(ax, subset, x, field, **style)
                ax.set(xscale='log', yscale='symlog', xlabel=label,
                       ylabel='G (ε/σ³)' if j == 0 else 'ΔG (ε/σ³)')
                ax.axhline(0, color='.6', linewidth=.6)
    for ax in axes.flat:
        ax.set_yscale('symlog', linthresh=.002)
    axes[0,0].legend(frameon=False)
    return fig


def collapse_scores():
    data = rows('collapse_summary')
    methods = ('physical_time', 'tau_bond', 'tau_partner', 'tau_free', 'tau_edge',
               'horizontal_fit', 'horizontal_vertical_fit')
    labels = ('Physical', 'Bond', 'Partner', 'Free', 'Edge', 'H fit', 'H + V fit')
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), squeeze=False)
    for i, obs in enumerate(('G', 'delta_G')):
        for j, window in enumerate(('primary', 'late')):
            ax = axes[i,j]
            for k, (ea, sid) in enumerate(series('Ea')[1:]):
                selected = {r['method']: r for r in data if r['system_id'] == sid and
                            r['observable'] == obs and r['window'] == window and
                            r['metric'] == 'nrmse' and r['n'] == '3'}
                for x, method in enumerate(methods):
                    if method in selected:
                        r = selected[method]
                        ax.errorbar(x+.18*(k-1), value(r,'mean'), yerr=value(r,'sd'), fmt='o',
                                    color=COLORS[k+1], label=f'Ea={ea:g}' if x == 0 else None)
            ax.set(xticks=range(len(methods)), xticklabels=labels,
                   title=f'{obs} · {window} window', ylabel='Normalized RMS residual')
            ax.tick_params(axis='x', labelrotation=25)
    axes[0,0].legend(frameon=False)
    return fig


def msd_scaling():
    data = grouped(rows('msd_histories'), 'system_id', 'frame', 'replica')
    fig, axes = plt.subplots(2, 3, figsize=(12, 6), squeeze=False)
    for i, (ea, sid) in enumerate(series('Ea')):
        for j, frame in enumerate(('lab', 'com_subtracted')):
            for k, (x,y,label) in enumerate((
                ('time', 'msd', 'Time (τ)'),
                ('t_over_tau_bond', 'msd_over_rg2', 't / bond 1/e lifetime'),
                ('t_over_tau_partner', 'msd_over_rg2', 't / partner 1/e time'),
            )):
                ax = axes[j,k]
                for rep in ('r001', 'r002', 'r003'):
                    line(ax, data[sid,frame,rep], x, y, color=COLORS[i], alpha=.65,
                         label=f'Ea={ea:g}' if (j,k,rep) == (0,0,'r001') else None)
                ax.set(xscale='log', yscale='log', xlabel=label,
                       ylabel=f'{frame} MSD' + (' (σ²)' if k == 0 else ' / Rg²'))
    for j, frame in enumerate(('lab', 'com_subtracted')):
        for rep in ('r001', 'r002', 'r003'):
            line(axes[j,0], data[f'{CENTRAL}_NONASSOC',frame,rep], 'time', 'msd',
                 color='.3', linestyle='--', alpha=.65,
                 label='Control' if (j,rep) == (0,'r001') else None)
    axes[0,0].legend(frameon=False)
    return fig


def mobility_series():
    data = rows('mobility_summary')
    fig, axes = plt.subplots(2, 3, figsize=(12, 6.5), squeeze=False)
    for ax, name in zip(axes.flat, ('Ea', 'Ee', 'density', 'arm_length', 'functionality')):
        selection = [(x,sid) for x,sid in series(name)]
        look = {(r['system_id'], r['frame']): r for r in data if r['metric'] == 'mobility'
                and r['time'] == '100000'}
        for i, frame in enumerate(('lab', 'com_subtracted')):
            selected = [look[sid,frame] for _, sid in selection]
            ax.errorbar([x for x,_ in selection], [value(r,'mean') for r in selected],
                        yerr=[value(r,'sd') for r in selected], marker='o', color=COLORS[i],
                        label=frame, lw=1)
        ax.set(xlabel=name, ylabel='MSD/(6t) at 100,000 τ (σ²/τ)', yscale='log')
    axes[0,0].legend(frameon=False)
    axes[-1,-1].axis('off')
    return fig


def length_scales():
    data = rows('scattering_summary')
    hist = rows('scattering_histories')
    fig, axes = plt.subplots(2, 2, figsize=(9, 7))
    for j, frame in enumerate(('lab', 'com_subtracted')):
        for i, (ea, sid) in enumerate(series('Ea')):
            common = [r for r in data if r['system_id'] == sid and r['frame'] == frame
                      and r['source'] == 'R5b']
            qrg = {r['q']: r['mean'] for r in common if r['metric'] == 'qRg'}
            tau = [dict(r, inverse_q2=float(r['q'])**-2) for r in common if r['metric'] == 'tau']
            dapp = [dict(r, qRg=qrg[r['q']]) for r in common if r['metric'] == 'D_app']
            line(axes[j,0], tau, 'inverse_q2', 'mean', color=COLORS[i], marker='o',
                 label=f'Ea={ea:g}')
            line(axes[j,1], dapp, 'qRg', 'mean', color=COLORS[i], marker='o')
            for r in hist:
                if (r['system_id'],r['frame'],r['source']) != (sid,frame,'R5b'):
                    continue
                for field, marker in (('lower_bound','^'), ('upper_bound','v')):
                    if r[field]:
                        axes[j,0].scatter(float(r['q'])**-2, float(r[field]), s=15,
                                          marker=marker, facecolors='none', edgecolors=COLORS[i])
            if frame == 'lab':
                d = [float(r['D_asymptotic_same_frame']) for r in hist
                     if (r['system_id'], r['frame'], r['source']) == (sid,frame,'R5b')
                     and r['D_asymptotic_same_frame']]
                if d:
                    axes[j,1].axhline(np.mean(d), color=COLORS[i], linestyle=':', linewidth=1)
        axes[j,0].set(xscale='log', yscale='log', ylabel=f'{frame} τs (τ)',
                      xlabel='q⁻² (σ²)')
        axes[j,1].set(xscale='log', yscale='log', ylabel=f'{frame} Dapp (σ²/τ)', xlabel='q Rg')
    axes[0,0].legend(frameon=False)
    return fig


def gaussian_residuals():
    data = rows('gaussian_summary')
    systems = (f'{CENTRAL}_EE08_EA04', f'{CENTRAL}_EE08_EA10', f'{CENTRAL}_EE12_EA04')
    fig, axes = plt.subplots(4, 3, figsize=(12, 9), squeeze=False)
    subset = grouped((r for r in data if r['system_id'] in systems and r['source'] == 'R5b'),
                     'system_id', 'frame', 'q', 'metric')
    for j, frame in enumerate(('lab', 'com_subtracted')):
        for i, sid in enumerate(systems):
            curve_ax, ax = axes[2*j,i], axes[2*j+1,i]
            for k,q in enumerate(('0.333', '0.68', '1.0')):
                line(ax, subset[sid,frame,q,'difference'], 'time', 'mean',
                     color=COLORS[k], label=f'q={q}')
                line(curve_ax, subset[sid,frame,q,'Fs'], 'time', 'mean', color=COLORS[k])
                line(curve_ax, subset[sid,frame,q,'gaussian'], 'time', 'mean',
                     color=COLORS[k], linestyle=':')
            curve_ax.set(xscale='log', ylabel='Fs (dotted: Gaussian)',
                         title=f'{sid.split("RP080_")[1]} · {frame}')
            ax.axhline(0, color='.55', lw=.7)
            ax.set(xscale='log', xlabel='Time (τ)', ylabel='Measured Fs − Gaussian Fs')
    axes[1,0].legend(frameon=False)
    return fig


def rheology_transport():
    data = rows('scaling_summary')
    metrics = ('eta_star_bond', 'eta_inter_partner', 'D_tau_bond_over_rg2',
               'D_eta_Rg_over_kBT', 'eta_ratio', 'D_ratio')
    labels = ('η / (nstar kBT τbond)', 'η / (ninter kBT τpartner)', 'D τbond / Rg²',
              'D η Rg / kBT', 'η / ηcontrol', 'D / Dcontrol')
    names = ('Ea', 'Ee', 'density', 'arm_length', 'functionality')
    slots = {name: series(name) for name in names}
    fig, axes = plt.subplots(2, 3, figsize=(13, 7), squeeze=False)
    for ax, metric, label in zip(axes.flat, metrics, labels):
        available = {r['system_id']: r for r in data if r['metric'] == metric and r['mean']}
        for i, name in enumerate(names):
            n = len(slots[name])
            for j,(x,sid) in enumerate(slots[name]):
                if sid not in available:
                    continue
                row = available[sid]
                filled = row['eta_status'] == 'direct' if metric.startswith('eta') else True
                ax.errorbar(i+.45*(j-(n-1)/2)/max(n-1,1), value(row,'mean'),
                            yerr=value(row,'sd') if row['sd'] else None, fmt='o',
                            color=COLORS[i], markerfacecolor=COLORS[i] if filled else 'none')
        ax.set(xticks=range(len(names)), xticklabels=names, ylabel=label, yscale='log')
        ax.tick_params(axis='x', labelrotation=20)
    return fig


if __name__ == '__main__':
    plt.rcParams.update({'font.size': 9, 'figure.dpi': 160, 'axes.spines.top': False,
                         'axes.spines.right': False})
    figure = globals()[HERE.stem]()
    figure.tight_layout()
    for extension in OUTPUT_FORMATS:
        figure.savefig(HERE.with_suffix('.'+extension), bbox_inches='tight')

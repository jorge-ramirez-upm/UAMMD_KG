"""Combine published R5/R5b scattering and R4 MSD at matched lags."""
from collections import defaultdict
import math

import numpy as np

from inputs import REPLICAS, index, require
from scaling import aggregate, num, ratio, stats

BANDS = ((100, 1000), (1000, 10000), (10000, 100000), (100000, 900001))
SUBSTANTIAL = .05


def gaussian(q, msd):
    return math.exp(-q*q*msd/6)


def support_match(com, time, origins, stars):
    stride = int(com['com_stride'])
    return (time >= 0 and time % stride == 0 and
            origins == int(com['frames']) - time // stride and stars == int(com['stars']))


def r5_status(times, fs, estimate):
    level = math.exp(-1)
    if fs[0] <= level:
        return 'too_fast', None, times[0]
    if estimate is not None and times[0] <= estimate <= times[-1]:
        return 'resolved', None, None
    if all(y > level for y in fs):
        return 'too_slow', times[-1], None
    return 'uncertain', None, None


def reduce_scattering(source, histories, msd):
    r5 = defaultdict(list)
    for row in source.rows('r5_curves'):
        r5[row['system_id'], row['replica']].append(row)
    states = {}
    for version, label in (('R5', 'r5_tau'), ('R5b', 'r5b_tau')):
        states[version] = index(source.rows(label), 'system_id', 'frame', 'q')
    times, comparisons, audit, history_bands = [], [], [], []
    for key, history in histories.items():
        sid, rep = key
        for version, rows in (('R5', r5[key]), ('R5b', source.rows(f'r5b/{sid}/{rep}'))):
            groups = defaultdict(list)
            for row in rows:
                groups[row['frame'], row['q']].append(row)
            require(groups, f'no {version} correlation curves for {sid}/{rep}')
            for (original_frame, q_label), group in groups.items():
                state = states[version][sid, original_frame, q_label]
                frame = 'com_subtracted' if original_frame == 'relative' else original_frame
                require(frame in ('lab', 'com_subtracted'), f'unknown frame {frame}')
                q = float(q_label)
                meta = dict(system_id=sid, replica=rep, source=version, frame=frame, q=q)
                lag = [int(r['time']) for r in group]
                fs = [float(r['Fs']) for r in group]
                require(all(b > a for a, b in zip(lag, lag[1:])) and all(np.isfinite(fs)),
                        f'invalid {version} lags or correlations for {meta}')
                if version == 'R5':
                    published = num(state[rep])
                    status, lower, upper = r5_status(lag, fs, published)
                    group_status = 'resolved' if int(state['histories_crossed']) == 3 else 'unresolved'
                else:
                    published = num(state[f'{rep}_crossing'])
                    status = dict(item.split(':') for item in state['history_status'].split(','))[rep]
                    lower = lag[-1] if status == 'too_slow' else None
                    upper = next(t for t in lag if t > 0) if status == 'too_fast' else None
                    group_status = state['status']
                tau = published if status == 'resolved' else None
                qualified = tau is not None and group_status == 'resolved'
                dapp = 1/(q*q*tau) if qualified else None
                d = history['D'] if frame == 'lab' else None
                times.append(dict(**meta, status=status, group_status=group_status, tau=tau,
                                  published_history_tau=published, lower_bound=lower, upper_bound=upper,
                                  published_group_lower_bound=num(state.get('lower_bound')),
                                  published_group_upper_bound=num(state.get('upper_bound')),
                                  qualified=int(qualified), qRg=q*history['rg'], inverse_q2=q**-2,
                                  inverse_q=1/q, wavelength=2*math.pi/q, D_app=dapp,
                                  D_asymptotic_same_frame=d,
                                  D_app_over_D=ratio(dapp, d),
                                  tau_over_tau_bond=ratio(tau, history['tau_bond']) if qualified else None,
                                  tau_over_tau_partner=ratio(tau, history['tau_partner']) if qualified else None))
                matched = missing = 0
                residuals = defaultdict(list)
                for t, y, row in zip(lag, fs, group):
                    counts = int(row['origins']), int(row['stars'])
                    require(support_match(source.com[key], t, *counts),
                            f'{version} sampling counts differ for {meta} at {t}')
                    if (key, t) not in msd:
                        missing += 1
                        continue
                    values, r4_counts = msd[key, t]
                    require(counts == r4_counts, f'R4 origin/star counts differ for {meta} at {t}')
                    g = gaussian(q, values[frame])
                    difference = y-g
                    comparisons.append(dict(**meta, time=t, origins=counts[0], stars=counts[1],
                                            Fs=y, gaussian=g, difference=difference,
                                            sampling='exact_shared_saved_lag'))
                    matched += 1
                    for start, end in BANDS:
                        if start <= t < end:
                            residuals[start, end].append(difference)
                            break
                for (start, end), values in residuals.items():
                    history_bands.append(dict(**meta, start=start, end_exclusive=end, lags=len(values),
                                             bias=float(np.mean(values)),
                                             rms=float(np.sqrt(np.mean(np.square(values)))),
                                             max_abs=float(np.max(np.abs(values)))))
                audit.append(dict(**meta, published_lags=len(lag), matched_lags=matched,
                                  no_shared_msd_lag=missing, first_scattering_lag=lag[0],
                                  last_scattering_lag=lag[-1], com_origin_step=source.com[key]['origin_step'],
                                  com_sha256=source.com[key]['com_sha256']))
    key_columns = ('system_id', 'source', 'frame', 'q')
    # A primary system estimate requires all three resolved histories.
    by_group = defaultdict(list)
    for row in times:
        by_group[tuple(row[k] for k in key_columns)].append(row)
    for group in by_group.values():
        require({r['replica'] for r in group} == set(REPLICAS), 'incomplete scattering replica group')
        if not all(r['qualified'] for r in group):
            for r in group:
                r['qualified'] = 0
                for col in ('D_app', 'D_app_over_D', 'tau_over_tau_bond', 'tau_over_tau_partner'):
                    r[col] = None
    qsummary = list(aggregate((dict(r, tau=r['tau'] if r['qualified'] else None) for r in times),
                              key_columns, ('tau', 'D_app', 'D_app_over_D',
                                            'tau_over_tau_bond', 'tau_over_tau_partner', 'qRg')))
    curve_summary = list(aggregate(comparisons, (*key_columns, 'time'), ('Fs', 'gaussian', 'difference')))
    ranges = []
    for row in curve_summary:
        if row['metric'] != 'difference' or row['n'] < 3:
            continue
        if abs(row['mean']) >= SUBSTANTIAL and (row['ci_low'] > 0 or row['ci_high'] < 0):
            ranges.append(row)
    band_summary = list(aggregate(history_bands, (*key_columns, 'start', 'end_exclusive'),
                                  ('bias', 'rms', 'max_abs')))
    return dict(scattering_histories=times, scattering_summary=qsummary, gaussian_curves=comparisons,
                gaussian_summary=curve_summary, gaussian_sampling=audit,
                gaussian_band_histories=history_bands, gaussian_bands=band_summary,
                gaussian_substantial_lags=ranges)

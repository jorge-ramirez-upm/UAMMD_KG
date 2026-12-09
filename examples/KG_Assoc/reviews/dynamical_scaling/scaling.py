"""Numerical conventions and matched-history rheology and transport reductions."""
from collections import defaultdict
import math

import numpy as np
from scipy.optimize import minimize_scalar

from inputs import BASE, REPLICAS, index, require, series_for

CLOCKS = ('tau_bond', 'tau_partner', 'tau_free', 'tau_edge')
WINDOWS = {'primary': (256, 4096), 'early': (128, 2048), 'late': (512, 8192),
           'wide_shift': (32, 512)}
MIN_PAIRS = 100
SHIFT_BOUNDS = (.25, 512)
LOG_POINTS = 100
# Two-sided 95% Student critical values for n=2 and n=3 histories.
T95 = {2: 12.7062047364, 3: 4.30265272975}


def num(value):
    if value in ('', None):
        return None
    result = float(value)
    return result if math.isfinite(result) else None


def ratio(a, b):
    return a / b if a is not None and b is not None and b > 0 else None


def stats(values):
    values = np.asarray([v for v in values if v is not None], dtype=float)
    n = len(values)
    mean = float(values.mean()) if n else None
    sd = float(values.std(ddof=1)) if n > 1 else None
    margin = T95[n] * sd / math.sqrt(n) if sd is not None else None
    return dict(n=n, mean=mean, sd=sd, ci_low=mean-margin if margin is not None else None,
                ci_high=mean+margin if margin is not None else None)


def aggregate(rows, keys, metrics):
    grouped = defaultdict(list)
    for row in rows:
        grouped[tuple(row[k] for k in keys)].append(row)
    for key, group in grouped.items():
        for metric in metrics:
            yield dict(zip(keys, key), metric=metric, **stats([r[metric] for r in group]))


def interpolate_log_time(times, values, query):
    """Interpolate signed ordinates within the positive-time support."""
    times = np.asarray(times)
    query = np.asarray(query)
    if np.any(query < times[0] * (1 - 1e-12)) or np.any(query > times[-1] * (1 + 1e-12)):
        raise ValueError('query outside measured lag support')
    return np.interp(np.log(query), np.log(times), values)


def threshold(times, y, start=102.4, level=.01):
    """R3 first downward crossing of an absolute stress modulus."""
    for a, b, ya, yb in zip(times[:-1], times[1:], y[:-1], y[1:]):
        if a >= start and ya >= level > yb:
            return float(a + (b-a) * (ya-level) / (ya-yb))
    return None


def collapse(reference, target, window, shift=None, *, optimize=False, vertical=False):
    """Equal log-time weighting and a shared, fixed reference-time window."""
    rt, ry = reference
    tt, ty = target
    lo, hi = window
    if not (rt[0] <= lo < hi <= rt[-1]):
        return {'status': 'reference_window_unavailable'}
    x = np.geomspace(lo, hi, LOG_POINTS)
    ref = interpolate_log_time(rt, ry, x)
    scale = np.linalg.norm(ref)
    if not scale:
        return {'status': 'zero_reference_scale'}
    low = max(SHIFT_BOUNDS[0], tt[0] / lo)
    high = min(SHIFT_BOUNDS[1], tt[-1] / hi)

    def evaluate(a):
        y = interpolate_log_time(tt, ty, x * a)
        power = np.dot(y, y)
        b = float(np.clip(np.dot(ref, y) / power, .1, 10)) if vertical and power else 1.
        residual = (b*y - ref)
        return float(np.linalg.norm(residual) / scale), b, float(np.mean(y < 0))

    if optimize:
        if low >= high:
            return {'status': 'no_feasible_shift'}
        grid = np.linspace(math.log(low), math.log(high), 181)
        best = min(range(len(grid)), key=lambda i: evaluate(math.exp(grid[i]))[0])
        left, right = grid[max(0, best-1)], grid[min(len(grid)-1, best+1)]
        opt = minimize_scalar(lambda loga: evaluate(math.exp(loga))[0],
                              bounds=(left, right), method='bounded', options={'xatol': 1e-8})
        shift = min([math.exp(opt.x), math.exp(grid[best])], key=lambda a: evaluate(a)[0])
    elif shift is None:
        return {'status': 'unresolved_clock'}
    elif shift <= 0 or shift*lo < tt[0] or shift*hi > tt[-1]:
        return {'status': 'outside_measured_window', 'shift': shift}
    score, amplitude, negative = evaluate(shift)
    return dict(status='scored', shift=shift, vertical_factor=amplitude, nrmse=score,
                rms=score * float(scale) / math.sqrt(LOG_POINTS), negative_fraction=negative,
                reference_negative_fraction=float(np.mean(ref < 0)), target_start=shift*lo,
                target_end=shift*hi, feasible_min=low, feasible_max=high,
                reference_native_bins=int(np.count_nonzero((rt >= lo) & (rt <= hi))),
                target_native_bins=int(np.count_nonzero((tt >= shift*lo) & (tt <= shift*hi))),
                bound_hit=int(optimize and min(abs(math.log(shift / low)),
                                               abs(math.log(shift / high))) < .01))


def load_stress(source, label):
    result = {}
    for sid in source.systems:
        rows = source.rows(f'{label}/{sid}')
        times = np.array([float(r['time']) for r in rows])
        pairs = np.array([int(r['n_pairs']) for r in rows])
        require(len(times) == 195 and times[0] == 0 and np.all(np.diff(times) > 0) and
                np.all(pairs > 0), f'invalid stress grid: {sid}')
        for rep in REPLICAS:
            values = np.array([float(r[rep]) for r in rows])
            require(np.isfinite(values).all(), f'nonfinite rheology: {sid}/{rep}')
            result[sid, rep] = (times, values, pairs)
    return result


def at_time(curve, exact):
    times, values, _ = curve
    hits = np.where(np.isclose(times, exact, rtol=0, atol=1e-8))[0]
    require(len(hits) == 1, f'published cutoff missing on cumulative grid: {exact}')
    return float(values[hits[0]])


def normalized(history, eta, prefix):
    for clock in ('bond', 'partner'):
        time = history[f'tau_{clock}']
        for basis in ('star', 'inter'):
            density = history[f'n_{basis}']
            denominator = density * history['kBT'] * time if time is not None else None
            history[f'{prefix}_{basis}_{clock}'] = ratio(eta, denominator)


def histories(source, stress, cumulative):
    tables = {}
    for group in ('size', 'free', 'edge', 'static', 'wrap'):
        tables[group] = index(source.rows(group), 'system', 'replica')
    for group in ('bond', 'partner', 'network', 'diffusion_quality'):
        tables[group] = index(source.rows(group), 'system_id', 'replica')
    diff = index(source.rows('diffusion'), 'system_id')
    visc = index(source.rows('viscosity'), 'system_id')
    fits = index((r for r in source.rows('r2_fits') if r['variant'] == 'primary'),
                 'system_id', 'history')
    overlap = index(source.rows('overlap'), 'system')
    nulls = index((r for r in source.rows('nulls') if r['metric'] == 'clustering'),
                  'system', 'replica', 'group')
    result = {}
    for key, manifest in source.histories.items():
        sid, rep = key
        system = source.systems[sid]
        control = source.refs[key]
        ref_sid, ref_rep = control['system_id'], control['replica']
        is_associated = sid in source.assoc
        kinetic = {clock: tables[table].get(key, {}) for clock, table in
                   zip(CLOCKS, ('bond', 'partner', 'free', 'edge'))}
        clocks = {clock: num(kinetic[clock].get(field)) for clock, field in
                  zip(CLOCKS, ('lifetime_1e', 'renormalized_1e', 'free_1e', 'edge_1e'))}
        size = tables['size'][key]
        eta = visc[sid]
        control_eta = visc[ref_sid]
        d = num(diff[sid][f'D_{rep}']) if diff[sid]['diffusive_window'] == 'resolved' else None
        ref_d = (num(diff[ref_sid][f'D_{ref_rep}'])
                 if diff[ref_sid]['diffusive_window'] == 'resolved' else None)
        fits_row = fits.get(key, {})
        cutoff = float(eta['cutoff'])
        common = min(cutoff, float(control_eta['cutoff']))
        eta_num = at_time(cumulative[key], cutoff)
        eta_fit = num(eta[rep])
        eta_ref = num(control_eta[ref_rep])
        excess = eta_fit - eta_ref if eta_fit is not None and eta_ref is not None else None
        eta_common = at_time(cumulative[key], common)
        control_common = at_time(cumulative[ref_sid, ref_rep], common)
        vol = math.prod(float(size[f'box_{axis}']) for axis in 'xyz')
        bonds = tables['network'].get(key, {})
        static = tables['static'].get(key, {})
        own_shift = threshold(*stress[key][:2])
        qualification = 'direct' if eta['method'] == 'direct' else 'tail_sensitive'
        if eta_fit is None:
            qualification = 'unresolved'
        primary = qualification == 'direct' and d is not None
        r = dict(system_id=sid, replica=rep, geometry=system['geometry'],
                 e1_family=manifest['e1_family'], history_sha256=manifest['history_sha256'],
                 receipt_sha256=manifest['receipt_sha256'],
                 preparation_qualification=manifest['scientific_qualification'],
                 n40_slow_modes=int(system['arm_length'] == '40'), category=system['category'],
                 Ea=num(system['Ea']), Ee=num(system['Ee']), density=float(system['polymer_density']),
                 N=int(system['arm_length']), f=int(system['functionality']),
                 reference_system=ref_sid, reference_replica=ref_rep, kBT=float(system['temperature']),
                 **clocks, stress_threshold=own_shift,
                 bond_censored=num(kinetic['tau_bond'].get('right_censored')),
                 partner_censored=num(kinetic['tau_partner'].get('right_censored')),
                 free_censored=num(kinetic['tau_free'].get('censored')),
                 edge_censored=(float(kinetic['tau_edge']['edge_births']) -
                                float(kinetic['tau_edge']['edge_deaths'])) if is_associated else None,
                 n_star=float(size['stars'])/vol,
                 n_inter=float(bonds['inter'])/vol if is_associated else 0.,
                 box_volume=vol, rg2=float(size['rg2']), rg=math.sqrt(float(size['rg2'])),
                 dilute_qualification=overlap.get(sid, {}).get('dilute_status', 'unavailable'),
                 dilute_rg0=num(overlap.get(sid, {}).get('dilute_rg0')),
                 dilute_overlap=num(overlap.get(sid, {}).get('dilute_overlap_ratio')),
                 total_conversion=num(bonds.get('occupied_fraction')),
                 simple_degree=ratio(2*float(static['simple_edges']),float(size['stars']))
                 if is_associated else 0.,
                 core_fraction=num(static.get('core_fraction')),
                 simple_cycle_rank_per_star=ratio(float(static['simple_cycle_rank']),float(size['stars']))
                 if is_associated else 0.,
                 multi_cycle_rank_per_star=ratio(float(static['multi_cycle_rank']),float(size['stars']))
                 if is_associated else 0.,
                 excess_clustering=(float(nulls[sid, rep, 'observed']['value']) -
                                    float(nulls[sid, rep, 'B']['value'])) if is_associated else None,
                 wrap_any=num(tables['wrap'].get(key, {}).get('wrap_any')),
                 D=d, D_reference=ref_d, D_ratio=ratio(d, ref_d),
                 D_status=diff[sid]['diffusive_window'],
                 D_fit_start=num(diff[sid]['fit_start']), D_fit_end=num(diff[sid]['fit_end']),
                 D_window_alpha=num(tables['diffusion_quality'][key]['late_fit_alpha']),
                 eta=eta_fit, eta_system_published=num(eta['eta']), eta_reference=eta_ref,
                 eta_excess=excess, eta_ratio=ratio(eta_fit, eta_ref), eta_numerical=eta_num,
                 eta_cutoff=cutoff, common_cutoff=common, eta_at_common_cutoff=eta_common,
                 reference_eta_at_common_cutoff=control_common,
                 eta_excess_at_common_cutoff=eta_common-control_common,
                 eta_fit_tail=num(fits_row.get('tail')) if eta['method'] != 'direct' else 0.,
                 eta_fit_cutoff=num(fits_row.get('cutoff')), eta_fit_tau=num(fits_row.get('tau')),
                 eta_tail_fraction_system=num(eta['tail_fraction']),
                 eta_sensitivity_low_system=num(eta['sensitivity_low']),
                 eta_sensitivity_high_system=num(eta['sensitivity_high']),
                 eta_method=eta['method'], eta_status=qualification,
                 eta_reliability=eta['reliability'], eta_reason=eta['reason'],
                 eta_qualification=eta['qualification'], primary_joint=int(primary),
                 D_eta_Rg_over_kBT=d*eta_fit*math.sqrt(float(size['rg2']))/float(system['temperature'])
                 if d is not None and eta_fit is not None else None)
        for clock in ('bond', 'partner'):
            r[f'D_tau_{clock}_over_rg2'] = (d*r[f'tau_{clock}']/r['rg2']
                                          if d is not None and r[f'tau_{clock}'] is not None else None)
        for prefix, value in (('eta', eta_fit), ('eta_numerical', eta_num),
                              ('eta_fit_tail', r['eta_fit_tail']), ('eta_excess', excess),
                              ('eta_excess_at_common_cutoff', eta_common-control_common)):
            normalized(r, value, prefix)
        result[key] = r
    return result


def stress_outputs(source, records, stress):
    curves, shifts = [], []
    baseline = index((r for r in records.values() if r['system_id'] == BASE), 'e1_family')
    by_key = {}
    for key, r in records.items():
        if key[0] not in source.assoc:
            continue
        times, g, pairs = stress[key]
        rt, rg, rp = stress[r['reference_system'], r['reference_replica']]
        require(np.array_equal(times, rt), f'incompatible stress lag grids: {key}')
        delta = g-rg
        by_key[key] = times, g, delta, pairs, rp
        for t, y, control, d, n, nr in zip(times, g, rg, delta, pairs, rp):
            curves.append(dict(system_id=key[0], replica=key[1], time=t, G=y,
                               G_reference=control, delta_G=d, n_pairs=n, reference_n_pairs=nr,
                               **{f't_over_{clock}': ratio(t, r[clock]) for clock in CLOCKS}))

    def eligible(key, field):
        times, g, delta, pairs, ref_pairs = by_key[key]
        if field == 'delta_G':
            pairs = np.minimum(pairs, ref_pairs)
        good = (times > 0) & (pairs >= MIN_PAIRS)
        return times[good], (g if field == 'G' else delta)[good]

    for key, r in records.items():
        if key[0] == BASE or 'Ea' not in series_for(source.systems[key[0]]):
            continue
        base = baseline[r['e1_family']]
        base_key = (BASE, base['replica'])
        for field in ('G', 'delta_G'):
            reference, target = eligible(base_key, field), eligible(key, field)
            for name, window in WINDOWS.items():
                options = {'physical_time': (1., False, False),
                           'horizontal_fit': (None, True, False),
                           'horizontal_vertical_fit': (None, True, True)}
                options.update({clock: (ratio(r[clock], base[clock]), False, False)
                                for clock in CLOCKS})
                for method, (shift, opt, vertical) in options.items():
                    shifts.append(dict(system_id=key[0], replica=key[1], Ea=r['Ea'],
                                       e1_family=r['e1_family'], reference_replica=base['replica'],
                                       observable=field, window=name, start=window[0], end=window[1],
                                       method=method, **collapse(reference, target, window, shift,
                                                                 optimize=opt, vertical=vertical)))
    return curves, shifts


def msd_frames(row):
    lab = float(row['msd'])
    collective = float(row['collective_msd'])
    require(0 <= collective <= lab + 1e-10*max(1, lab),
            'global mean displacement magnitude exceeds lab MSD')
    return {'lab': lab, 'com_subtracted': max(0., lab-collective)}


def transport(source, records):
    result, indexed = [], {}
    for row in source.rows('msd'):
        key = (row['system_id'], row['replica'])
        r = records[key]
        time = int(row['time'])
        require(time > 0 and (key, time) not in indexed, f'invalid MSD lag: {key}/{time}')
        frames = msd_frames(row)
        counts = int(row['origins']), int(row['stars'])
        indexed[key, time] = frames, counts
        for frame, msd in frames.items():
            result.append(dict(system_id=key[0], replica=key[1], time=time, frame=frame,
                               origins=counts[0], stars=counts[1], msd=msd,
                               mobility=msd/(6*time), msd_over_rg2=msd/r['rg2'],
                               t_over_tau_bond=ratio(time, r['tau_bond']),
                               t_over_tau_partner=ratio(time, r['tau_partner'])))
    return result, indexed

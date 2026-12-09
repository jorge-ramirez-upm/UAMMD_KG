"""Publish an R10 synthesis from existing analysis CSVs."""
import argparse
from collections import defaultdict
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import traceback

import matplotlib
import numpy as np
import scipy

from inputs import BASE, HERE, OUT, REPO, Sources, digest, series_for
from scaling import (CLOCKS, LOG_POINTS, MIN_PAIRS, SHIFT_BOUNDS, WINDOWS, aggregate,
                     histories, load_stress, stats, stress_outputs, transport)
from scattering import BANDS, SUBSTANTIAL, reduce_scattering


def write_csv(path, rows):
    fields = list(dict.fromkeys(k for row in rows for k in row))
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        if fields:
            writer.writeheader()
            writer.writerows(rows)


def scientific_tables(source):
    r1 = load_stress(source, 'G')
    records = histories(source, r1, load_stress(source, 'eta'))
    rows = list(records.values())
    series = [dict(system_id=sid, series=key, value=value)
              for sid, row in source.systems.items() for key, value in series_for(row).items()]
    clocks = (*CLOCKS, 'stress_threshold')
    stress, shifts = stress_outputs(source, records, r1)
    signal = []
    for row in aggregate(stress, ('system_id', 'time'), ('G', 'G_reference', 'delta_G')):
        sid, t = row['system_id'], row['time']
        curve, _, support = r1[sid, 'r001']
        i = int(np.searchsorted(curve, t))
        signal.append(dict(**row, n_pairs=int(support[i]),
                           ci_excludes_zero=int(row['ci_low'] > 0 or row['ci_high'] < 0)))
    shift_metrics = ('nrmse', 'shift', 'vertical_factor', 'rms', 'bound_hit')
    shift_summary = list(aggregate((dict(r, **{m: r.get(m) for m in shift_metrics})
                                    for r in shifts),
                                   ('system_id', 'Ea', 'observable', 'window', 'method'),
                                   shift_metrics))
    mobility, msd_index = transport(source, records)
    metrics = ('rg2', 'rg', 'n_star', 'n_inter', 'D', 'D_ratio', 'eta', 'eta_ratio',
               'eta_numerical', 'eta_fit_tail', 'eta_excess', 'eta_excess_at_common_cutoff',
               'D_eta_Rg_over_kBT', 'total_conversion', 'simple_degree', 'core_fraction',
               'simple_cycle_rank_per_star', 'multi_cycle_rank_per_star',
               'excess_clustering', 'wrap_any')
    metrics += tuple(k for k in rows[0] if k.startswith(('D_tau_', 'eta_star_', 'eta_inter_',
                                                       'eta_numerical_star_', 'eta_numerical_inter_',
                                                       'eta_excess_star_', 'eta_excess_inter_',
                                                       'eta_fit_tail_star_', 'eta_fit_tail_inter_',
                                                       'eta_excess_at_common_cutoff_star_',
                                                       'eta_excess_at_common_cutoff_inter_')))
    qualifications = [dict(system_id=r['system_id'], replica=r['replica'],
                          **{k: r[k] for k in ('D_status', 'eta_status', 'eta_reliability',
                                                'eta_reason', 'eta_qualification', 'n40_slow_modes',
                                                'preparation_qualification', 'dilute_qualification',
                                                'primary_joint')},
                          **{f'{k}_status': 'resolved' if r[k] is not None else
                             ('not_applicable' if r['category'] == 'nonassociating' and
                              k != 'stress_threshold' else 'unresolved') for k in clocks})
                      for r in rows]
    ref_memory = [r for r in source.rows('memory')
                  if r['partner'] == 'all' and r['window'] == 'primary']
    states = defaultdict(list)
    for r in rows:
        states[r['system_id']].append(r)
    state_context = []
    for r in ref_memory:
        group = states[r['system']]
        context = {}
        for field in ('D_tau_bond_over_rg2', 'D_tau_partner_over_rg2', 'eta_star_bond',
                      'stress_threshold', 'total_conversion', 'simple_degree', 'core_fraction',
                      'simple_cycle_rank_per_star', 'excess_clustering', 'dilute_overlap'):
            context[field] = stats([h[field] for h in group])['mean']
        state_context.append(dict(**r, **context, eta_status=group[0]['eta_status'],
                                  D_status=group[0]['D_status'],
                                  dilute_overlap_qualification=group[0]['dilute_qualification']))
    return dict(histories=rows, controlled_series=series,
                clocks_summary=list(aggregate(rows, ('system_id',), clocks)),
                stress_curves=stress, stress_signal=signal, collapse_histories=shifts,
                collapse_summary=shift_summary, msd_histories=mobility,
                mobility_summary=list(aggregate(mobility, ('system_id', 'frame', 'time'),
                                                ('msd', 'mobility', 'msd_over_rg2'))),
                scaling_summary=list(aggregate(rows, ('system_id', 'eta_status', 'D_status'), metrics)),
                qualifications=qualifications, ref_overlap=source.rows('overlap'),
                ref_memory=ref_memory, memory_structure_context=state_context,
                r2_terminal_sensitivity=source.rows('tail_sensitivity'),
                **reduce_scattering(source, records, msd_index))


def fmt(value):
    return 'unavailable' if value is None else format(value, '.3g')


def write_report(path, data):
    by_system = defaultdict(list)
    for row in data['histories']:
        by_system[row['system_id']].append(row)
    ea_series = sorted((r['value'], r['system_id']) for r in data['controlled_series']
                       if r['series'] == 'Ea')
    report = [
        '# R10 dynamical scaling', '',
        'The central activation series at Ee=8 changes the kinetic barrier at fixed geometry '
        'and nominal association energetics. R10 uses existing derived results from 69 histories.', '',
        '## R10a Stress relaxation', '',
        'The table reports mean signed-shape normalized RMS residuals across the three E1 pairs '
        'on the fixed 256–4,096 τ Ea4 window. Lower values indicate closer shape agreement. '
        'Incomplete entries lack full support for one or more pairs.', '',
        '| Ea | Physical time | Bond 1/e | Partner 1/e | Free 1/e | Edge 1/e | Horizontal fit | Combined fit |',
        '|---:|---:|---:|---:|---:|---:|---:|---:|',
    ]
    shifts = [r for r in data['collapse_summary'] if r['observable'] == 'G' and r['metric'] == 'nrmse']
    notes = []
    for ea, sid in ea_series:
        if sid == BASE:
            continue
        scores = {r['method']: r for r in shifts if r['system_id'] == sid and r['window'] == 'primary'}
        methods = ('physical_time', *CLOCKS, 'horizontal_fit', 'horizontal_vertical_fit')
        cells = [fmt(scores[k]['mean']) if scores[k]['n'] == 3 else 'incomplete' for k in methods]
        report.append('| ' + ' | '.join([fmt(ea), *cells]) + ' |')
        windows = [r for r in shifts if r['system_id'] == sid and r['method'] == 'horizontal_fit'
                   and r['n'] == 3]
        notes.append(f'- Ea={ea:g} optimized horizontal scores by window are ' +
                     ', '.join(f'{r["window"]} {fmt(r["mean"])}' for r in windows) + '.')
    report += ['', *notes, '',
               'The shift table also retains ΔG scores, native bin counts, amplitude changes '
               'and bound hits. ΔG is a matched-control diagnostic. The R3 threshold uses '
               'absolute G=0.01 and is amplitude-sensitive. The signal table tracks signed '
               'moduli, pair support and whether the nominal history interval excludes zero. '
               'Low-support or unresolved terminal points carry little weight in physical interpretation.',
               '', '## R10b Transport and R10d Rheology–diffusion', '',
               '| Ea | Bond 1/e | Partner 1/e | Lab D | Lab M(100,000 τ)/(6t) | η/ηref | η/(nstar kBT τbond) |',
               '|---:|---:|---:|---:|---:|---:|---:|']
    late = {r['system_id']: r['mean'] for r in data['mobility_summary']
            if r['time'] == 100000 and r['frame'] == 'lab' and r['metric'] == 'mobility'}
    for ea, sid in ea_series:
        group = by_system[sid]
        vals = [fmt(stats([r[k] for r in group])['mean'])
                for k in ('tau_bond', 'tau_partner', 'D', 'eta_ratio', 'eta_star_bond')]
        if group[0]['eta_status'] != 'direct':
            vals[-2:] = [x + ' (tail-sensitive)' for x in vals[-2:]]
        report.append('| ' + ' | '.join([fmt(ea), *vals[:3], fmt(late.get(sid)), *vals[3:]]) + ' |')
    d_bad = [s for s, group in by_system.items() if any(r['D'] is None for r in group)]
    eta_bad = [s for s, group in by_system.items() if group[0]['eta_status'] != 'direct']
    matches = sum(r['matched_lags'] for r in data['gaussian_sampling'])
    unmatched = sum(r['no_shared_msd_lag'] for r in data['gaussian_sampling'])
    report += [
        '', 'Unresolved asymptotic D: ' + (', '.join(d_bad) or 'none') + '.',
        'Tail-sensitive or unresolved viscosity: ' + (', '.join(eta_bad) or 'none') + '.',
        'The primary joint comparison uses direct viscosities and resolved laboratory D. '
        'The finite-window viscosity and matched excess are published separately from fitted '
        'tails. Global COM subtraction removes the mean displacement of all stars. '
        'Intermolecular bond density counts each bond once. The normalizations do not measure '
        'mechanically active strand density or continuum drag.', '',
        '## R10c Scattering', '',
        f'R5/R5b and R4 share {matches:,} history–frame–q–lag comparisons on identical support. '
        f'{unmatched:,} scattering records lack a retained MSD lag. '
        'The Gaussian comparison omits those lags without extrapolation.', '',
    ]
    center = {sid for _, sid in ea_series}
    for frame in ('lab', 'com_subtracted'):
        selected = [r for r in data['gaussian_substantial_lags']
                    if r['system_id'] in center and r['source'] == 'R5b' and r['frame'] == frame]
        if selected:
            peak = max(selected, key=lambda r: abs(r['mean']))
            q_range = (min(r['q'] for r in selected), max(r['q'] for r in selected))
            t_range = (min(r['time'] for r in selected), max(r['time'] for r in selected))
            report.append(f'- Central R5b {frame}: {len(selected)} state–q–lag points meet the '
                          f'descriptive residual screen, spanning q={q_range[0]:g}–{q_range[1]:g} '
                          f'and t={t_range[0]:g}–{t_range[1]:g} τ. The largest screened residual '
                          f'is {peak["mean"]:.3g} at q={peak["q"]:g} and t={peak["time"]:g} τ '
                          f'for {peak["system_id"]}.')
        else:
            report.append(f'- No central R5b {frame} point meets the descriptive residual screen.')
    report += [
        '', 'The screen requires |mean residual| ≥0.05 and a nominal pointwise history '
        'interval excluding zero. Lags and q are correlated, and this screen has no '
        'multiple-comparison interpretation. Residuals can reflect directional anisotropy '
        'or higher displacement moments. D_app characterizes scattering at a given q.', '',
        '## Structure and limitations', '',
    ]
    for metric, label in (('simple_degree', 'mean degree'), ('core_fraction', '2-core fraction'),
                          ('excess_clustering', 'clustering excess over Null B'),
                          ('total_conversion', 'total sticker conversion')):
        means = [stats([r[metric] for r in by_system[sid]])['mean'] for sid in center]
        report.append(f'- Across the central Ea series, {label} spans {min(means):.4g}–{max(means):.4g}.')
    report += ['', '| Controlled series | Variable range | Largest/smallest resolved D | '
                  'Largest/smallest direct η |',
               '|---|---:|---:|---:|']
    for name in ('Ea', 'Ee', 'density', 'arm_length', 'functionality'):
        selected = sorted((r['value'], r['system_id']) for r in data['controlled_series']
                          if r['series'] == name)
        ds, etas = [], []
        for value, sid in selected:
            group = by_system[sid]
            if all(r['D'] is not None for r in group):
                ds.append(stats([r['D'] for r in group])['mean'])
            if all(r['eta_status'] == 'direct' for r in group):
                etas.append(stats([r['eta'] for r in group])['mean'])
        dr = fmt(max(ds)/min(ds)) if len(ds) > 1 else 'unavailable'
        er = fmt(max(etas)/min(etas)) if len(etas) > 1 else 'unavailable'
        report.append(f'| {name} | {selected[0][0]:g}–{selected[-1][0]:g} | '
                      f'{dr} ({len(ds)} states) | {er} ({len(etas)} states) |')
    report += [
        '', 'The controlled series table identifies the Ea, Ee, density, arm-length and functionality '
        'comparisons. The R8c memory predictions use dilute-reference dynamics and do not measure '
        'conformations of free arms inside the network. The reference tables retain coverage '
        'and dilution qualifications. R9 wrapping describes these finite boxes. Persistent slow '
        'modes, provisional N40 equilibration and dilution, and the Ea10/EE12 terminal-tail '
        'sensitivity limit interpretation.', '',
        'Intervals use independent histories with n shown. Ratios use the original E1 match. '
        'States within a geometry share controls, so uncertainties across their ratios are '
        'correlated. The same applies to the shared Ea4 stress baseline. No scaling exponent '
        'is fitted.', '',
    ]
    path.write_text('\n'.join(report))


def write_figures(target, log):
    names = {
        'R10a_stress': ('superposition', 'collapse_scores'),
        'R10b_transport': ('msd_scaling', 'mobility_series'),
        'R10c_scattering': ('length_scales', 'gaussian_residuals'),
        'R10d_rheology_diffusion': ('rheology_transport',),
    }
    template = (HERE/'figure.py').read_text()
    for folder, titles in names.items():
        dest = target/'figures'/folder
        dest.mkdir(parents=True)
        for title in titles:
            path = dest/f'{title}.py'
            path.write_text(template)
            subprocess.run([sys.executable, str(path)], cwd=dest, stdout=log,
                           stderr=subprocess.STDOUT, check=True)


def status():
    attempts = sorted(OUT.glob('attempt-*'), key=lambda p: p.stat().st_mtime)
    if not attempts:
        print(f'No R10 attempts under {OUT}')
    for path in attempts:
        state = ('complete' if (path/'complete.json').is_file() else
                 'failed' if (path/'failed.json').is_file() else 'incomplete or running')
        print(f'{state}: {path}')


def publish(source):
    OUT.mkdir(parents=True, exist_ok=True)
    target = Path(tempfile.mkdtemp(prefix='attempt-', dir=OUT))
    print(f'R10 writing to {target}', flush=True)
    with (target/'run.log').open('w') as log:
        try:
            print('Reading authenticated derived CSVs and calculating R10 metrics.', file=log, flush=True)
            data = scientific_tables(source)
            tables = target/'tables'
            tables.mkdir()
            for name, rows in data.items():
                write_csv(tables/f'{name}.csv', rows)
            write_report(target/'report.md', data)
            write_figures(target, log)
            code = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=REPO, text=True).strip()
            proof = dict(repo_revision=code, published_at=datetime.now(timezone.utc).isoformat(),
                         versions=dict(python=sys.version.split()[0], numpy=np.__version__,
                                       scipy=scipy.__version__, matplotlib=matplotlib.__version__),
                         configuration=dict(windows=WINDOWS, min_pairs=MIN_PAIRS,
                                            shift_bounds=SHIFT_BOUNDS, log_points=LOG_POINTS,
                                            gaussian_bands=BANDS, substantial_residual=SUBSTANTIAL),
                         input_sha256=source.hashes,
                         source_sha256={p.name: digest(p) for p in sorted(HERE.iterdir())
                                        if p.suffix in ('.py', '.sh')},
                         output_sha256={str(p.relative_to(target)): digest(p)
                                        for p in sorted(target.rglob('*'))
                                        if p.is_file() and p.name != 'run.log'})
            pending = target/'.complete.pending'
            pending.write_text(json.dumps(proof, indent=2, allow_nan=False) + '\n')
            pending.replace(target/'complete.json')
        except Exception as exc:
            traceback.print_exc(file=log)
            (target/'failed.json').write_text(json.dumps({'message': str(exc)}, indent=2) + '\n')
            print(f'R10 failed. Details in {target / "run.log"}', file=sys.stderr)
            return 1
    print(f'R10 complete. Report at {target / "report.md"}')
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--check', action='store_true', help='check dependencies and derived input receipts')
    modes.add_argument('--status', action='store_true', help='list complete and incomplete attempts')
    args = parser.parse_args()
    if args.status:
        status()
        return 0
    source = Sources()
    if args.check:
        print(f'R10 inputs verified: {len(source.systems)} systems and {len(source.histories)} histories.')
        print(f'Canonical output: {OUT}')
        return 0
    return publish(source)


if __name__ == '__main__':
    sys.exit(main())

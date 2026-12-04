"""R8c reference memory from completed free events and independent dilute boxes."""
import argparse
import csv
import hashlib
import itertools
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
DYNAMICS = REPO/'data/analysis/dynamics'
R8A = DYNAMICS/'molecular_conformations_v1'
R8B = DYNAMICS/'dilute_star_reference/analysis/v1/campaign-b2a7b25d4bb40d75-001'
ROOT = R8A/'r8c_reassociation_memory_v1'
MODES = ('arm_vector','extension_squared','bend_cosine')
CAUSES = ('same_sticker','same_partner_star','different_star','intrastar_different_sticker')
GROUPS = ('all', *CAUSES, 'different_partner')
LEVELS = ('O010','O020')
REPLICAS = ('r001','r002','r003')
ARCH = ('F03_N010','F04_N010','F04_N020','F04_N040','F06_N010')
WINDOWS = ('primary','short','full')
CENTRAL = 'F04_N010_RP080'
BASE = 'EE08_EA04'
SERIES = {
    'Ea': [(x,f'{CENTRAL}_EE08_EA{x:02d}') for x in (4,6,8,10)],
    'Ee': [(x,f'{CENTRAL}_EE{x:02d}_EA04') for x in (4,6,8,10,12)],
    'functionality': [(x,f'F{x:02d}_N010_RP080_{BASE}') for x in (3,4,6)],
    'arm_length': [(x,f'F04_N{x:03d}_RP080_{BASE}') for x in (10,20,40)],
}
DRAWS = 4000
SEED = 817301


def need(ok, message):
    if not ok:
        raise ValueError(message)


def table(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    iterator = iter(rows)
    first = next(iterator)
    with path.open('x',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=list(first))
        writer.writeheader()
        writer.writerow(first)
        writer.writerows(iterator)


def read(path):
    return json.loads(path.read_text())


def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024*1024),b''):
            h.update(chunk)
    return h.hexdigest()


def verify(path, expected, inputs):
    actual = digest(path)
    need(actual==expected, f'input hash mismatch: {path}')
    inputs[str(path)] = actual


def load_residence(systems, trajectories, inputs):
    receipt = R8A/'summaries/complete.json'
    indexed = read(receipt)['histories']['free_residence']
    inputs[str(receipt)] = digest(receipt)
    result = {}
    diagnostics = []
    for system, rep in itertools.product(systems, REPLICAS):
        folder = R8A/'free_residence/histories'/system/rep
        candidates = []
        for marker in sorted(folder.glob('attempt-*/complete.json')):
            rec = read(marker)
            history, outputs = rec['history'],rec['outputs']
            if indexed.get(history['history_sha256'])==outputs:
                candidates.append((marker, history, outputs))
        need(candidates, f'no published R8a history: {system}/{rep}')
        marker, history, outputs = candidates[0]
        canonical = trajectories[system,rep]
        need(history['system_id']==system and history['replica']==rep and not history['smoke']
             and history['history_sha256']==canonical['history_sha256']
             and history['receipt_sha256']==canonical['receipt_sha256'],
             f'wrong R8a history: {marker}')
        inputs[str(marker)] = digest(marker)
        paths = {name:marker.parent/name for name in ('histogram.csv','summary.csv')}
        for name,path in paths.items():
            verify(path,outputs[name]['sha256'],inputs)
        summary, = table(paths['summary.csv'])
        histogram = table(paths['histogram.csv'])
        ages = np.array([int(row['age']) for row in histogram])
        counts = np.array([[int(row[key]) for key in (*CAUSES,'censored')] for row in histogram],
                          dtype=np.int64)
        need(len(ages)>0 and ages[0]>=0 and np.all(np.diff(ages)>0) and np.all(counts>=0),
             f'invalid free-residence grid: {marker}')
        expected = [int(summary[f'{cause}_count']) for cause in CAUSES]+[int(summary['censored'])]
        need(np.array_equal(counts.sum(axis=0),expected)
             and sum(expected)==int(summary['incident'])
             and sum(expected[:4])==int(summary['completed']),
             f'incident free-residence accounting differs: {marker}')
        result[system,rep] = ages,counts
        diagnostics.append(dict(system=system,replica=rep,**{key:summary[key] for key in
            ('incident','completed','censored','initially_free_completed','initially_free_censored',
             'same_sweep','next_intrastar')},
            intrastar_same_sticker_completed=int(summary['next_intrastar'])-expected[3],
            incident_KM_1e=summary['free_1e'],incident_KM_median=summary['median_free'],
            incident_KM_RMST_10000=summary['rmst_10000'],
            incident_censor_fraction=expected[4]/sum(expected) if sum(expected) else None))
    return result,diagnostics


def load_reference(output, inputs):
    marker = R8B/'complete.json'
    rec = read(marker)
    inputs[str(marker)] = digest(marker)
    publication = R8B/'publication.json'
    seal = read(publication)['identity']
    inputs[str(publication)] = digest(publication)
    need(sorted(seal['source_analysis_receipts'])==sorted(rec['source_analysis_receipts'].values()),
         'R8b analysis selection disagrees with publication')
    for name in ('selection.csv','per_box.csv','box_comparison.csv','report.md'):
        verify(R8B/name,rec['outputs'][name],inputs)
    shutil.copyfile(R8B/'report.md',output/'reference_qualification.md')
    qualification = {(r['architecture'],r['observable']):r['status']
                     for r in table(R8B/'box_comparison.csv')}
    details = {(r['case'],r['replica'],r['observable']):r for r in table(R8B/'per_box.csv')}
    selected = {(r['case'],r['replica']):r['attempt'] for r in table(R8B/'selection.csv')}
    expected = {(f'{arch}_{level}',rep) for arch,level,rep in itertools.product(ARCH,LEVELS,REPLICAS)}
    need(set(selected)==expected, 'expected exactly thirty published reference boxes')
    curves = {}
    index = []
    folder = output/'reference_curves'
    folder.mkdir()
    for path,sha in rec['source_analysis_receipts'].items():
        path = Path(path)
        verify(path/'complete.json',sha,inputs)
        box = read(path/'complete.json')
        case,rep = box['case'],box['replica']
        need((case,rep) in selected and str(box['source']).endswith(f'/{case}/{rep}/{selected[case,rep]}'),
             f'wrong selected measurement: {path}')
        for name in ('correlations.csv','times.csv'):
            verify(path/name,box['outputs'][name],inputs)
        times = {r['observable']:r for r in table(path/'times.csv') if r['window']=='full'}
        series = {mode:[] for mode in MODES}
        with (path/'correlations.csv').open(newline='') as stream:
            for row in csv.DictReader(stream):
                if row['observable'] in series:
                    series[row['observable']].append((float(row['lag']),float(row['correlation']),
                                                      int(row['origins'])))
        architecture,level = case.rsplit('_',1)
        for mode, values in series.items():
            lag, correlation, origins = np.array(values).T
            n = len(lag)
            need(n==box['samples'] and np.isfinite(lag).all() and lag[0]==0
                 and np.all(np.diff(lag)>0) and np.array_equal(origins,np.arange(n,0,-1))
                 and np.isfinite(correlation).all() and abs(correlation[0]-1)<1e-10,
                 f'bad reference curve: {case}/{rep}/{mode}')
            detail = details[case,rep,mode]
            time = times[mode]
            key = architecture,level,rep,mode
            need(key not in curves,f'duplicate reference: {case}/{rep}/{mode}')
            curves[key] = lag,correlation,float(time['tau_1e']) if time['tau_1e'] else None
            index.append(dict(architecture=architecture,dilution=level,reference_replica=rep,
                 mode=mode,tau_1e=time['tau_1e'],tau_status=time['status'],tau_bound=time['bound_tau'],
                 max_lag=lag[-1],cadence=lag[1],samples=n,box_quality=detail['quality'],
                 preparation_warning=detail['preparation_warning'],
                 image_contacts=detail['image_contacts'],image_snapshots=detail['image_snapshots'],
                 volume_qualification=qualification[architecture,mode],
                 curve_file=f'reference_curves/{case}_{rep}.csv',source_receipt=sha))
        write_csv(folder/f'{case}_{rep}.csv',(dict(mode=mode,lag=t,correlation=c,origins=k)
                           for mode, data in series.items() for t,c,k in data))
    need(len(curves)==90,'incomplete reference curves')
    return curves,index,qualification


def group_counts(counts):
    return dict(zip(GROUPS,[counts[:,:4].sum(axis=1),*counts[:,:4].T,
                             counts[:,1:4].sum(axis=1)]))


def count_quantile(ages, counts, fraction):
    total = int(counts.sum())
    if not total:
        return np.nan
    i = np.searchsorted(np.cumsum(counts),fraction*total)
    return float(ages[i])


def fold(ages, weight, lag, correlation, tau, limit):
    completed = int(weight.sum())
    if not completed:
        return dict(completed=0,in_window=0,coverage=np.nan,memory=np.nan,lower=np.nan,
                    upper=np.nan,subgrid_fraction=np.nan,event_median=np.nan,tau=tau,median_over_tau=np.nan,
                    p_after_tau=np.nan)
    allowed = ages<=limit
    included = int(weight[allowed].sum())
    mass = float(np.dot(weight[allowed],np.interp(ages[allowed],lag,correlation)))
    missing = completed-included
    median = count_quantile(ages,weight,.5)
    return dict(completed=completed,in_window=included,coverage=included/completed,
                memory=mass/included if included else np.nan,
                lower=(mass-missing)/completed,upper=(mass+missing)/completed,
                subgrid_fraction=float(weight[(ages>0)&(ages<lag[1])].sum()/completed),
                event_median=median,tau=tau,median_over_tau=median/tau if tau else np.nan,
                p_after_tau=float(weight[ages>tau].sum()/completed) if tau else np.nan)


def weights():
    rng = np.random.default_rng(SEED)
    return [rng.multinomial(3,[1/3]*3,size=DRAWS) for _ in range(5)]


def resample(values, history_draws, box_draws):
    valid = np.isfinite(values)
    good = np.where(valid,values,0.)
    numerator = np.einsum('bi,ij,bj->b',history_draws,good,box_draws)
    denominator = np.einsum('bi,ij,bj->b',history_draws,valid,box_draws)
    return np.divide(numerator,denominator,out=np.full(len(numerator),np.nan),where=denominator>0)


def mean(values):
    values = np.asarray(values)
    return float(values[np.isfinite(values)].mean()) if np.isfinite(values).any() else np.nan


def confidence(draws):
    valid = draws[np.isfinite(draws)]
    return tuple(np.quantile(valid,[.025,.975])) if len(valid)>=.9*len(draws) else (np.nan,np.nan)


def serialize(value):
    return None if isinstance(value,(float,np.floating)) and not np.isfinite(value) else value


def estimate(systems, trajectories, free, curves, qualifications, series, output):
    history_rows, aggregates, contrasts, waiting = [],[],[],[]
    hd, b010, b020, other_hd, other_bd = weights()
    primary = {}
    statistics = ('memory','lower','upper','coverage','subgrid_fraction','event_median','tau',
                  'median_over_tau','p_after_tau','incident_lower','incident_upper')
    for system, params in systems.items():
        arch = f"F{int(params['functionality']):02d}_N{int(params['arm_length']):03d}"
        stored = {}
        # The same cutoff across six boxes prevents the volume contrast from
        # reflecting a different set of eligible completed events.
        full = min(curves[arch,level,rep,mode][0][-1]
                   for level,rep,mode in itertools.product(LEVELS,REPLICAS,MODES))
        limits = dict(primary=full/4,short=full/10,full=full)
        for i,rep in enumerate(REPLICAS):
            ages, counts = free[system,rep]
            groups = group_counts(counts)
            censored = int(counts[:,4].sum())
            for group,counts_for_group in groups.items():
                total = counts_for_group.sum()
                if total:
                    support = counts_for_group>0
                    a,w = ages[support],counts_for_group[support]
                    # Save complete, exact empirical distributions for review.
                    waiting.extend(dict(system=system,replica=rep,partner=group,age=int(age),
                                     events=int(n),survival_completed=float(s))
                                   for age,n,s in zip(a,w,1-np.cumsum(w)/total))
                for level,mode,j,window in itertools.product(LEVELS,MODES,range(3),WINDOWS):
                    ref_rep = REPLICAS[j]
                    lag,c,tau = curves[arch,level,ref_rep,mode]
                    item = fold(ages,counts_for_group,lag,c,tau,limits[window])
                    n = item['completed']
                    # For all incident episodes, any eventual C for censored events
                    # can lie anywhere in [-1,1]. Partner labels are unknown.
                    total_incident = n+censored
                    for side, sign in [('lower', -1), ('upper', 1)]:
                        known = item[side]*n if n else 0
                        item['incident_'+side] = ((known+sign*censored)/total_incident
                                                  if group=='all' and total_incident else np.nan)
                    if item['tau'] is None or not n:
                        item['tau'] = np.nan
                    idx = level,mode,group,window
                    if idx not in stored:
                        stored[idx] = {key:np.full((3,3),np.nan) for key in statistics}
                    batch = stored[idx]
                    for key in statistics:
                        batch[key][i,j] = item[key]
                    history_rows.append(dict(system=system,architecture=arch,residence_replica=rep,
                        reference_replica=ref_rep,dilution=level,mode=mode,partner=group,
                        window=window,window_tau=limits[window],incident_censored=censored,**item))
        for (level,mode,group,window), batch in stored.items():
            bd = b010 if level=='O010' else b020
            fits = {key:resample(batch[key],hd,bd) for key in statistics}
            memory = batch['memory']
            n_history = int(np.isfinite(memory).any(axis=1).sum())
            n_reference = int(np.isfinite(memory).any(axis=0).sum())
            sufficient = n_history==3 and n_reference==3
            row = dict(system=system,architecture=arch,dilution=level,mode=mode,partner=group,
                       window=window,window_tau=limits[window],history_count=n_history,
                       reference_count=n_reference,volume_qualification=qualifications[arch,mode])
            for key, values in batch.items():
                supported = (np.isfinite(values).any(axis=0).all() and
                             np.isfinite(values).any(axis=1).all())
                lo,hi = confidence(fits[key]) if supported else (np.nan,np.nan)
                row.update({key:mean(values),key+'_lo95':lo,key+'_hi95':hi})
            aggregates.append(row)
            if window=='primary' and level=='O010' and group=='all':
                primary[system,mode] = memory
            if window=='primary' and level=='O010':
                for comparison, other in [('O010_minus_O020',stored['O020',mode,group,window]),
                                           ('same_minus_different',stored['O010',mode,'different_partner',window])]:
                    if comparison=='same_minus_different' and group!='same_sticker':
                        continue
                    alt = other['memory']
                    delta = fits['memory']-resample(alt,hd,b020 if comparison=='O010_minus_O020' else bd)
                    lo,hi = (confidence(delta) if sufficient and
                             np.isfinite(alt).any(axis=0).all() and np.isfinite(alt).any(axis=1).all()
                             else (np.nan,np.nan))
                    contrasts.append(dict(system=system,architecture=arch,mode=mode,partner=group,
                        comparison=comparison,difference=mean(memory)-mean(alt),lo95=lo,hi95=hi))
    trends = []
    for title,points in series.items():
        low,high = points[0][1],points[-1][1]
        shared_family = all(trajectories[low,rep]['e1_family']==trajectories[high,rep]['e1_family']
                            for rep in REPLICAS)
        same_arch = all(systems[low][k]==systems[high][k] for k in ('functionality','arm_length'))
        for mode in MODES:
            a,b = primary[low,mode],primary[high,mode]
            # Share exactly those bootstrap units that are reused in the contrast.
            draws = resample(b,hd if shared_family else other_hd,b010 if same_arch else other_bd)
            draws -= resample(a,hd,b010)
            lo,hi = confidence(draws) if np.isfinite(a).all() and np.isfinite(b).all() else (np.nan,np.nan)
            trends.append(dict(series=title,low=low,high=high,mode=mode,
                               shared_e1_by_replica=shared_family,shared_references=same_arch,
                               difference=mean(b)-mean(a),lo95=lo,hi95=hi))
    for file, entries in [('per_history_pairs',history_rows),('memory',aggregates),
                          ('contrasts',contrasts),('series_contrasts',trends),('completed_durations',waiting)]:
        write_csv(output/(file+'.csv'),({k:serialize(v) for k,v in row.items()} for row in entries))
    return aggregates, contrasts, trends


def series_for(systems):
    series = dict(SERIES)
    series['density'] = sorted((float(r['polymer_density']),system) for system,r in systems.items()
                               if system.startswith('F04_N010_RP') and system.endswith(BASE))
    need(all(system in systems for points in series.values() for _,system in points),
         'controlled series do not match the canonical systems')
    return series


def report(output, estimates, contrasts, trends, diagnostics, series):
    by = {(r['system'],r['dilution'],r['mode'],r['partner'],r['window']):r for r in estimates}

    def metric(system,mode,partner='all',level='O010',window='primary'):
        return by[system,level,mode,partner,window]

    def fmt(value):
        return f'{value:.3g}' if np.isfinite(value) else '—'

    lines = ['# R8c conformational memory at sticker reassociation','',
             'The result averages dilute non-associating reference correlations at the observed '
             'reassociation durations in concentrated associating systems.']
    coverage = [r['coverage'] for r in estimates if r['window']=='primary' and r['partner']=='all']
    censor = [r['incident_censor_fraction'] for r in diagnostics if r['incident_censor_fraction'] is not None]
    lines.extend(['',f'The largest incident censor fraction is {max(censor):.2%}. The smallest '
                  f'mean completed-event coverage in the primary window is {min(coverage):.2%}. '
                  'Sparse partner classes have their own coverage and history counts in the CSV.',
                  '', 'Published R8b.2 qualification is carried by architecture and mode. '
                  'The N=20 and N=40 references remain provisional. A numerical vector crossing '
                  'can enter the calculation with two-volume qualification still pending.'])
    for title,points in series.items():
        lines.extend(['',f'## {title.replace("_"," ")} series','',
                      '| Value | Completed median (τ) | Vector M | Extension M | Bend M | '
                      'P(after vector 1/e) | P(after extension 1/e) | P(after bend 1/e) |',
                      '|---:|---:|---:|---:|---:|---:|---:|---:|'])
        for value,system in points:
            modes = [metric(system,mode) for mode in MODES]
            values = [modes[0]['event_median'],*(r['memory'] for r in modes),
                      *(r['p_after_tau'] for r in modes)]
            lines.append(f"| {value:g} | "+' | '.join(map(fmt,values))+' |')
        lines.extend(['','Endpoint changes in predicted memory, high minus low:'])
        for r in trends:
            if r['series']==title:
                lines.append(f"- {r['mode'].replace('_',' ')}: {fmt(r['difference'])}, "
                             f"nominal bootstrap interval [{fmt(r['lo95'])}, {fmt(r['hi95'])}].")
    control = f'{CENTRAL}_{BASE}'
    lines.extend(['','## Partner outcome and finite-volume sensitivity',''])
    for group in CAUSES:
        item = metric(control,'bend_cosine',group)
        lines.append(f"- At {control}, {group.replace('_',' ')} has a completed median of "
                     f"{fmt(item['event_median'])} τ and predicted bending memory "
                     f"{fmt(item['memory'])} from {item['history_count']} histories.")
    partner = [r for r in contrasts if r['comparison']=='same_minus_different' and r['system']==control]
    for row in partner:
        lines.append(f"- Same-sticker minus different-partner {row['mode'].replace('_',' ')} "
                     f"memory is {fmt(row['difference'])}, with a nominal bootstrap interval "
                     f"[{fmt(row['lo95'])}, {fmt(row['hi95'])}].")
    vol = [abs(r['difference']) for r in contrasts if r['comparison']=='O010_minus_O020'
           and r['partner']=='all' and np.isfinite(r['difference'])]
    lines.extend(['',f"The largest absolute O010–O020 change among all-event memory estimates is "
                  f"{fmt(max(vol,default=np.nan))}. The shared window uses identical completed "
                  "durations for both levels. The short and full signed-window sensitivities, "
                  "outer tail bounds and censor bounds are in memory.csv.",
                  '', '## Connection to network dynamics','',
                  'R3 measured continuous sticker-bond lifetimes and R5 measured sticker-partner '
                  'persistence. R6–R6e track star-level neighbor changes and complete detachment, '
                  'while R7 tracks interstar edges and graph persistence. A free sticker episode '
                  'can occur while other stickers still attach the star to the network. The '
                  'reference-memory estimates contextualize recapture and partner exchange. '
                  'Transport during an episode and the mechanism of viscosity enhancement remain '
                  'separate questions. The earlier finite-timestep, historical E1, Ea10 and '
                  'N=40 qualifications still apply.',
                  '', 'Crossing a 1/e time leaves finite reference correlation. The whole-arm '
                  'vector includes global star rotation. Squared extension and internal bending '
                  'are rotation invariant. Bootstrap intervals use independent histories and '
                  'boxes with three units on each side and are indicative.'])
    (output/'report.md').write_text('\n'.join(lines)+'\n')


def run(output):
    inputs = {}
    systems_path = REPO/'data/manifests/systems.csv'
    traj_path = REPO/'data/manifests/trajectories.csv'
    for path in (systems_path,traj_path):
        inputs[str(path)] = digest(path)
    systems = {r['system_id']:r for r in table(systems_path) if r['category']=='associating'}
    trajectories = {(r['system_id'],r['replica']):r for r in table(traj_path)
                    if r['category']=='associating'}
    need(len(systems)==15 and set(trajectories)==set(itertools.product(systems,REPLICAS)),
         'expected the canonical 45 associating histories')
    series = series_for(systems)
    write_csv(output/'series.csv',(dict(series=title,value=x,system=system)
                                   for title,points in series.items() for x,system in points))
    free, diagnostics = load_residence(systems,trajectories,inputs)
    curves,index,qualification = load_reference(output,inputs)
    write_csv(output/'reference_index.csv',index)
    write_csv(output/'censoring.csv',diagnostics)
    summary, contrasts, trends = estimate(systems,trajectories,free,curves,qualification,series,output)
    report(output,summary,contrasts,trends,diagnostics,series)
    figures = output/'figures'
    figures.mkdir()
    template = (HERE/'figure.py').read_text()
    for name in ('residence','memory_vs_Ea','memory_vs_Ee','architecture',
                 'partner_outcomes','volume_sensitivity','after_relaxation'):
        script = figures/f'{name}.py'
        script.write_text(template.replace('FIGURE = None',f'FIGURE = {name!r}'))
        subprocess.run([sys.executable,str(script)],check=True,stdout=sys.stdout,stderr=sys.stderr)
    metadata = dict(input_sha256=inputs, bootstrap_seed=SEED,bootstrap_draws=DRAWS,
                    windows=dict(primary=.25,short=.10,full=1),
                    repo_revision=subprocess.check_output(['git','rev-parse','HEAD'],
                                                          cwd=REPO,text=True).strip(),
                    analysis_sha256={name:digest(HERE/name) for name in
                                     ('memory.py','figure.py','launch.sh')})
    metadata['output_sha256'] = {str(path.relative_to(output)):digest(path)
          for path in sorted(output.rglob('*')) if path.is_file() and path.name!='run.log'}
    (output/'complete.tmp').write_text(json.dumps(metadata,indent=2)+'\n')
    (output/'complete.tmp').replace(output/'complete.json')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report',action='store_true',help='show the latest completed report')
    args = parser.parse_args()
    if args.report:
        results = sorted((p for p in ROOT.glob('attempt-*') if (p/'complete.json').is_file()),
                         key=lambda p: (p/'complete.json').stat().st_mtime)
        if not results:
            parser.exit(1,f'No completed R8c analysis under {ROOT}\n')
        output = results[-1]
        completion = read(output/'complete.json')
        need(digest(output/'report.md')==completion['output_sha256']['report.md'],
             'published report hash differs')
        print((output/'report.md').read_text(),end='')
        print(f'\nReport and tables: {output}\nEditable figures: {output/"figures"}')
        return
    ROOT.mkdir(exist_ok=True)
    output = Path(tempfile.mkdtemp(prefix='attempt-',dir=ROOT))
    print(f'R8c processing saved tables | {output/"run.log"}',flush=True)
    import contextlib
    import traceback
    with (output/'run.log').open('x') as log, contextlib.redirect_stdout(log), contextlib.redirect_stderr(log):
        try:
            run(output)
        except Exception:
            traceback.print_exc()
            parser.exit(1,f'R8c failed. See {output/"run.log"}\n')
    print(f'R8c complete | {output/"report.md"}')


if __name__=='__main__':
    main()

"""R9 closure from published CSVs and sealed snapshot-derived CSVs only."""
import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np
from scipy.stats import t as student

HERE = Path(__file__).resolve().parent
DATA = HERE.parents[4]/'data/analysis'
R9 = DATA/'topology/network_percolation_v1'
PUB = R9/'publication-3b35b9bcc274ac94-00001'
OVERLAP = DATA/'dynamics/dilute_star_reference/analysis/v1/campaign-b2a7b25d4bb40d75-001/overlap.csv'
WEAK = 'F04_N010_RP080_EE04_EA04'
RP020 = 'F04_N010_RP020_EE08_EA04'
F03 = 'F03_N010_RP080_EE08_EA04'
BASE = 'F04_N010_RP080_EE08_EA04'
CASE = (WEAK,RP020,F03)
MODELS = ('FS_total','FS_inter','FS_distinct','heterogeneous','CM')
FIGURES = ('connectivity','winding','network_structure','overlap_clustering')


def rows(path):
    with path.open(newline='') as stream:
        yield from csv.DictReader(stream)


def numeric(value):
    v = float(value) if value not in (None,'') else math.nan
    return v if math.isfinite(v) else math.nan


def save(path, records):
    record = iter(records)
    first = next(record)
    with path.open('x',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=first)
        writer.writeheader()
        for row in itertools.chain([first],record):
            writer.writerow({k:None if isinstance(v,(float,np.floating)) and not math.isfinite(v)
                             else v for k,v in row.items()})


def mean(values):
    a = np.fromiter((numeric(v) for v in values),float)
    good = a[np.isfinite(a)]
    return float(good.mean()) if len(good) else math.nan


def interval(values):
    a = np.fromiter((numeric(v) for v in values),float)
    a = a[np.isfinite(a)]
    n = len(a)
    m = float(a.mean()) if n else math.nan
    sd = float(a.std(ddof=1)) if n>1 else math.nan
    h = student.ppf(.975,n-1)*sd/math.sqrt(n) if n>1 else math.nan
    return dict(n_histories=n,mean=m,sd=sd,lo95=m-h,hi95=m+h)


def file_digest(path):
    sha=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):
            sha.update(chunk)
    return sha.hexdigest()


def read(path):
    return json.loads(path.read_text())


def pin(path, expected, pins):
    observed=file_digest(path)
    if observed!=expected:
        raise ValueError(f'input hash mismatch: {path}')
    pins[str(path)]=observed


def predictions(out, source, structure):
    per=list(rows(source/'history_predictions.csv'))
    by=defaultdict(list)
    for r in per:
        by[r['system'],r['sample'],r['model']].append(r)
    systems=sorted({r['system'] for r in per})
    modes=sorted({r['sample'] for r in per})
    errors=[]
    for sample,model in itertools.product(modes,MODELS):
        for scope in ('all','without_EE04'):
            use=[s for s in systems if scope=='all' or s!=WEAK]
            signed=[mean(r['prediction_minus_observed'] for r in by[s,sample,model]) for s in use]
            errors.append(dict(sample=sample,model=model,scope=scope,systems=len(use),
                               mae=mean(map(abs,signed)),bias=mean(signed),
                               max_absolute_error=max(map(abs,signed))))
    save(out/'prediction_mae.csv',errors)
    save(out/'focal_history_predictions.csv',(r for r in per if r['system'] in CASE))
    save(out/'focal_prediction_uncertainty.csv',(dict(system=s,sample=sample,model=model,
                            statistic=field,**interval(r[field] for r in by[s,sample,model]))
        for s,sample,model,field in itertools.product(CASE,modes,MODELS,
                  ('predicted_giant','observed_largest','prediction_minus_observed'))))
    raw={(r['system'],r['replica']):r for r in per
         if r['sample']=='matched_snapshot_mean' and r['model']=='CM'}
    null={(r['system'],r['replica']):r['value'] for r in structure
          if r['group']=='B' and r['metric']=='largest_fraction'}
    cross=[]
    for key,r in raw.items():
        b=numeric(null[key])
        p=numeric(r['predicted_giant'])
        cross.append(dict(system=key[0],replica=key[1],CM=p,B=b,
                          observed=numeric(r['observed_largest']),CM_minus_B=p-b))
    save(out/'CM_vs_B_history.csv',cross)
    save(out/'CM_vs_B_system.csv',(dict(system=s,**interval(r['CM_minus_B'] for r in cross
                                                              if r['system']==s)) for s in systems))


def finite(out, source):
    analytic=defaultdict(dict)
    for r in rows(source/'history_analytical_finite.csv'):
        if r['sample']!='matched_snapshot_mean':
            continue
        key=(r['system'],r['replica'],r['model'])
        analytic[key][int(r['size'])]=r
    measured=defaultdict(dict)
    for r in rows(source/'history_distributions.csv'):
        if r['model']=='observed' and r['quantity'] in ('finite_star','finite_number','nonwrap_star','nonwrap_number'):
            measured[r['system'],r['replica'],r['quantity']][int(r['size'])]=float(r['probability'])
    result=[]
    spatial=[]
    for (s,rep,model),bins in analytic.items():
        cutoff=max(bins)
        for weight in ('number','star'):
            p={i:numeric(rec[f'{weight}_weighted_finite']) for i,rec in bins.items()}
            for kind in ('finite','nonwrap'):
                q=measured.get((s,rep,f'{kind}_{weight}'),{})
                tail=sum(v for k,v in q.items() if k>cutoff)
                if q and all(math.isfinite(x) for x in p.values()):
                    tail_p=max(0.,1-sum(p.values()))
                    tv=(sum(abs(p[k]-q.get(k,0)) for k in p)+abs(tail-tail_p))/2
                else:
                    tail_p=tv=math.nan
                mass_col, total_col = (('number_per_vertex','total_finite_number_density') if weight=='number'
                                       else ('star_mass_per_vertex','total_finite_star_mass'))
                total=numeric(bins[1][total_col])
                result.append(dict(system=s,replica=rep,model=model,observed_convention=kind,
                    weight=weight,cutoff=cutoff,TV=tv,theory_tail=tail_p,observed_tail=tail,
                    theory_singletons=p[1],observed_singletons=q.get(1,math.nan),
                    theory_total_per_star=total,
                    theory_mass_pooled_singletons=numeric(bins[1][mass_col])/total
                    if total>0 else math.nan))
            if model=='CM':
                a=measured.get((s,rep,f'finite_{weight}'),{})
                b=measured.get((s,rep,f'nonwrap_{weight}'),{})
                spatial.append(dict(system=s,replica=rep,weight=weight,
                    TV=.5*sum(abs(a.get(k,0)-b.get(k,0)) for k in a.keys()|b.keys())
                    if a and b else math.nan))
    save(out/'finite_distribution_agreement.csv',result)
    save(out/'nonwrapping_vs_R4.csv',spatial)


def morphology(out, source, structure):
    metrics=('largest_fraction','clustering','assortativity','bridge_fraction','articulation_fraction',
             'core2','core3','core4','core5','core6','finite_susceptibility','transitivity')
    selected=[r for r in structure if r['group'] in ('observed','A','B') and r['metric'] in metrics]
    save(out/'observed_and_null_history.csv',selected)
    save(out/'observed_and_null_system.csv',(r for r in rows(source/'system_metrics.csv')
         if r['group'] in ('observed','A','B','observed_minus_A','observed_minus_B')
         and r['metric'] in metrics and r['statistic']=='value'))
    excess={r['system']:r for r in rows(source/'system_metrics.csv')
            if r['group']=='observed_minus_B' and r['metric']=='clustering' and r['statistic']=='value'}
    ids={r['system']:r for r in rows(source/'histories.csv')}
    output=[]
    for r in rows(OVERLAP):
        s=r['system']
        if s not in excess or float(ids[s]['Ee'])!=8 or float(ids[s]['Ea'])!=4:
            continue
        f,n,density=(float(ids[s][k]) for k in ('f','N','density'))
        series=[]
        if f==4 and n==10:
            series.append(('density',density))
        if f==4 and density==.8:
            series.append(('arm_length',n))
        if n==10 and density==.8:
            series.append(('functionality',f))
        for name,value in series:
            e=excess[s]
            output.append(dict(system=s,series=name,value=value,reference_status=r['dilute_status'],
                overlap=r['dilute_overlap_ratio'],overlap_lo95=r['dilute_overlap_lo95'],
                overlap_hi95=r['dilute_overlap_hi95'],excess=e['mean'],excess_lo95=e['lo95'],
                excess_hi95=e['hi95']))
    save(out/'overlap_clustering.csv',output)


def diagnostics(out, source, pins):
    closure=read(source/'complete.json')
    spatial,rank,precision,mixing,sensitivity=[],[],[],[],[]
    pooled_errors=defaultdict(list)
    for r in rows(source/'histories.csv'):
        sid,rep=r['system'],r['replica']
        path=Path(r['attempt'])
        pin(path/'complete.json',closure['identity']['histories'][f'{sid}/{rep}'],pins)
        seal=read(path/'complete.json')
        for file in ('snapshots.csv','null.csv'):
            pin(path/file,seal['products'][file]['sha256'],pins)
        snapshots=list(rows(path/'snapshots.csv'))
        axes=('wrap_x','wrap_y','wrap_z','wrap_any','wrap_xyz','max_rank',
              'wrapping_fraction','full_wrap_any','full_wrap_xyz','full_max_rank')
        n=len(snapshots)
        if n!=int(r['matched_frames']):
            raise ValueError(f'wrong snapshot count {sid}/{rep}')
        spatial.append(dict(system=sid,replica=rep,frames=n,
            **{key:mean(row[key] for row in snapshots) for key in axes},
            intrastar_winding=sum(int(row['intrastar_winding_bonds']) for row in snapshots),
            ambiguous=sum(int(row['ambiguous_images']) for row in snapshots),
            max_backbone=max(float(row['max_backbone']) for row in snapshots),
            max_reversible=max(float(row['max_reversible']) for row in snapshots),
            wrapping_mass_equals_largest=sum(abs(float(x['wrapping_fraction'])-float(x['largest_fraction']))<1e-10
                                   for x in snapshots)))
        freq=Counter(int(x['max_rank']) for x in snapshots)
        rank.extend(dict(system=sid,replica=rep,rank=k,frames=freq[k],probability=freq[k]/n)
                    for k in range(4))
        groups=defaultdict(list)
        for row in rows(path/'null.csv'):
            groups[row['model'],row['metric']].append(row)
        for (model,metric),items in groups.items():
            ident=dict(system=sid,replica=rep,model=model,metric=metric)
            flagged=[x for x in items if x['precision_unresolved']=='1']
            mixed=[x for x in items if x['mixing_warning']=='1']
            audit=[x for x in items if x['audit']=='1']
            errors=[numeric(x['mc_se']) for x in flagged if math.isfinite(numeric(x['mc_se']))]
            pooled_errors[sid,model,metric].extend(errors)
            clean=[x for x in items if x['precision_unresolved']=='0' and x['mixing_warning']=='0']
            all_na=mean(x['delta'] for x in items)
            clean_na=mean(x['delta'] for x in clean)
            precision.append(dict(**ident,rows=len(items),audit_rows=len(audit),
                 eligible=sum(bool(int(x['defined_draws'])) for x in items),
                 precision_flags=len(flagged),mixing_flags=len(mixed),
                 audit_precision_flags=sum(x['precision_unresolved']=='1' for x in audit),
                 audit_mixing_flags=sum(x['mixing_warning']=='1' for x in audit),
                 flagged_defined_errors=len(errors),flagged_undefined_errors=len(flagged)-len(errors),
                 flagged_mc_median=float(np.median(errors)) if errors else math.nan,
                 flagged_mc_p95=float(np.quantile(errors,.95)) if errors else math.nan,
                 flagged_mc_max=max(errors,default=math.nan),
                 reject_failures=sum(int(x['failed']) for x in items)))
            mixing.extend(dict(ident,**x) for x in mixed)
            sensitivity.append(dict(**ident,all_frames=len(items),clean_frames=len(clean),
                 defined_all=sum(math.isfinite(numeric(x['delta'])) for x in items),
                 defined_clean=sum(math.isfinite(numeric(x['delta'])) for x in clean),
                 delta_all=all_na,delta_clean=clean_na,clean_minus_all=clean_na-all_na))
    save(out/'wrapping_history.csv',spatial)
    save(out/'winding_rank_history.csv',rank)
    save(out/'null_flags_history.csv',precision)
    save(out/'null_B_mixing_flags.csv',mixing)
    save(out/'null_flag_sensitivity_history.csv',sensitivity)
    systems=sorted({r['system'] for r in precision})
    metric_names=sorted({r['metric'] for r in precision})
    aggregated=[]
    for sid,model,metric in itertools.product(['ALL',*systems],('A','B'),metric_names):
        p=[r for r in precision if (r['system']==sid or sid=='ALL') and
             r['model']==model and r['metric']==metric]
        errors=[e for (s,m,k),vals in pooled_errors.items() if (s==sid or sid=='ALL')
                and m==model and k==metric for e in vals]
        aggregated.append(dict(system=sid,model=model,metric=metric,
            **{key:sum(r[key] for r in p) for key in ('rows','audit_rows','eligible',
             'precision_flags','mixing_flags','audit_precision_flags','audit_mixing_flags',
             'flagged_defined_errors','flagged_undefined_errors','reject_failures')},
            flagged_mc_median=float(np.median(errors)) if errors else math.nan,
            flagged_mc_p95=float(np.quantile(errors,.95)) if errors else math.nan,
            flagged_mc_max=max(errors,default=math.nan)))
    save(out/'null_flags_system_metric.csv',aggregated)
    save(out/'null_flag_sensitivity_system.csv',(dict(system=s,model=m,metric=k,
           **interval(r['clean_minus_all'] for r in sensitivity
                      if (r['system'],r['model'],r['metric'])==(s,m,k)))
           for s,m,k in itertools.product(systems,('A','B'),metric_names)))


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    parent=R9/'closure_v1'
    parent.mkdir(exist_ok=True)
    out=Path(tempfile.mkdtemp(prefix='attempt-',dir=parent))
    pins={}
    for file in ('complete.json',):
        pins[str(PUB/file)]=file_digest(PUB/file)
    seal=read(PUB/'complete.json')
    for file in ('histories.csv','history_predictions.csv','history_metrics.csv','system_metrics.csv',
                 'history_pooling_contrasts.csv','history_occupancy_given_F.csv',
                 'history_analytical_finite.csv','history_distributions.csv'):
        pin(PUB/file,seal['outputs'][file],pins)
    pin(OVERLAP,read(OVERLAP.parent/'complete.json')['outputs']['overlap.csv'],pins)
    structure=list(rows(PUB/'history_metrics.csv'))
    predictions(out,PUB,structure)
    finite(out,PUB)
    morphology(out,PUB,structure)
    diagnostics(out,PUB,pins)
    for file in ('history_pooling_contrasts.csv','history_occupancy_given_F.csv'):
        (out/file).write_bytes((PUB/file).read_bytes())
    (out/'report.md').write_bytes((HERE/'SYNTHESIS.md').read_bytes())
    figures=out/'figures'
    figures.mkdir()
    template=(HERE/'figure.py').read_text()
    with (out/'figure.log').open('x') as log:
        for name in FIGURES:
            script=figures/f'{name}.py'
            script.write_text(template.replace('FIGURE = None',f'FIGURE = {name!r}'))
            subprocess.run([sys.executable,str(script)],stdout=log,stderr=log,check=True)
    metadata=dict(inputs=pins,source_sha256={p.name:file_digest(p) for p in HERE.iterdir() if p.is_file()},
                  git=subprocess.check_output(['git','rev-parse','HEAD'],cwd=HERE,text=True).strip(),
                  outputs={str(p.relative_to(out)):file_digest(p)
                           for p in sorted(out.rglob('*')) if p.is_file()})
    marker=out/'complete.tmp'
    marker.write_text(json.dumps(metadata,indent=2)+'\n')
    marker.replace(out/'complete.json')
    print(out)


if __name__=='__main__':
    main()

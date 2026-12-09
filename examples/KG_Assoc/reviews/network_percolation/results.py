"""R9 reductions, independent-history inference, and publication."""
from collections import Counter, defaultdict
from functools import lru_cache
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import sys
import traceback

import numpy as np
from scipy.stats import t as student

from theory import baselines, finite_components, thinned
from workflow import (
    HERE, DATA, OUT, R7, atomic_json, digest, fresh_attempt, label, need, read, save, table,
)

SAMPLES = ('R7_pooled','matched_pooled','matched_snapshot_mean')
MODELS = ('FS_total','FS_inter','FS_distinct','heterogeneous','CM')
METRICS = ('largest_fraction','assortativity','clustering','transitivity','bridge_fraction',
           'articulation_fraction','core2','core3','core4','core5','core6','finite_susceptibility')
SPATIAL = ('wrap_x','wrap_y','wrap_z','wrap_any','wrap_xyz','max_rank','wrapping_fraction',
           'wrapping_components','full_wrap_x','full_wrap_y','full_wrap_z','full_wrap_any',
           'full_wrap_xyz','full_max_rank','full_wrapping_fraction','intrastar_winding_bonds',
           'ambiguous_images','max_backbone','max_reversible','nonwrap_clusters','nonwrap_stars',
           'nonwrap_susceptibility')
ALIASES = ('intra','inter','simple')
FIGURES = ('branching_predictions','spatial_wrapping','randomized_networks')
FIXED = 'F04_N010_RP080_EE08_EA04'


@lru_cache(maxsize=1)
def references():
    summary = R7/'summaries'
    static = {(r['system'],r['replica']):r for r in table(summary/'static_histories.csv')}
    distributions = defaultdict(Counter)
    for r in table(summary/'history_distributions.csv'):
        if r['quantity'] in ('degree','intrastar_bonds'):
            distributions[r['system'],r['replica'],r['quantity']][int(r['x'])] = int(r['count'])
    topology = DATA/'analysis/topology'
    r3 = {(r['system_id'],r['replica']):r for r in table(topology/'association_network_v1/history.csv')}
    r4 = {(r['system_id'],r['replica']):r for r in table(topology/'cluster_distributions_v1/history_metrics.csv')}
    return static,distributions,r3,r4


def floats(values):
    return np.array([float(v) if v not in ('',None) else np.nan for v in values],dtype=float)


def numeric(value):
    return float(value) if value is not None and np.isfinite(value) else None


def average(values):
    x = floats(values)
    good = x[np.isfinite(x)]
    return float(good.mean()) if len(good) else None


def uncertainty(values):
    x = floats(values)
    good = x[np.isfinite(x)]
    n = len(good)
    mu = float(good.mean()) if n else None
    if n < 2:
        return dict(n_histories=n,mean=mu,sd=None,lo95=None,hi95=None)
    sd = float(good.std(ddof=1))
    half = student.ppf(.975,n-1)*sd/np.sqrt(n)
    return dict(n_histories=n,mean=mu,sd=sd,lo95=mu-half,hi95=mu+half)


def histograms(snapshot, key):
    return np.array([[int(row[f'{key}{k}']) for k in range(7)] for row in snapshot])


def predict_history(path,job,snapshot,cutoff):
    static, r7_counts, r3, r4 = references()
    key = job['system'],job['replica']
    stars, f = job['stars'],job['f']
    old = static[key]
    r7_frames = int(old['retained_frames'])
    need(r7_frames==500 and abs(float(r3[key]['largest_fraction'])-float(r4[key]['largest_fraction']))<1e-10,
         f'R7 cadence or R3/R4 giant comparison differs: {label(job)}')

    degree7 = np.array([r7_counts[(*key,'degree')][k] for k in range(7)])/r7_frames
    remaining7 = np.zeros(7)
    for intra,count in r7_counts[(*key,'intrastar_bonds')].items():
        need(0<=f-2*intra<=f,'invalid pooled intrastar functionality')
        remaining7[f-2*intra]=count/r7_frames

    degrees,capacity = histograms(snapshot,'degree'),histograms(snapshot,'remaining')
    largest = floats(r['largest_fraction'] for r in snapshot)
    counts = np.array([[int(r[name]) for name in ALIASES] for r in snapshot])
    need(np.all(degrees.sum(axis=1)==stars) and np.all(capacity.sum(axis=1)==stars)
         and np.all(degrees@np.arange(7)==2*counts[:,2])
         and np.all(capacity@np.arange(7)==f*stars-2*counts[:,0])
         and abs(degree7.sum()-stars)<1e-7 and abs(remaining7.sum()-stars)<1e-7,
         f'degree/capacity totals differ: {label(job)}')
    old_counts = [float(old[name]) for name in ('intrastar_bonds','inter_bonds','simple_edges')]
    need(abs(degree7@np.arange(7)-2*old_counts[2])<1e-7 and
         abs(remaining7@np.arange(7)-(f*stars-2*old_counts[0]))<1e-7,
         f'R7 histogram and mean counts differ: {label(job)}')

    pred7 = baselines(f,stars,*old_counts,remaining7,degree7)
    pooled = baselines(f,stars,*counts.mean(axis=0),capacity.mean(axis=0),degrees.mean(axis=0))
    per_frame = [baselines(f,stars,*counter,remaining,degree)
                 for counter,remaining,degree in zip(counts,capacity,degrees)]
    specs = {'R7_pooled':(pred7,remaining7,degree7,r7_frames,float(old['largest_fraction'])),
             'matched_pooled':(pooled,capacity.mean(axis=0),degrees.mean(axis=0),len(snapshot),largest.mean())}
    rows,frame_rows,finite = [],[],[]
    for model in MODELS:
        for sample,(predict,cap,deg,n,observed) in specs.items():
            p,result = predict[model]
            rows.append(prediction_row(sample,model,p,result.branching,result.u,result.giant,result.status,
                                       observed,n,int(np.isfinite(result.giant)),observed))
            finite.extend(finite_rows(sample,model,degree_model(model,p,f,cap,deg)[None,:],
                         [degree_prediction(model,p,result)],cutoff))
        batch = [p[model] for p in per_frame]
        for (p,result),frame,observed in zip(batch,snapshot,largest):
            frame_rows.append(dict(step=frame['step'],block=frame['block'],
                **prediction_row('snapshot',model,p,result.branching,result.u,result.giant,result.status,
                                 observed,1,int(np.isfinite(result.giant)),observed)))
        defined = np.array([np.isfinite(result.giant) for _,result in batch])
        fit_giant = average(result.giant for _,result in batch)
        observed = average(largest[defined]) if defined.any() else None
        rows.append(prediction_row('matched_snapshot_mean',model,average(p for p,_ in batch),
            average(r.branching for _,r in batch),average(r.u for _,r in batch),fit_giant,
            'mean_of_resolved_snapshots' if defined.all() else 'exclusions',
            average(largest),len(snapshot),int(defined.sum()),observed))
        deg_batch = np.vstack([degree_model(model,p,f,cap,deg)
                     for (p,_),cap,deg in zip(batch,capacity,degrees)])
        finite.extend(finite_rows('matched_snapshot_mean',model,deg_batch,
                         [degree_prediction(model,p,result) for p,result in batch],cutoff))
    save(path/'predictions.csv',rows)
    save(path/'snapshot_predictions.csv',frame_rows)
    save(path/'analytical_finite.csv',finite)


def degree_model(model,p,f,capacity,degree):
    if model=='CM':
        return degree
    if model=='heterogeneous':
        return thinned(capacity,p)
    ideal = np.zeros(7)
    ideal[f] = 1
    return thinned(ideal,p)


def degree_prediction(model,p,result):
    if model=='CM' or not np.isfinite(result.u):
        return result
    # In a site-diluted functionality distribution G1(x)=H1(1-p+p*x).
    # At p=0 the derivative vanishes; no finite edges contribute.
    if not p:
        return result._replace(u=1.)
    return result._replace(u=max(0.,min(1.,(result.u-(1-p))/p)))


def prediction_row(sample,model,p,branching,u,giant,status,observed,frames,n_defined,matched_observed):
    g = numeric(giant)
    return dict(sample=sample,model=model,conversion=numeric(p),branching=numeric(branching),
                u=numeric(u),predicted_giant=g,observed_largest=numeric(observed),
                observed_on_defined_frames=numeric(matched_observed),
                prediction_minus_observed=g-matched_observed
                if g is not None and matched_observed is not None else None,
                frames=frames,defined=n_defined,status=status)


def finite_rows(sample,model,degree,predictions,cutoff):
    star,number,mass,density = finite_components(degree,predictions,cutoff)
    valid = np.isfinite(mass)
    star_remaining = mass-star.sum(axis=1)
    number_remaining = density-number.sum(axis=1)
    need(not (star_remaining[valid] < -1e-8).any() and not (number_remaining[valid] < -1e-8).any(),
         f'finite distribution exceeds generating-function normalization: {sample}/{model}')
    mass_unknown = np.maximum(0,star_remaining)
    number_unknown = np.maximum(0,number_remaining)
    for i in range(cutoff):
        yield dict(sample=sample,model=model,size=i+1,
                   star_mass_per_vertex=average(star[:,i]),
                   number_per_vertex=average(number[:,i]),
                   star_weighted_finite=average(np.divide(star[:,i],mass,
                                          out=np.full(len(mass),np.nan),where=mass>0)),
                   number_weighted_finite=average(np.divide(number[:,i],density,
                                           out=np.full(len(density),np.nan),where=density>0)),
                   total_finite_star_mass=average(mass),total_finite_number_density=average(density),
                   unresolved_star_mass=average(mass_unknown),
                   unresolved_number_density=average(number_unknown),cutoff=cutoff,
                   evaluated_distributions=int(valid.sum()),distributions=len(mass))


def analyze_history(path,job,cutoff):
    snap = table(path/'snapshots.csv')
    steps = list(range(job['start']+100000,job['end']+1,100000))
    need([int(r['step']) for r in snap]==steps and len(steps)==job['matched_frames'],
         'binary reader output has unexpected coverage')
    predict_history(path,job,snap,cutoff)
    metrics, block_rows, diagnostic = [],[],[]

    def reduce_series(group,metric,records,column):
        values = floats(r[column] for r in records)
        finite = values[np.isfinite(values)]
        means = []
        for block,group_rows in itertools.groupby(records,key=lambda r:int(r['block'])):
            rows = list(group_rows)
            x = floats(r[column] for r in rows)
            good = x[np.isfinite(x)]
            means.append(average(good))
            block_rows.append(dict(group=group,metric=metric,block=block,frames=len(x),
                                   defined=len(good),start_step=rows[0]['step'],
                                   end_step=rows[-1]['step'],value=average(good)))
        finite_blocks = floats(means)
        finite_blocks = finite_blocks[np.isfinite(finite_blocks)]
        early = average(values[:len(values)//2])
        late = average(values[len(values)//2:])
        metrics.append(dict(group=group,metric=metric,value=average(finite),frames=len(values),
              defined=len(finite),start_step=records[0]['step'],end_step=records[-1]['step'],
              blocks_defined=len(finite_blocks),block_sd=float(finite_blocks.std(ddof=1))
              if len(finite_blocks)>1 else None,late_minus_early=late-early
              if early is not None and late is not None else None,
              maximum=float(finite.max()) if len(finite) else None))

    for metric in (*METRICS,*SPATIAL):
        group = 'spatial' if metric in SPATIAL else 'observed'
        reduce_series(group,metric,snap,metric)
    predictions=defaultdict(list)
    for r in table(path/'snapshot_predictions.csv'):
        predictions[r['model']].append(r)
    for model, records in predictions.items():
        for metric in ('branching','predicted_giant','prediction_minus_observed'):
            reduce_series('snapshot_'+model,metric,records,metric)
    refs = defaultdict(list)
    for r in table(path/'null.csv'):
        refs[r['model'],r['metric']].append(r)
    for (model,metric), rows in refs.items():
        need([int(r['step']) for r in rows]==steps,'null output missed a frame')
        for group,column in [(model,'null_mean'),('observed_minus_'+model,'delta')]:
            reduce_series(group,metric,rows,column)
        reduce_series(model+'_MC',metric,rows,'mc_se')
        diagnostic.append(dict(model=model,metric=metric,frames=len(rows),
             audit_frames=sum(int(r['audit']) for r in rows),
             precision_unresolved=sum(int(r['precision_unresolved']) for r in rows),
             audit_precision_unresolved=sum(int(r['precision_unresolved']) for r in rows if r['audit']=='1'),
             mixing_warning=sum(int(r['mixing_warning']) for r in rows),
             audit_mixing_warning=sum(int(r['mixing_warning']) for r in rows if r['audit']=='1'),
             draws=sum(int(r['draws']) for r in rows),
             defined_draws=sum(int(r['defined_draws']) for r in rows),
             max_draws=max(int(r['draws']) for r in rows),
             attempted=sum(int(r['attempted']) for r in rows),
             accepted=sum(int(r['accepted']) for r in rows),
             failed_draws=sum(int(r['failed']) for r in rows),
             first_initial_edge_overlap=average(r['first_initial_edge_overlap'] for r in rows),
             second_initial_edge_overlap=average(r['second_initial_edge_overlap'] for r in rows)))
    need(set(refs)==set(itertools.product(('A','B'),METRICS)),'incomplete null columns')
    save(path/'history_metrics.csv',metrics)
    save(path/'blocks.csv',block_rows)
    save(path/'null_diagnostics.csv',diagnostic)


def summarize(rows,keys,fields):
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in keys)].append(row)
    for key,items in sorted(groups.items()):
        for field in fields:
            yield dict(zip(keys,key),statistic=field,history_count=len(items),
                       **uncertainty(r[field] for r in items))


def distribution_tables(by_history):
    history_rows,grouped = [],defaultdict(dict)
    for key,path in by_history.items():
        sums = Counter()
        frames = {}
        for r in table(path/'histograms.csv'):
            k = r['model'],r['quantity'],int(r['size'])
            block = (*k[:2],r['block'])
            n = int(r['frames_defined'])
            need(n>0 and frames.get(block,n)==n,'histogram exposure differs')
            frames[block] = n
            sums[k] += float(r['mean_probability'])*n
        denom = Counter()
        for (model,quantity,_),n in frames.items():
            denom[model,quantity]+=n
        for (model,quantity,size),weighted in sums.items():
            n = denom[model,quantity]
            history_rows.append(dict(system=key[0],replica=key[1],model=model,quantity=quantity,
                                      size=size,probability=weighted/n,defined_frames=n))
        for group,n in denom.items():
            grouped[(key[0], *group)][key[1]] = (
                n,{size:weighted/n for (model,quantity,size),weighted in sums.items()
                   if (model,quantity)==group})
    summaries = []
    for (system,model,quantity),by_replica in sorted(grouped.items()):
        for size in sorted({s for _,h in by_replica.values() for s in h}):
            values = [h.get(size,0.) for _,h in by_replica.values()]
            exposure = [n for n,_ in by_replica.values()]
            summaries.append(dict(system=system,model=model,quantity=quantity,size=size,
                                  frames_min=min(exposure),frames_max=max(exposure),**uncertainty(values)))
    return history_rows,summaries


def joint_tables(jobs,by_history):
    joint,occupancies,by_system = [],[],defaultdict(dict)
    for job in jobs:
        path = by_history[job['system'],job['replica']]
        observed = Counter()
        for row in table(path/'joint.csv'):
            key = tuple(int(row[x]) for x in ('F','b_inter','k'))
            observed[key]+=int(row['count'])
        total = job['stars']*job['matched_frames']
        need(sum(observed.values())==total,'joint counts differ from matched frames')
        identity = dict(system=job['system'],replica=job['replica'])
        by_system[job['system']][job['replica']] = {k:v/total for k,v in observed.items()}
        for (F,b,k),n in sorted(observed.items()):
            joint.append(dict(**identity,F=F,b_inter=b,k=k,count=n,probability=n/total,
                              matched_frames=job['matched_frames']))
        all_remaining = sum(F*n for (F,b,k),n in observed.items())
        p = sum(b*n for (F,b,k),n in observed.items())/all_remaining if all_remaining else None
        for F in sorted({F for F,_,_ in observed}):
            select = {key:n for key,n in observed.items() if key[0]==F}
            support = sum(select.values())
            mu = sum(b*n for (_,b,_),n in select.items())/support
            var = sum((b-mu)**2*n for (_,b,_),n in select.items())/support
            occupancies.append(dict(**identity,F=F,star_frame_support=support,mean_inter=mu,
                  mean_degree=sum(k*n for (_,_,k),n in select.items())/support,
                  occupied_given_F=mu/F if F else None,
                  common_p=p,occupancy_minus_common_p=mu/F-p if F and p is not None else None,
                  variance_inter=var,binomial_variance=F*p*(1-p) if p is not None else None))
    probabilities=[]
    for system,refs in sorted(by_system.items()):
        for F,b,k in sorted({key for counts in refs.values() for key in counts}):
            probabilities.append(dict(system=system,F=F,b_inter=b,k=k,
                                      **uncertainty(h.get((F,b,k),0) for h in refs.values())))
    return joint,occupancies,probabilities


def contrasts(jobs,history_metrics,history_predictions):
    """Reuse E1 labels for contrasts within the two central kinetic series."""
    families = {(job['system'],job['replica']):job['e1_family'] for job in jobs}
    eligible = {job['system'] for job in jobs if job['system'].startswith('F04_N010_RP080_')
                and (job['Ea']==4 or job['Ee']==8)}
    paired = defaultdict(dict)
    for r in history_metrics:
        if r['system'] in eligible and not r['group'].endswith('_MC'):
            paired[r['group'],r['metric']][r['system'],families[r['system'],r['replica']]] = r['value']
    for r in history_predictions:
        if r['system'] in eligible:
            paired[r['sample'],r['model']+'_predicted_giant'][
                r['system'],families[r['system'],r['replica']]] = r['predicted_giant']
    rows = []
    summary = []
    for (group,metric),values in sorted(paired.items()):
        for system in sorted(eligible-{FIXED}):
            names = sorted({family for s,family in values if s==system}
                           &{family for s,family in values if s==FIXED})
            need(len(names)==3,'central conditions do not have matching E1 families')
            diffs = []
            for family in names:
                a,b = floats([values[system,family],values[FIXED,family]])
                delta = numeric(a-b)
                diffs.append(delta)
                rows.append(dict(system=system,baseline=FIXED,e1_family=family,
                                 group=group,metric=metric,delta=delta))
            summary.append(dict(system=system,baseline=FIXED,group=group,metric=metric,
                                matched_families=len(names),**uncertainty(diffs)))
    return rows,summary


def sealed_publication(identity):
    prefix = 'publication-'+hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()[:16]
    for folder in sorted(OUT.glob(prefix+'-*')):
        marker=folder/'complete.json'
        if marker.is_file():
            rec=read(marker)
            if rec['identity']==identity and all((folder/name).is_file()
                    and digest(folder/name)==sha for name,sha in rec['outputs'].items()):
                return folder,True
    for attempt in range(1,100000):
        folder=OUT/f'{prefix}-{attempt:05d}'
        try:
            folder.mkdir()
            return folder,False
        except FileExistsError:
            continue
    raise ValueError('publication attempt limit')


def publish(jobs,ready,config):
    by_history = {(job['system'],job['replica']):ready[label(job)] for job in jobs}
    identity = dict(configuration=config,
                    histories={label(job):digest(ready[label(job)]/'complete.json') for job in jobs})
    output,complete = sealed_publication(identity)
    if complete:
        return output/'report.md'
    with (output/'publication.log').open('x') as log:
        try:
            reduce_all(output,jobs,by_history,config,log)
            products={str(p.relative_to(output)):digest(p) for p in sorted(output.rglob('*'))
                      if p.is_file() and p.name!='publication.log'}
            atomic_json(output/'complete.json',dict(identity=identity,outputs=products))
        except Exception:
            traceback.print_exc(file=log)
            raise RuntimeError(f'publication failed: {output}/publication.log')
    return output/'report.md'


def reduce_all(output,jobs,by_history,config,log):
    def combined(name):
        for (system,rep),path in by_history.items():
            for record in table(path/name):
                yield dict(system=system,replica=rep,**record)

    histories=[dict(**{k:j[k] for k in ('system','replica','f','N','density','Ee','Ea','stars',
                        'atoms','permanent_bonds','e1_family','qualification','history_sha256',
                        'receipt_sha256','start','end','matched_frames')},
                    box_x=j['bounds'][1]-j['bounds'][0],box_y=j['bounds'][3]-j['bounds'][2],
                    box_z=j['bounds'][5]-j['bounds'][4],matched_stride_steps=100000,
                    attempt=str(by_history[j['system'],j['replica']])) for j in jobs]
    save(output/'histories.csv',histories)
    metrics = list(combined('history_metrics.csv'))
    prediction = list(combined('predictions.csv'))
    finite = list(combined('analytical_finite.csv'))
    diagnostic = list(combined('null_diagnostics.csv'))
    save(output/'history_metrics.csv',metrics)
    save(output/'history_predictions.csv',prediction)
    save(output/'history_analytical_finite.csv',finite)
    save(output/'null_diagnostics.csv',diagnostic)
    save(output/'temporal_blocks.csv',combined('blocks.csv'))
    sys_metrics = list(summarize(metrics,('system','group','metric'),('value','block_sd','late_minus_early')))
    sys_pred = list(summarize(prediction,('system','sample','model'),
                              ('conversion','branching','u','predicted_giant','observed_largest',
                               'observed_on_defined_frames','prediction_minus_observed')))
    save(output/'system_metrics.csv',sys_metrics)
    save(output/'system_predictions.csv',sys_pred)
    save(output/'system_analytical_finite.csv',summarize(finite,('system','sample','model','size'),
         ('star_mass_per_vertex','number_per_vertex','star_weighted_finite','number_weighted_finite',
          'total_finite_star_mass','total_finite_number_density','unresolved_star_mass','unresolved_number_density')))
    history_dist,system_dist = distribution_tables(by_history)
    save(output/'history_distributions.csv',history_dist)
    save(output/'system_distributions.csv',system_dist)
    joint,occ,prob = joint_tables(jobs,by_history)
    save(output/'history_joint.csv',joint)
    save(output/'system_joint.csv',prob)
    save(output/'history_occupancy_given_F.csv',occ)
    save(output/'system_occupancy_given_F.csv',summarize(occ,('system','F'),
         ('occupied_given_F','occupancy_minus_common_p','mean_inter','mean_degree','variance_inter','binomial_variance')))
    functional = {}
    _, r7_counts, _, _ = references()
    sizes = Counter()
    for r in occ:
        sizes[r['system'],r['replica']] += r['star_frame_support']
        functional[r['system'],r['replica'],r['F']] = r['star_frame_support']
    capacity_rows = []
    for job in jobs:
        sid,rep,f = job['system'],job['replica'],job['f']
        old=r7_counts[sid,rep,'intrastar_bonds']
        for k in range(f+1):
            n=functional.get((sid,rep,k),0)
            n7=old.get((f-k)//2,0) if (f-k)%2==0 else 0
            capacity_rows.append(dict(system=sid,replica=rep,F=k,
                 matched_count=n,matched_probability=n/sizes[sid,rep],
                 R7_count=n7,R7_probability=n7/sum(old.values())))
    save(output/'history_capacity_distribution.csv',capacity_rows)
    save(output/'system_capacity_distribution.csv',summarize(capacity_rows,('system','F'),
                                                            ('matched_probability','R7_probability')))
    pooled = {(r['system'],r['replica'],r['model'],r['sample']):r for r in prediction}
    pooling = []
    for job,model in itertools.product(jobs,MODELS):
        sid,rep=job['system'],job['replica']
        for metric in ('branching','predicted_giant','prediction_minus_observed'):
            before,after,mean = floats(pooled[sid,rep,model,sample][metric] for sample in SAMPLES)
            pooling.append(dict(system=sid,replica=rep,model=model,metric=metric,
                                matched_pool_minus_R7_pool=numeric(after-before),
                                snapshot_mean_minus_matched_pool=numeric(mean-after)))
    save(output/'history_pooling_contrasts.csv',pooling)
    save(output/'system_pooling_contrasts.csv',summarize(pooling,('system','model','metric'),
                           ('matched_pool_minus_R7_pool','snapshot_mean_minus_matched_pool')))
    matched,matched_summary = contrasts(jobs,metrics,prediction)
    save(output/'paired_E1_history_contrasts.csv',matched)
    save(output/'paired_E1_system_contrasts.csv',matched_summary)

    _,_,r3,r4 = references()
    save(output/'R3_R4_comparison.csv',(dict(system=system,replica=rep,
          r3_occupied=r3[system,rep]['occupied_fraction'],r3_largest=r3[system,rep]['largest_fraction'],
          **{f'r4_{name}':value for name,value in r4[system,rep].items()
             if name not in ('system_id','replica')}) for system,rep in by_history))
    # Carry the published architecture controls and comparison observables into the release.
    arch = R7/'architecture'
    extra = {(r['system'],r['replica']):r for r in table(arch/'clustering/history_extra.csv')}
    save(output/'R7c_comparison.csv',(dict(row,**{k:v for k,v in
            extra[row['system'],row['replica']].items() if k not in ('system','replica')})
            for row in table(arch/'history.csv')))
    report(output,jobs,sys_metrics,sys_pred,diagnostic,config['settings'])

    figures = output/'figures'
    figures.mkdir()
    template = (HERE/'figure.py').read_text()
    for name in FIGURES:
        script = figures/f'{name}.py'
        script.write_text(template.replace('FIGURE = None',f'FIGURE = {name!r}'))
        subprocess.run([sys.executable,str(script)],stdout=log,stderr=log,check=True)
        for suffix in ('pdf','png'):
            need(script.with_suffix('.'+suffix).is_file(),f'missing rendered figure {name}.{suffix}')


def report(output,jobs,metrics,predictions,diagnostics,settings):
    system_ids = sorted({j['system'] for j in jobs})
    def fmt(x):
        return f'{x:.4g}' if x is not None else '—'

    m = {(r['system'],r['group'],r['metric'],r['statistic']):r['mean'] for r in metrics}
    p = {(r['system'],r['sample'],r['model'],r['statistic']):r['mean'] for r in predictions}
    content = ['# R9 network connectivity and periodic wrapping','',
        f'{len(jobs)} independent production histories across {len(system_ids)} systems. '
        f'{sum(j["matched_frames"] for j in jobs):,} synchronized bead/topology snapshots. '
        'The matched sampling starts 1,000 τ after each production origin.',
        '', '## Observed connectivity and analytical predictions','',
        '| System | Largest | FS total | FS inter | FS distinct | Heterogeneous | Configuration model |',
        '|---|---:|---:|---:|---:|---:|---:|']
    for system in system_ids:
        values = [m[system,'observed','largest_fraction','value'],
                  *(p[system,'matched_snapshot_mean',model,'predicted_giant'] for model in MODELS)]
        content.append('| '+system+' | '+' | '.join(map(fmt,values))+' |')
    content.extend(['','The analytical columns average defined frame-level predictions within a '
        'history, then weight histories equally. R7 pooled and matched pooled estimates are '
        'available in the prediction tables. Compare the latter two matched estimates to '
        'identify the contribution of nonlinearity. One-child-degenerate branching rows are '
        'excluded from giant estimates and remain explicit in the history CSV.',
        '', '## Finite-box periodic winding','',
        '| System | Any axis | All axes | Mean maximum component rank | Wrapping star fraction | Full graph any axis |',
        '|---|---:|---:|---:|---:|---:|'])
    for system in system_ids:
        values = [m[system,'spatial',key,'value'] for key in
                  ('wrap_any','wrap_xyz','max_rank','wrapping_fraction','full_wrap_any')]
        content.append('| '+system+' | '+' | '.join(map(fmt,values))+' |')
    content.extend(['', 'All-axis wrapping pools direction flags across components. '
        'The maximum rank describes the strongest integer-span dimension of any single '
        'component. Those statistics answer different questions. Full-graph results include '
        'intrastar winding loops after contraction of the permanent backbone.',
        '', '## Graph-only random references','',
        '| System | Largest observed minus A | Largest observed minus B | Clustering observed minus A | Clustering observed minus B |',
        '|---|---:|---:|---:|---:|'])
    for system in system_ids:
        values = [m[system,'observed_minus_'+model,key,'value'] for key in
                  ('largest_fraction','clustering') for model in ('A','B')]
        content.append('| '+system+' | '+' | '.join(map(fmt,values))+' |')
    content.extend(['',f"Null draws start at {settings['draws']} per snapshot. Audit and recovery "
                    f"can request up to {settings['max_draws']} draws. Audit frames use the first, "
                    'middle and last saved bead snapshots of r001 for every system.'])
    for model in ('A','B'):
        subset=[r for r in diagnostics if r['model']==model]
        def total(key):
            return sum(int(r[key]) for r in subset)
        content.extend(['',f"Null {model} had {total('audit_precision_unresolved')} audit "
           f"frame–metric precision flags and {total('audit_mixing_warning')} audit "
           f"frame–metric mixing flags. Across all frames the corresponding counts are "
           f"{total('precision_unresolved')} and {total('mixing_warning')}. Flags remain "
           "in the tables and limit interpretation."])
    content.extend(['','Between-history intervals use independent production histories. Contiguous '
        'block SD and half-record shifts describe temporal variation. The per-frame MC diagnostics '
        'describe graph-sampling variation and supply no extra simulation degrees of freedom.',
        '', 'The observed nonwrapping-cluster distributions and the R4-style exclusion of one '
        'largest cluster are both retained. Number- and star-weighted conventions are explicit. '
        'Analytical finite-component tables retain omitted probability and number density.',
        '', 'Results concern finite periodic boxes. Original preparation qualifications, including '
        'the N=40 slow-mode uncertainty, are listed in histories.csv. Full methods, validation '
        'criteria and model limitations accompany the implementation README.'])
    (output/'report.md').write_text('\n'.join(content)+'\n')
    (output/'methods.md').write_text((HERE/'README.md').read_text())

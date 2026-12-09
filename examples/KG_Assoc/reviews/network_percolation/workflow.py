"""Unattended R9 launcher and authenticated per-history inputs."""
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
import csv
import fcntl
import json
from pathlib import Path
import runpy
import struct
import signal
import shutil
from threading import Event
import subprocess
import sys
import time
import traceback

import numpy as np

HERE = Path(__file__).resolve().parent
REVIEWS = HERE.parent
REPO = HERE.parents[3]
DATA = REPO/'data'
OUT = DATA/'analysis/topology/network_percolation_v1'
R7 = DATA/'analysis/topology/network_topology_v1'
R3 = runpy.run_path(str(REVIEWS/'bond_network_rheology/ANALYZE.txt'))
COMMON = runpy.run_path(str(REVIEWS/'scattering_detailed_q/R5B.txt'))
digest, signature, need = (R3[key] for key in ('digest','signature','need'))
atomic_json, fresh_attempt = (COMMON[key] for key in ('atomic_json','fresh_attempt'))
STOP = Event()
PRODUCTS = ('snapshots.csv','null.csv','wrapping_components.csv','lattice.csv.gz','joint.csv',
            'histograms.csv','predictions.csv','snapshot_predictions.csv','analytical_finite.csv',
            'history_metrics.csv','blocks.csv','null_diagnostics.csv','stdout.log','stderr.log')


def table(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def read(path):
    return json.loads(path.read_text())


def save(path, records, fields=None):
    records = iter(records)
    first = next(records,None)
    need(first is not None or fields is not None,f'empty output: {path}')
    with path.open('x',newline='') as stream:
        output = csv.DictWriter(stream,fieldnames=fields or list(first),lineterminator='\n')
        output.writeheader()
        if first is not None:
            output.writerow(first)
        output.writerows(records)


def bind(path, sha, pinned):
    need(path.is_file() and digest(path)==sha,f'authenticated table changed: {path}')
    pinned[str(path.relative_to(REPO))] = sha


def read_bead_layout(path, start, end):
    with path.open('rb') as stream:
        magic,version,atoms,bonds,*bounds = struct.unpack('<16sIQQ6d',stream.read(84))
        need(magic==b'KG_BEADS_BIN_V2\0' and version==2 and atoms>0 and atoms>bonds,
             f'invalid bead header: {path}')
        header, stride = 84+12*atoms+8*bonds,20+12*atoms
        n = (end-start)//100000
        need(path.stat().st_size==header+n*stride,f'bead file size differs: {path}')
        for index in (0,n-1):
            stream.seek(header+stride*index)
            marker,step,t = struct.unpack('<Iqd',stream.read(20))
            need(marker==0x4652414d and step==start+(index+1)*100000 and abs(t-step*.01)<1e-8,
                 f'bead endpoint differs: {path}')
    lengths = [bounds[k+1]-bounds[k] for k in (0,2,4)]
    need(np.isfinite(lengths).all() and min(lengths)>3,f'invalid bead box: {path}')
    return dict(atoms=atoms,permanent_bonds=bonds,bounds=bounds,matched_frames=n)


def inputs():
    authority = REVIEWS/'scientific_dataset'
    hashes = {path:sha for sha,path in (line.split() for line in
              (authority/'MANIFESTS.sha256').read_text().splitlines())}
    pinned = {}
    for name in ('systems.csv','trajectories.csv','evidence.csv'):
        path = DATA/'manifests'/name
        bind(path,hashes['manifests/'+name],pinned)
    for name in ('CLOSURE.md','MANIFESTS.sha256'):
        path = authority/name
        pinned[str(path.relative_to(REPO))] = digest(path)
    systems = {row['system_id']:row for row in table(DATA/'manifests/systems.csv')
               if row['category']=='associating'}
    marker = R7/'summaries/complete.json'
    published = read(marker)
    pinned[str(marker.relative_to(REPO))] = digest(marker)
    for name in ('static_histories.csv','history_distributions.csv','temporal_blocks.csv'):
        bind(R7/'summaries'/name,published['files'][name],pinned)
    r7_manifest = R7/'static/run_manifest.json'
    static = read(r7_manifest)['configuration']
    need(static['mode']=='production' and static['stride']==20,'unexpected R7 static grid')
    pinned[str(r7_manifest.relative_to(REPO))] = digest(r7_manifest)
    jobs7 = {r['history_sha256']:r for r in static['inputs']}
    r3 = DATA/'analysis/topology/association_network_v1'
    r4 = DATA/'analysis/topology/cluster_distributions_v1'
    paths = {'r3':r3/'history.csv','r3_clusters':r3/'components.csv',
             'r4':r4/'history_metrics.csv','r4_clusters':r4/'history_distributions.csv'}
    for key,path in paths.items():
        bind(path,static['reference_hashes'][key],pinned)
    a = R7/'architecture'
    for folder in (a,a/'clustering'):
        path = folder/'provenance.json'
        pinned[str(path.relative_to(REPO))] = digest(path)
    for name in ('geometry.csv','history.csv'):
        path = a/name
        pinned[str(path.relative_to(REPO))] = digest(path)
    path = a/'clustering/history_extra.csv'
    pinned[str(path.relative_to(REPO))] = digest(path)
    geometry = {(r['system'],r['replica']):r for r in table(a/'geometry.csv')}
    approved_ids = set(published['histories']['static'])
    rows = [r for r in table(DATA/'manifests/trajectories.csv') if r['category']=='associating']
    expected = {(system,rep) for system in systems for rep in ('r001','r002','r003')}
    need(len(systems)==15 and len(rows)==45 and
         {(r['system_id'],r['replica']) for r in rows}==expected and
         set(jobs7)==approved_ids=={r['history_sha256'] for r in rows},
         'campaign/R7 history scope differs')
    jobs = []
    for row in rows:
        key = row['system_id'],row['replica']
        folder = DATA/row['canonical_directory']
        need(folder.resolve()==Path(row['original_directory']),f'canonical path changed: {folder}')
        receipt = folder/'validated.json'
        need(digest(receipt)==row['receipt_sha256'],f'production receipt changed: {folder}')
        sealed = read(receipt)
        ident = row['history_sha256']
        r7 = jobs7[ident]
        need(sealed['identity']['history_sha256']==ident and
             r7['receipt_sha256']==row['receipt_sha256'],f'history identity differs: {folder}')
        start,end = int(row['start_step']),int(row['end_step'])
        need(end-start==100000000 and float(row['timestep'])==.01
             and row['completion']=='uninterrupted_complete' and row['numerical_validation']=='valid',
             f'unexpected production grid or status: {folder}')
        box = read_bead_layout(folder/'run.beads.bin', start, end)
        initial = Path(row['production_initialization'])
        need(digest(initial)==row['initialization_sha256'],f'initialization identity differs: {initial}')
        initial_bounds = {}
        with initial.open() as stream:
            for line in stream:
                tokens = line.split()
                for axis in 'xyz':
                    if len(tokens)==4 and tokens[-2:]==[axis+'lo',axis+'hi']:
                        initial_bounds[axis]=[float(x) for x in tokens[:2]]
                if len(initial_bounds)==3:
                    break
        need(box['bounds']==[v for axis in 'xyz' for v in initial_bounds.get(axis,[])],
             f'bead box differs from accepted initialization: {initial}')
        strings = json.loads(row['output_sha256'])
        bindings = {}
        for name in ('run.beads.bin','run.topology'):
            path = folder/name
            info = sealed['numerical']['endpoint']['files'][name]
            need(path.is_file() and not path.is_symlink() and path.stat().st_size==info['size']
                 and strings[name]==info['sha256']==sealed['output_sha256'][str(path.resolve())],
                 f'closure payload differs: {path}')
            bindings[name] = dict(info, stat=list(signature(path)))
        with (folder/'run.topology').open() as stream:
            header=stream.readline().strip()
            first=stream.readline().split()
            need(header=='# FRAME step time active_pairs; pairs: atom_i atom_j molecule_i molecule_j'
                 and len(first)==4 and first[0]=='FRAME' and int(first[1])==start+10000
                 and abs(float(first[2])-(start+10000)*.01)<=1e-8,
                 f'bad topology header or first clock: {folder}')
        f = int(systems[key[0]]['functionality'])
        n = int(systems[key[0]]['arm_length'])
        stars = int(r7['stars'])
        need(box['permanent_bonds']==f*n*stars and int(r7['functionality'])==f,
             f'permanent topology counts differ: {folder}')
        if key in geometry:
            g = geometry[key]
            bounds = box['bounds']
            need(int(g['stars'])==stars and int(g['beads'])==box['atoms'] and
                 all(abs(float(g['box_'+axis])-(bounds[i+1]-bounds[i]))<1e-9
                     for i,axis in zip((0,2,4),'xyz')),f'R7c geometry differs: {folder}')
        jobs.append(dict(system=key[0],replica=key[1],folder=str(folder),f=f,N=n,
                         density=float(systems[key[0]]['polymer_density']),
                         Ee=float(systems[key[0]]['Ee']),Ea=float(systems[key[0]]['Ea']),stars=stars,
                         e1_family=row['e1_family'],qualification=row['scientific_qualification'],
                         start=start,end=end,history_sha256=ident,receipt_sha256=row['receipt_sha256'],
                         inputs=bindings,**box))
    return jobs,pinned


def settings(args):
    need(1<=args.workers<=8 and 4<=args.draws<=args.max_draws<=128 and
         args.draws%2==args.max_draws%2==0 and 2<=args.cluster_cutoff<=256 and
         1<=args.burn<=100 and 1<=args.spacing<=100 and
         1<=args.rejection_limit<=100000 and 0<args.mc_tolerance<1 and
         0<=args.seed<2**64,'invalid execution configuration')
    return {key:getattr(args,key) for key in ('draws','max_draws','cluster_cutoff','burn',
                                              'spacing','rejection_limit','mc_tolerance','seed')}


def source_hashes():
    dependencies = [*HERE.glob('*.py'),*HERE.glob('*.hpp'),*HERE.glob('*.cpp'),HERE/'launch.sh',
                    REVIEWS/'network_topology/GRAPH.txt',REVIEWS/'bond_network_rheology/ANALYZE.txt',
                    REVIEWS/'scattering_detailed_q/R5B.txt']
    return {str(p.relative_to(REPO)):digest(p) for p in sorted(dependencies)}


def label(job):
    return job['system']+'/'+job['replica']


def completed(job,config,verify=True):
    parent = OUT/'histories'/label(job)
    need(parent.resolve()==parent,f'redirected history output {parent}')
    for path in sorted(parent.glob('attempt-*'),reverse=True):
        marker = path/'complete.json'
        if path.is_symlink() or marker.is_symlink() or not marker.is_file():
            continue
        try:
            rec = read(marker)
            started = path/'started.json'
            if (rec['job']==job and rec['configuration']==config and started.is_file()
                and (not verify or digest(started)==rec['started_sha256']) and
                set(rec['products'])==set(PRODUCTS) and all(
                    (path/name).is_file() and not (path/name).is_symlink() and
                    (path/name).stat().st_size==info['bytes'] and
                    (not verify or digest(path/name)==info['sha256'])
                    for name,info in rec['products'].items())):
                return path
        except (OSError,ValueError,TypeError,KeyError):
            continue
    return None


def build():
    where = fresh_attempt(OUT/'build')
    tool = where/'scanner'
    command = ['g++','-std=c++17','-O3','-Wall','-Wextra',str(HERE/'scan.cpp'),'-o',str(tool),'-lz']
    with (where/'build.log').open('x') as out:
        subprocess.run(['g++','--version'],stdout=out,stderr=out,check=True)
        subprocess.run(command,stdout=out,stderr=out,check=True)
    identity = dict(command=command,executable_sha256=digest(tool),log_sha256=digest(where/'build.log'))
    atomic_json(where/'complete.json',identity)
    return tool,identity


def process(job,config,tool,build_identity):
    from results import analyze_history

    path = fresh_attempt(OUT/'histories'/label(job))
    settings = config['settings']
    folder = Path(job['folder'])
    seed = int(job['history_sha256'][:16],16)^settings['seed']
    args = [tool,folder/'run.beads.bin',folder/'run.topology',job['start'],job['end'],job['stars'],
            job['f'],settings['draws'],settings['max_draws'],settings['rejection_limit'],
            settings['burn'],settings['spacing'],settings['mc_tolerance'],seed,int(job['replica']=='r001')]
    args = list(map(str,args))
    atomic_json(path/'started.json',dict(command=args,job=job,configuration=config,build=build_identity))
    start = time.monotonic()
    try:
        # Closure authenticates the bytes. Pin each new history once before its reader consumes them.
        for name,info in job['inputs'].items():
            need(not STOP.is_set(),'interrupted before scan')
            source=folder/name
            need(list(signature(source))==info['stat'] and digest(source)==info['sha256']
                 and list(signature(source))==info['stat'],f'raw bytes differ: {source}')
        need(not STOP.is_set(),'interrupted before scan')
        with (path/'stdout.log').open('x') as out, (path/'stderr.log').open('x') as err:
            with subprocess.Popen(args,cwd=path,stdout=out,stderr=err) as child:
                while child.poll() is None:
                    if STOP.wait(.5):
                        child.terminate()
                        try:
                            child.wait(timeout=5)
                        except subprocess.TimeoutExpired:
                            child.kill()
                        raise RuntimeError('interrupted during scan')
                if child.returncode:
                    raise subprocess.CalledProcessError(child.returncode,args)
        need(not STOP.is_set(),'interrupted before reduction')
        need(all(list(signature(folder/name))==info['stat'] for name,info in job['inputs'].items()),
             'input changed during scan')
        need(digest(tool)==build_identity['executable_sha256'],'scanner changed during scan')
        analyze_history(path,job,settings['cluster_cutoff'])
        products = {name:dict(bytes=(path/name).stat().st_size,sha256=digest(path/name))
                    for name in PRODUCTS}
        atomic_json(path/'complete.json',dict(job=job,configuration=config,products=products,
                    started_sha256=digest(path/'started.json'),seconds=time.monotonic()-start))
        return path
    except Exception as error:
        (path/'failure.log').write_text(traceback.format_exc())
        raise RuntimeError(f'{label(job)} | {path} | {error}') from error


def status():
    manifest = OUT/'run_manifest.json'
    if not manifest.is_file():
        print(f'No R9 run at {OUT}')
        return
    config = read(manifest)['configuration']
    total=0
    for job in config['jobs']:
        path=completed(job,config['analysis'],verify=False)
        if path:
            total+=1
        else:
            parent = OUT/'histories'/label(job)
            latest = sorted(parent.glob('attempt-*'))[-1:]
            print(f'pending {label(job)}',*latest)
    print(f'{total}/{len(config["jobs"])} history receipts present and size-checked')
    for publication in sorted(OUT.glob('publication-*/complete.json')):
        print(f'Published {publication.parent/"report.md"}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument('--check',action='store_true')
    modes.add_argument('--status',action='store_true')
    parser.add_argument('--workers',type=int,default=3)
    parser.add_argument('--draws',type=int,default=10)
    parser.add_argument('--max-draws',type=int,default=40)
    parser.add_argument('--rejection-limit',type=int,default=4096)
    parser.add_argument('--burn',type=int,default=8)
    parser.add_argument('--spacing',type=int,default=2)
    parser.add_argument('--mc-tolerance',type=float,default=.02)
    parser.add_argument('--cluster-cutoff',type=int,default=96)
    parser.add_argument('--seed',type=int,default=970712)
    args = parser.parse_args()
    if args.status:
        status()
        return 0
    config_settings = settings(args)
    jobs,pinned = inputs()
    config = dict(settings=config_settings,inputs=pinned,sources=source_hashes())
    payload = dict(jobs=jobs,analysis=config)
    print(f'R9 | {len(jobs)} histories | {sum(j["matched_frames"] for j in jobs)} matched frames | '
          f'{args.draws}–{args.max_draws} draws | {args.workers} workers',flush=True)
    if args.check:
        need(shutil.which('g++') is not None,'g++ is unavailable')
        available = shutil.disk_usage(OUT.parent).free/2**30
        print(f'{available:.1f} GiB free under {OUT.parent}')
        for j in jobs:
            print(label(j),j['matched_frames'],Path(j['folder']))
        return 0
    need(OUT.resolve()==OUT,'redirected R9 output')
    OUT.mkdir(exist_ok=True)
    with (OUT/'.run.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        manifest = OUT/'run_manifest.json'
        if manifest.is_file():
            need(read(manifest)['configuration']==payload,
                 'configuration differs from existing run; preserve and explicitly archive that run before changing it')
        else:
            atomic_json(manifest,dict(configuration=payload,
                         starting_git=subprocess.check_output(['git','rev-parse','HEAD'],
                                                              cwd=REPO,text=True).strip()))
        ready,missing = {},[]
        for job in jobs:
            path=completed(job,config)
            if path:
                ready[label(job)]=path
                print(f'reuse {label(job)}',flush=True)
            else:
                missing.append(job)
        if missing:
            need(source_hashes()==config['sources'],'source changed before build')
            tool,identity=build()
            print(f'CPU scanner | {tool}',flush=True)
            previous = signal.signal(signal.SIGTERM,lambda *_: STOP.set())
            try:
                with ThreadPoolExecutor(max_workers=args.workers) as pool:
                    pending=iter(missing)
                    queued={}
                    def next_job():
                        if not STOP.is_set():
                            job=next(pending,None)
                            if job:
                                queued[pool.submit(process,job,config,tool,identity)]=job
                    for _ in range(args.workers):
                        next_job()
                    try:
                        while queued and not STOP.is_set():
                            future=next(as_completed(queued))
                            job=queued.pop(future)
                            try:
                                ready[label(job)]=future.result()
                                print(f'{len(ready)}/{len(jobs)} complete | {label(job)}',flush=True)
                            except Exception as error:
                                print(f'failed {error}',file=sys.stderr,flush=True)
                            next_job()
                    except KeyboardInterrupt:
                        STOP.set()
            finally:
                signal.signal(signal.SIGTERM,previous)
        if len(ready)!=len(jobs):
            print(f'{len(ready)}/{len(jobs)} complete. Rerun to retry incomplete histories.',file=sys.stderr)
            return 1
        need(source_hashes()==config['sources'],'source changed during run')
        from results import publish
        print(publish(jobs,ready,config),flush=True)
    return 0


if __name__=='__main__':
    # results imports these path and I/O definitions without reloading campaign metadata.
    sys.modules['workflow']=sys.modules[__name__]
    try:
        raise SystemExit(main())
    except (OSError,ValueError,TypeError,RuntimeError,KeyError,struct.error,subprocess.SubprocessError) as error:
        print(f'R9 stopped | {error}',file=sys.stderr)
        raise SystemExit(1)

"""Read and bind R10's derived CSV inputs. No production files are opened."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
DATA = REPO / 'data'
ANALYSIS = DATA / 'analysis'
OUT = ANALYSIS / 'dynamics/dynamical_scaling_v1'
R1 = 'rheology/exploratory_v1'
R2 = 'rheology/green_kubo_v1'
R3 = 'dynamics/bond_kinetics_v1'
NETWORK = 'topology/association_network_v1'
R4 = 'dynamics/com_transport_v1'
R5 = 'dynamics/com_self_scattering_v1'
PARTNER = 'dynamics/partner_persistence_v1'
R5B = 'dynamics/com_self_scattering_detailed_q_v1'
R7 = 'topology/network_topology_v1/summaries'
R8 = 'dynamics/molecular_conformations_v1/summaries'
DILUTE = 'dynamics/dilute_star_reference/analysis/v1/campaign-b2a7b25d4bb40d75-001'
MEMORY = 'dynamics/molecular_conformations_v1/r8c_reassociation_memory_v1/attempt-6gr9i69i'
R9 = 'topology/network_percolation_v1/closure_v1/attempt-ph0p86qz'
REPLICAS = ('r001', 'r002', 'r003')
CENTER = 'F04_N010_RP080'
BASE = f'{CENTER}_EE08_EA04'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    sha = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            sha.update(chunk)
    return sha.hexdigest()


def read_csv(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def index(rows, *columns):
    result = {}
    for row in rows:
        key = tuple(row[name] for name in columns)
        if len(key) == 1:
            key = key[0]
        require(key not in result, f'duplicate key {key} for {columns}')
        result[key] = row
    return result


def same_history(a, b):
    return all(a[k] and a[k] == b[k] for k in ('history_sha256', 'receipt_sha256'))


def reference_lookup(systems, histories):
    references = index((r for r in systems.values() if r['category'] == 'nonassociating'),
                       'geometry')
    lookup = index(histories.values(), 'system_id', 'e1_family')
    return {
        key: lookup[references[systems[key[0]]['geometry']]['system_id'], row['e1_family']]
        for key, row in histories.items()
    }


def series_for(row):
    if row['category'] != 'associating':
        return {}
    f, n, rho, ee, ea = (float(row[k]) for k in
                          ('functionality', 'arm_length', 'polymer_density', 'Ee', 'Ea'))
    out = {}
    if row['geometry'] == CENTER:
        if ee == 8:
            out['Ea'] = ea
        if ea == 4:
            out['Ee'] = ee
    if ee == 8 and ea == 4:
        if (f, n) == (4, 10):
            out['density'] = rho
        if rho == .8 and f == 4:
            out['arm_length'] = n
        if rho == .8 and n == 10:
            out['functionality'] = f
    return out


class Sources:
    def __init__(self):
        self.hashes = {}
        manifest_hashes = {}
        for line in (HERE.parent / 'scientific_dataset/MANIFESTS.sha256').read_text().splitlines():
            sha, name = line.split()
            manifest_hashes[name] = sha
        manifest = {}
        for name in ('systems', 'trajectories', 'evidence'):
            name = f'manifests/{name}.csv'
            manifest[name] = self.pin(DATA / name, manifest_hashes[name])
        self.systems = index(read_csv(manifest['manifests/systems.csv']), 'system_id')
        self.histories = index(read_csv(manifest['manifests/trajectories.csv']),
                               'system_id', 'replica')
        self.assoc = {s for s, r in self.systems.items() if r['category'] == 'associating'}
        require(len(self.systems) == 23 and len(self.assoc) == 15 and
                set(self.histories) == {(s, r) for s in self.systems for r in REPLICAS},
                'canonical history inventory differs')
        self.refs = reference_lookup(self.systems, self.histories)
        self.paths = {}
        self.register_inputs()

    def pin(self, path, expected=None):
        require(path.is_file(), f'missing input: {path}')
        if path.is_relative_to(ANALYSIS):
            require(path.resolve().is_relative_to(ANALYSIS.resolve()), f'redirected input: {path}')
        label = str(path.relative_to(REPO))
        actual = self.hashes.get(label)
        if actual is None:
            actual = digest(path)
            self.hashes[label] = actual
        require(expected is None or actual == expected, f'digest differs: {path}')
        return path

    def json(self, relative):
        return json.loads(self.pin(ANALYSIS / relative).read_text())

    def register(self, label, directory, name, expected=None):
        self.paths[label] = self.pin(ANALYSIS / directory / name, expected)

    def sealed(self, directory, field, **files):
        seal = self.json(f'{directory}/complete.json')[field]
        for label, name in files.items():
            self.register(label, directory, name, seal[name])

    def rows(self, label):
        return read_csv(self.paths[label])

    def register_inputs(self):
        r2 = self.json(f'{R2}/provenance.json')
        r3 = self.json(f'{R3}/provenance.json')
        r4 = self.json(f'{R4}/provenance.json')
        r1 = self.json(f'{R1}/provenance.json')
        r5 = self.json(f'{R5}/provenance.json')
        partner = self.json(f'{PARTNER}/provenance.json')
        for directory, expected in ((R1, None), (R2, None),
                                    (R5, r5['input_manifest_sha256'])):
            label = f'{directory}/manifest'
            self.register(label, directory, 'input_manifest.csv', expected)
            rows = index(self.rows(label), 'system_id', 'replica')
            require(set(rows) == set(self.histories) and
                    all(same_history(row, rows[key]) for key, row in self.histories.items()),
                    f'history bindings differ: {directory}')
        for name, sha in r1['dataset_manifests'].items():
            # R1 records the names in the canonical manifests directory.
            self.pin(DATA / 'manifests' / name, sha)
        require(partner['input_manifest_sha256'] ==
                self.hashes['data/manifests/trajectories.csv'], 'R5 history inventory differs')
        self.register('r1_summary', R1, 'summary.csv', r3['R1_summary_sha256'])
        self.register('viscosity', R2, 'viscosity.csv', r3['R2_viscosity_sha256'])
        self.register('network', NETWORK, 'history.csv', r4['r3_history_sha256'])
        self.register('com', R4, 'inputs.csv', r4['inputs_sha256'])
        for label, directory, name in (
            ('r2_fits', R2, 'fits.csv'),
            ('tail_sensitivity', 'rheology/green_kubo_verification_v1', 'terminal_sensitivity.csv'),
            ('bond', R3, 'history.csv'), ('partner', PARTNER, 'history.csv'),
            ('msd', R4, 'history_msd.csv'), ('diffusion', R4, 'system_metrics.csv'),
            ('diffusion_quality', R4, 'diffusion_diagnostics.csv'),
            ('r5_curves', R5, 'history_curves.csv'), ('r5_tau', R5, 'relaxation.csv'),
        ):
            self.register(label, directory, name,
                          r5['previous_derived_inputs'].get(f'{directory}/{name}'))
        self.sealed(R7, 'files', edge='kinetic_histories.csv', static='static_histories.csv')
        self.sealed(R8, 'files', free='free_histories.csv', size='conformation_histories.csv')
        self.sealed(DILUTE, 'outputs', overlap='overlap.csv')
        self.sealed(MEMORY, 'output_sha256', memory='memory.csv')
        self.sealed(R9, 'outputs', nulls='observed_and_null_history.csv', wrap='wrapping_history.csv')
        for sid in self.systems:
            name = f'curves/{sid}.csv'
            self.register(f'G/{sid}', R1, name, r2['r1_input_sha256'][name])
            self.register(f'eta/{sid}', R2, name)
        self.register_r5b()

    def register_r5b(self):
        seal = self.json(f'{R5B}/results/complete.json')
        self.register('r5b_tau', f'{R5B}/results', 'relaxation_times.csv',
                      seal['tables']['relaxation_times.csv'])
        config = self.json(f'{R5B}/run_manifest.json')['configuration']
        jobs = index(config['inputs'], 'system_id', 'replica')
        self.com = index(self.rows('com'), 'system_id', 'replica')
        require(set(jobs) == set(self.com) == set(self.histories), 'COM history coverage differs')
        for (sid, rep), row in self.histories.items():
            job, com = jobs[sid, rep], self.com[sid, rep]
            sha = json.loads(row['output_sha256'])['run.com_trajectory']
            require(same_history(job, row) and same_history(com, row) and
                    job['com_sha256'] == com['com_sha256'] == sha and
                    int(row['start_step']) == int(com['origin_step']) and
                    int(com['frames']) == config['trajectory_frames'] and
                    int(com['com_stride']) == config['cadence_tau'] == 100 and
                    int(com['stars']) == job['stars'], f'COM sampling binding differs: {sid}/{rep}')
            expected = seal['history_curves'][job['history_sha256']]
            prefix = f'{R5B}/curves/{sid}/{rep}'
            for marker in sorted((ANALYSIS / prefix).glob('attempt-*/complete.json')):
                receipt = json.loads(marker.read_text())
                if receipt['history'] == job and receipt['curve_sha256'] == expected:
                    require(receipt['q'] == config['q'] and receipt['times'] == config['times'],
                            f'R5b grid differs: {marker}')
                    self.pin(marker)
                    self.paths[f'r5b/{sid}/{rep}'] = self.pin(marker.with_name('curve.csv'), expected)
                    break
            else:
                raise ValueError(f'no published R5b curve found: {sid}/{rep}')

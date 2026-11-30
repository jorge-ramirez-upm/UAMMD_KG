# Associating polymers manuscript dataset

The dataset contains **69 uninterrupted production trajectories** of 100 million
MD steps each. The associating campaign contributes 45 histories across 15
systems. The non-associating campaign contributes 24 histories across eight
systems. All production used a timestep of 0.01.

On titan, start at `/home/jramirez/UAMMD_KG/data`.

```bash
cd /home/jramirez/UAMMD_KG/data
ls production/{associating,nonassociating}
rep=production/nonassociating/F04_N010_RP080/r002
ls "$rep"/
head -n 12 "$rep/run.stress_correlator"
ls production/associating/F04_N010_RP080_EE08_EA04/r002/
readlink -f "$rep"
```

The controls use the geometry name under `nonassociating/`. Their full
campaign IDs retain the `_NONASSOC` suffix in the manifests. Replica names
are always `r001`, `r002` and `r003`.

| Look for | Location |
|---|---|
| G(t), six components and pair counts | `run.stress_correlator` in each production replica |
| Thermodynamics | `run.thermo.tsv` |
| Center-of-mass trajectories | `run.com_trajectory` |
| Bead coordinates | `run.beads.bin` |
| Topology and reaction events | `run.topology`, `run.events` |
| Final coordinates, velocities and reversible pairs | `run.final.lammpsdat`, `run.final_associations` |
| Original input configurations | `initial/<geometry>/` |
| E1 parents and diagnostics | `equilibration/E1/<geometry>/<replica>/` |
| Accepted E2 production starts | `equilibration/E2/<system>/<replica>/` |
| Compatibility test outputs | `compatibility/<category>/<system>/<replica>/` |
| Receipt and original file digests | `validated.json` in each replica and `manifests/trajectories.csv` |
| Acceptances, compatibility reviews and closure audits | `evidence/` and `manifests/evidence.csv` |

The independent preparation unit is the E1 family identified by geometry
and replica. Each geometry has three families. Different conditions reusing
one E1 family share that preparation. Non-associating production starts
directly from E1. Associating production starts at the qualified E2
endpoint reached from the corresponding E1 family. The manifests identify
the registered RP060/r002 retry and its retained failed parent attempt.

## Working with the dataset

Treat the original outputs, input banks, approvals and journals reached via
`production/`, `initial/`, `equilibration/`, `compatibility/` and `evidence/` as immutable. The titan tree is a navigation layer
of absolute symbolic links to those originals and to the published manifests.
Writing through one of the links would write to the original location.
Absolute links rely on the exact titan paths recorded in the provenance.
Restoring on another host requires access to the originals at those paths.

Write analysis to the subject folders under `analysis/`: `rheology`,
`topology`, `dynamics`, and `figures`. Within a subject, give each analysis a
descriptive name and version it if needed. Keep intermediate derived files,
final measurements, publication figures and analysis validation distinguishable.
Record the input history IDs, receipt digests, analysis parameters and code
revision alongside the results. Keep new scientific evidence under its
existing subject and link principal decisions from the evidence manifest.

The CSVs describe 23 systems, 69 trajectories and the principal evidence.
Canonical paths in the CSVs are relative to the titan navigation root.
`output_sha256` is a JSON mapping of native filenames to hashes within
each trajectory row. `activation_plan` identifies the source/build maps,
compile command and approved history. The closure dossier explains the
scientific qualifications and authentication procedures.

## Recreate or verify the view

From the existing titan checkout, run these CPU-only commands.

```bash
cd /home/jramirez/UAMMD_KG
tool=examples/KG_Assoc/reviews/scientific_dataset/NAVIGATE.txt
timeout 600 python3 "$tool" create
timeout 600 python3 "$tool" check
```

`create` preflights the originals and the destination. It reuses an existing
valid view and refuses conflicting paths or unexpected entries in managed
folders. A fresh dedicated destination can be selected with `--root`.
Analysis folders are user-writable and their contents are outside the view
inventory. The navigation check verifies the links, receipts, manifests and
parent identities. Full payload reauthentication is available in the closure
dossier.

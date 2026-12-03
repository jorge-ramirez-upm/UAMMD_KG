# R8b four-case dilute-star pilot

## Workflow and safety

The pilot uses Bulk → `kg_assoc_star_equilibrate` → `kg_uammd`.
The generic KG equilibrator accepts `--max-stage` and writes a
position/velocity configuration at its chosen endpoint. Both
equilibrators import the same LAMMPS schema. The star-specific program
would repeat DPD overlap removal on that intermediate because it
has no entry option that skips those stages. Its own DPD sequence,
extra settling stage, WCA ramp and promotion therefore suffice.
The pilot leaves the optional E1 `--init-velocities` off. That option
failed before integration in the first attempt because the helper
requested a write lock on velocities twice. The original E1 workflow
starts with the DPD thermostat acting on the generated configuration.

The driver compiles isolated binaries with CUDA 12.8 and GCC 11.2
for titan’s TITAN Xp. It never writes to the MD source directories.
It checks the source tree ID and hashes the executables and
per-attempt inputs. Each equilibrator and measurement invocation has
a 580 s native timeout and a five-second termination grace.
Failed attempts remain available for diagnosis. A completed attempt
reuses its authenticated outputs when the requested settings match.
`refine` can record a new independently seeded diagnostic segment.
Its lagged correlations are never concatenated with another segment.

Bulk and E1 use explicit distinct seeds listed in each command and
completion record. `kg_uammd` uses UAMMD's steady-clock-derived startup
seed, which the executable neither exposes nor logs. It retains the
E1 velocities. The four measurements all use WCA and permanent
FENE, GJ NVT at `dt=0.01`, `kBT=1`, friction `0.5`, and skin
`0.4`. No source, interaction, or integration changes are needed.
The accepted E1 snapshot and the final velocity snapshot allow
separate continuations. They do not carry the full RNG or integrator
state.

## Manual commands on titan

```bash
cd /home/jramirez/UAMMD_KG
unset PYTHONPATH PYTHONHOME
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR="$(mktemp -d)"
script=examples/KG_Assoc/reviews/molecular_conformations/r8b_pilot/PILOT.txt

/usr/bin/python3 "$script" check
/usr/bin/python3 "$script" build
for case in F04_N010_O050 F04_N010_O020 F04_N040_O050 F04_N040_O020; do
  /usr/bin/python3 "$script" generate --case "$case" || break
  /usr/bin/python3 "$script" equilibrate --case "$case" || break
  /usr/bin/python3 "$script" measure --case "$case" || break
done
/usr/bin/python3 "$script" benchmark_off --case F04_N040_O020
/usr/bin/python3 "$script" benchmark_on --case F04_N040_O020
/usr/bin/python3 "$script" refine --case F04_N010_O050 --steps 60000 --dump 100
/usr/bin/python3 "$script" summarize
```

The runner accepts only the four cases authorized in the pilot.
Look at `status` and the individual logs from a second shell.
Use the same stage and settings to resume. After fixing a failure,
the runner takes a fresh attempt and preserves the failed directory.
Summaries are published once. To regenerate after new data, first
preserve the existing summaries under another name.

## Measurements and interpretation

The defaults use 250,000 and 500,000 full-WCA E1 steps for N=10
and N=40 respectively. Measurement uses 240,000 and 500,000 steps
at 5 and 10 τ output spacing. These are pilot budgets. They are
not conformational equilibration criteria. The initial N=10 case
resolved internal decay over a few saved frames and motivated a
short 1 τ refinement. Downsampling by factors 2, 4 and 8 supplies
an aligned sensitivity check. The benchmarks use matched 20,000
step segments with or without periodic dump output, while both
produce the mandatory step-zero frame.

The adapter checks the recorded IDs, types, box, timestamps and
cadence. It uses permanent connectivity and minimum-image segment
increments as in R8a. It records full arm and half-arm chord vectors,
Rg, extension, asphericity and image contact based on the distance
to nonzero periodic replicas. The signed vector correlation includes
rotation. Length and the cosine between chords are rotation invariant.
The time-window result reports an unresolved fast or slow case where
appropriate. Crossings at long lag or from a visibly drifting record
are only numerical diagnostics. Each box has one history. The size,
correlation and temporal blocks support preliminary decisions and
leave statistical dilute-limit equivalence open.

All results are under
`data/analysis/dynamics/dilute_star_reference/pilots/`.
Individual attempts contain logs, hashes and native output.
The summaries report, derived CSVs and `pilot_review.zip` go under
`summaries/`. Every figure can be regenerated from CSVs in the ZIP.
The portable review excludes generated configurations and native dumps.

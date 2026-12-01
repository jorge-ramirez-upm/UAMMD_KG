# R6d long-time MSD and complete detachment

From Bash on titan:

```bash
cd /home/jramirez/UAMMD_KG
git pull --ff-only origin KremerGrest
unset PYTHONPATH PYTHONHOME
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR="$(mktemp -d)"
script=examples/KG_Assoc/reviews/detachment_msd/R6D.txt
/usr/bin/python3 "$script" --check
/usr/bin/python3 "$script" --execute --threads 4
```

Use the same environment in a second shell and run
`/usr/bin/python3 "$script" --status`. Repeat the execute command to resume.
Completed history CSVs are reused after their identities and hashes validate.
Interrupted attempts are preserved and a new attempt is allocated. The run lock
allows one writer. Preflight checks sealed R6c/R6b bindings and C++17/OpenMP.
The optional `--smoke` processes only Ea10 r001 in the separate
`detachment_msd_v1_smoke` directory. Query it with `--status --smoke-output`.

The production output directory is
`/home/jramirez/UAMMD_KG/data/analysis/dynamics/detachment_msd_v1/`.
History output is in `histories/<system>/<replica>/attempt-*/curves.csv`, with
a completion record beside each accepted CSV. See `results/report.md`,
`results/late_history_comparison.csv`, and `results/ensemble_curves.csv`.
The late comparison preserves each history at the final five adjacent lags.
The figures use sample standard deviation shading where defined and faint lines
when history coverage is incomplete or average distinct-star coverage is below
ten. Every script can regenerate its same-basename figures from the parent
directory's ensemble CSV. For example, from `results/figures` run
`/usr/bin/python3 frame_comparison.py`.

## Measurement

A and B and the aggregate C are read directly from the sealed R6c history
CSV. The existing outputs contain C0/C1 population information and aggregate
C residence statistics. They lack the individual joint displacement, residence
and origin-attachment information needed for the split. R6d reuses the
ordered R6c replay and R6b predicate, with a scratch-build reducer that
indexes cumulative detached time at COM frames. It runs one streaming replay
per history and computes displacements only for C at all 138 observed lags.
The frame origin uses the post-sweep state, with ordered events in
(start, end]. The scratch hooks preserve the R6b and R6c source files and
their manifests.

C0 begins fully detached. C1 begins attached and later experiences at least
one transition to complete detachment, even if a same-sweep reattachment
follows. The C1 endpoint-detached, reattached and multiple-episode rows
are overlapping diagnostics. A star can reattach, detach again and finish
detached. Episodes already in progress at the origin contribute one episode.
C1 residence bins are [0,1), [1,100), [100,200), [200,1,000),
[1,000,10,000), [10,000,100,000), and [100,000,∞), in τ.

Each subclass population and weighted MSD uses all valid star-origin pairs
as its denominator. Conditional MSD uses pairs in the subclass. Enrichment
is conditional MSD divided by total MSD, and the fractional share is weighted
MSD divided by total MSD. Zero-population conditional means and enrichment
are blank. The reducer checks integer support and independently benchmarks
A+B+C0+C1 against R6c total MSD in lab and global COM-subtracted frames.
The ensemble table averages each history-level metric over its defined
histories. It reports sample SD and three-history pointwise Student-t
limits where defined. Origin overlap limits the effective information at
late lags. Distinct stars and the number of nonempty histories show coverage.

The displacement spans the whole interval. These weights describe
connectivity-conditioned MSD and do not identify diffusion coefficients.

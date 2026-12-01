# R5b detailed wavevector scan

The production analysis is a **manual run on titan**. The preflight and
two-history smoke are preparation for that run. Scientific interpretation
of the full dataset follows the measured results.

## Run on titan

Use the repository checkout at its original path. Python 3.10+, NumPy,
SciPy, Matplotlib and g++ with C++17 support are required. The C++ reader
parses saved COM data on the CPU. The repository uses text-suffixed Python
source to preserve the campaign source inventory. Generated figure entry
points use the `.py` suffix.

Use titan's distribution Python and its matched packages. The tested
stack is Python 3.10, NumPy 1.21.5, SciPy 1.8.0 and Matplotlib 3.5.1.
The shell setup below clears Python path overrides and disables user-site
packages. The figure subprocesses inherit that setup. A SciPy warning
about NumPy 2.x followed by an `_ccallback_c` import failure indicates
a mixed environment.

```bash
cd /home/jramirez/UAMMD_KG
git pull --ff-only origin KremerGrest
script=examples/KG_Assoc/reviews/scattering_detailed_q/R5B.txt
unset PYTHONPATH PYTHONHOME
export PYTHONNOUSERSITE=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR="$(mktemp -d)"
/usr/bin/python3 "$script" --check --workers 4
/usr/bin/python3 -u "$script" --execute --workers 4
```

Run the final command manually in a persistent terminal. It processes
69 independent histories and 114 frame/history combinations, giving 912
wavevector/frame correlations. Each history reads its COM input to check
the stored SHA256, then streams it through the R4 reader. The 69 COM files
total about 54 GB per pass. Each worker uses a temporary binary trajectory
for one history and bounded FFT blocks. `--workers` accepts 1–8.
History elapsed times appear in completion receipts and terminal progress.

The results root is
`/home/jramirez/UAMMD_KG/data/analysis/dynamics/com_self_scattering_detailed_q_v1/`.
The ordered, exact requested magnitudes in σ⁻¹ are configured in
`WAVEVECTORS` near the top of `R5B.txt`. A changed configuration or
analysis fingerprint requires a new sibling path, for example
`--output "$PWD/data/analysis/dynamics/com_self_scattering_detailed_q_v2"`
on all production commands.

## Monitor and resume

From another terminal:

```bash
cd /home/jramirez/UAMMD_KG
env -u PYTHONPATH -u PYTHONHOME PYTHONNOUSERSITE=1 /usr/bin/python3 examples/KG_Assoc/reviews/scattering_detailed_q/R5B.txt --status
```

Status reads the manifest and completion markers. It does not recompute
scattering or hash curve contents. To resume, rerun the same `--execute`
command. The driver validates each existing completion against the exact
history, q list, lag grid, frame inventory, sample support, CSV schema and
digest. Interrupted or invalid attempts remain on disk. A history without
a valid receipt receives a fresh attempt. Only the active workers can
finish after a keyboard interruption. An exclusive lock guards the output
root, and the next invocation can resume after the previous process exits.

Figures and ensemble tables publish together under `results/` once all
histories authenticate. A failed figure build leaves its separate
`results-pending-*` folder and the next invocation can rebuild the
summary from valid history curves. If a previously published `results/`
is corrupted or lacks its receipt, move it to a new name within the
analysis root to preserve it, then repeat `--execute`.

## Inspect and edit figures

```bash
cd /home/jramirez/UAMMD_KG/data/analysis/dynamics/com_self_scattering_detailed_q_v1/results
ls figures/
head -n 8 relaxation_times.csv
cd figures
unset PYTHONPATH PYTHONHOME
export PYTHONNOUSERSITE=1
/usr/bin/python3 scattering_vs_Ea_semilog.py
/usr/bin/python3 scattering_vs_Ea_loglog.py
```

The standalone scripts read local derived CSVs and a colocated helper.
They regenerate PDF and PNG in place. Edit `NOMINAL_Q` in
`relaxation_shape.py` to inspect another computed wavevector. The ten figures cover the central
Ea and Ee series, lab versus COM-subtracted scattering in the slow
central systems, all geometries at a common q, relaxation times with
bounds, and representative relaxation shapes. The four main comparisons
have semilog and log-log versions. Only the log vertical axis masks
nonpositive values, leaving gaps in lines. The signed CSVs and semilog
plots preserve the full decay.

## Numerical definitions

The calculation reuses the established R5-qscan phase FFT with four
equal-weight body-diagonal axes. Cosine symmetry includes their opposites.
All valid time origins and all stars contribute at every retained lag.
The lag grid uses actual 100 τ frame separations through 900,000 τ
and retains at least 1,000 origins per star. Lab is the primary
observable. `com_subtracted` subtracts the instantaneous average
displacement of all star COMs and is computed for all associating systems.
This reference frame has no local-network interpretation.

The ensemble CSV reports all three histories, the mean, standard
deviation, standard error and nominal pointwise Student-t intervals.
A first sample below 1/e gives an upper bound of 100 τ. A curve staying
above 1/e through 900,000 τ gives a lower bound at that lag. The R5-qscan
recrossing rule and agreement among the three histories determine
uncertain cases. Crossings are interpolated only between saved positive
lags. At `results/diagnostics/local_decay.csv`, the five-lag
negative log slope of Fs provides a shoulder diagnostic. Entries are
blank if any local value is at or below 0.03. A shoulder and a later
rise in this slope are features to inspect across histories and q.
The program fits no relaxation model.

## Reproduce the development checks

```bash
cd /home/jramirez/UAMMD_KG
d=examples/KG_Assoc/reviews/scattering_detailed_q
unset PYTHONPATH PYTHONHOME
export PYTHONNOUSERSITE=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR="$(mktemp -d)"
timeout 600 /usr/bin/python3 "$d/R5B.txt" --smoke
timeout 600 /usr/bin/python3 "$d/TEST.txt" --smoke-data
```

The smoke is isolated in `com_self_scattering_detailed_q_v1_smoke`.
It uses r001 of the central control and the Ee=8/Ea=10 associating
condition. Its curves have one history per condition, so intervals are
blank. The verified compact output is [smoke relaxation table](smoke_relaxation.csv).
The repository includes [preflight](preflight.log), [smoke execution](smoke.log)
and [test results](tests.log). The full numerical smoke and editable figure
set are retained on titan.

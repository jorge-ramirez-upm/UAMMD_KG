# R6b connectivity-conditioned self scattering

This CPU-only analysis decomposes the R5b laboratory and global COM-subtracted
star self correlations into three histories of intermolecular connectivity at
q = 0.333, 0.68 and 1.0 σ⁻¹. It uses all 45 associating histories and the 138
retained R5b lags from 100 to 900,000 τ.

## Run on titan

From a Bash shell with the published commit checked out:

```bash
cd /home/jramirez/UAMMD_KG
git pull --ff-only origin KremerGrest
unset PYTHONPATH PYTHONHOME
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR="$(mktemp -d)"
script=examples/KG_Assoc/reviews/connectivity_scattering/R6B.txt
out=/home/jramirez/UAMMD_KG/data/analysis/dynamics/connectivity_conditioned_scattering_v1

/usr/bin/python3 "$script" --check
/usr/bin/python3 "$script" --smoke --threads 4
/usr/bin/python3 "$script" --execute --threads 4
```

The system Python environment avoids mixing user-installed NumPy with system
SciPy. The preflight requires the completed R5b/R6 outputs, their CSVs and seals,
and a C++17 compiler with OpenMP. It checks filenames, production receipts and
prior derived evidence. It leaves large raw hashes and replay to the worker.
The worker uses one history at a time and parallelizes over COM frames or
retained lags. The working arrays scale with the number of frame–star pairs,
at approximately 80 bytes per pair, plus the temporary binary COM file.

From a second shell on titan, with the same Python environment:

```bash
cd /home/jramirez/UAMMD_KG
script=examples/KG_Assoc/reviews/connectivity_scattering/R6B.txt
env -u PYTHONPATH -u PYTHONHOME PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 \
    OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp \
    /usr/bin/python3 "$script" --status
```

Use the same `--execute --threads 4` command to resume. A run lock prevents
concurrent writers. A history is reusable after its exact input identity,
output lengths and output digests match its completion receipt. Incomplete
or incompatible attempts are preserved and recomputed in a new attempt.
The run manifest binds the executable source inputs and analysis configuration.
For a changed configuration, supply a fresh canonical version directory with
`--output` to preflight, execute and status. Status reads the manifest and
completion markers without doing the raw-data or digest passes.

## Read the results

```bash
less "$out/results/report.md"
ls "$out/results/figures"
cd "$out/results/figures"
/usr/bin/python3 shoulder_signed.py
```

- `histories/<system>/<replica>/attempt-*/curves.csv` contains signed conditional
  (F_k) and weighted (C_k) at each q, lag and frame. The corresponding
  `populations.csv` gives counts, coverage, fractions and detachment flags.
  Use the attempt with a matching `complete.json`.
- History `reconstruction.csv` files compare the directly reduced total, the
  summed weighted contributions and the sealed R5b reference at every lag,
  q and frame. `results/ensemble_reconstruction.csv` gives the ensemble check.
- `results/ensemble_curves.csv` joins averaged (F_k), (P_k), (C_k), coverage
  and history uncertainty. `results/shoulder_windows.csv` summarizes the
  central series near 1,000, 10,000 and 100,000 τ.
- `results/figures/` contains eight PDF/PNG/script sets. Start with
  `shoulder_signed`, `connectivity_fractions`, and the three
  `conditional_and_weighted_q*` figures. The comparison with the R5b totals
  is overlaid on weighted panels. The plots use signed semilog-x curves by
  default. `shoulder_positive` breaks the lines at nonpositive values.
- Keep `ensemble_curves.csv` and `ensemble_reconstruction.csv` one directory
  above the scripts when moving figures off titan. Each script reads only
  those CSVs and has its plot settings at the top.

The smoke command uses the single Ea10 r001 history and a separate
`connectivity_conditioned_scattering_v1_smoke` output directory under
`data/analysis/dynamics/`. See [SMOKE.md](SMOKE.md) for its measured checks.

## Exact interval and averaging conventions

The network contains distinct intermolecular neighbors and their bond
multiplicities. Intramolecular bonds are checked in the ordered sticker
replay and contribute no network edges. The accepted E2 bank initializes the
states. Replay checks reciprocal sticker valence and matches the observed
topology at every COM frame and at the final endpoint. It also checks six
event totals against sealed R6 metrics.

A saved COM frame uses the post-sweep state at its native timestep. An
interval uses that state at its start and all events in file order in
((t_0,t_0+t]). Thus a detachment that occurs and reverses during one sweep
counts if that sweep lies after the start and at or before the end. Events
at the start boundary have already been applied to the post-sweep start
state. No sub-sweep time or interpolated COM is assumed.

- **C first.** The start state is detached or the ordered record contains a
  transition to zero intermolecular neighbors. This captures an unfinished
  detachment and a break/rebind inside one sweep.
- **B next.** The star stays attached and its distinct-neighbor set changes
  at least once. An edit and reversal count. R6b B therefore includes some
  intervals that R6 did not count as completed replacements.
- **A otherwise.** The star is attached and its distinct-neighbor set stays
  constant. A multiplicity edit leaves the class unchanged when the same
  neighbor remains throughout the edit.

The C flags overlap. They record initial detachment, new detachment,
reattachment to a neighbor encountered at any previous event or in the bank,
and any distinct edit (including the edit that disconnects the star).
`detachment_and_connected_edit` instead requires an edit leaving the star
attached both before and after that event. Among initially attached intervals
with a new detachment, the file counts any reattachment, a detached endpoint,
and no reattachment. Reattachment followed by another detachment appears
in both the first and second counts.

For each lag the worker uses all valid R5b origins and all stars. The four
body-diagonal axes each carry weight 1/4. The cosine identity uses projected
phases at each endpoint. The COM-subtracted displacement removes the
instantaneous full-population mean displacement before conditioning.
The partition residual tolerance is 1e-12 and the comparison tolerance against
the R5b FFT result is 3e-6 absolute. Both comparisons use the same history,
time, q, orientations and frame. They retain signed values.

In each history (C_k = P_k F_k) for present categories. An absent category
has blank (F_k) and zero (P_k) and (C_k). The ensemble averages (P_k)
and (C_k) equally across the three histories, preserving the reconstruction.
The reported population-pooled (F_k) is `C_mean/P_mean`. A separate
arithmetic `F_mean` averages defined history-level conditionals and
`F_n` records their count. Standard deviations and pointwise 95% Student-t
limits use histories as the units. Confidence limits require three defined
histories. Distinct contributing stars and origins are coverage counts, with
ensemble coverage summed across histories. They do not measure statistical
independence. Conditional figure segments with fewer than ten contributing
stars per history on average or with missing histories appear faint.

The shoulder-window table splits the change in each weighted contribution
into the population difference times the average endpoint conditional and
the conditional difference times the average endpoint population. Each
term is undefined if an endpoint conditional is absent. This algebra
separates changes in the plotted quantities. Conditioning selects different
intervals at different lags, which limits mechanistic interpretation.

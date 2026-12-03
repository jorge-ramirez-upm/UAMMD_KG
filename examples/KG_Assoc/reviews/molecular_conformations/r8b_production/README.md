# R8b.2 dilute star reference production

This workflow measures one independently generated non-associating star per
periodic box in explicit WCA solvent. The starting matrix uses the five O020
rows in the [R8b design matrix](../r8b_design/system_matrix.csv), with r001,
r002 and r003 for each. Their Bulk arguments retain the exact design densities.
Seeds are derived from volume, architecture, replica, stage, segment and
attempt. They are distinct from the original pilot seeds. Pilot data inform the
budgets and stay outside the production selection.

## 1. Set up and build on titan

Run the following inside Bash. Stop at a failed command and inspect its log.
All commands below are user-run. The build reuses an authenticated executable
bundle when the native source tree is identical. A failed build stays on disk.

```bash
cd /home/jramirez/UAMMD_KG || exit 1
git switch KremerGrest && git pull --ff-only origin KremerGrest || exit 1
unset PYTHONHOME PYTHONPATH
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR="$(mktemp -d)"
r8=examples/KG_Assoc/reviews/molecular_conformations/r8b_production
obs=examples/KG_Assoc/reviews/molecular_conformations/r8b_observer
root="$PWD/data/analysis/dynamics/dilute_star_reference"
py=/usr/bin/python3
cxx=/usr/local/gcc-11.2.0/bin/g++
testdir="$(mktemp -d)"
campaign() { "$py" "$r8/CAMPAIGN.txt" "$@"; }
review() { "$py" "$r8/ANALYSIS.txt" "$@"; }

campaign plan && campaign build &&
"$cxx" -std=c++14 -O2 -Iexamples/KG "$obs/TEST_GEOMETRY.cpp" -o "$testdir/test_geometry" &&
"$testdir/test_geometry" &&
"$py" "$obs/TEST.txt" &&
"$py" "$r8/TEST.txt" &&
build_attempt=$("$py" -c 'import json,sys; print(json.load(open(sys.argv[1]))["directory"])' "$root/r8b_production_build/current.json") &&
"$root/r8b_production_build/$build_attempt/kg_assoc_star_equilibrate" --self-test || exit 1
```

The build uses the audited GCC 11.2 and CUDA 12.8 compiler paths, target
`sm_61` and the existing pilot flags. Compiler commands and logs are under
`r8b_production_build/attempt-*/`. To repeat the R8b.1 real-snapshot verification
with this bundle, use the existing F04/N10 pilot via the observer runner.

```bash
"$py" "$obs/RUN.txt" verify   --binary "$root/r8b_production_build/$build_attempt/kg_uammd"   --output "$testdir/observer_verify" &&
cat "$testdir/observer_verify/verification.json" || exit 1
```

## 2. First box and equilibration review

```bash
case_id=F04_N010_O020
rep=r001
scope=(--case "$case_id" --replica "$rep")
history="$root/production/$case_id/$rep"
generation=generation/attempt-00001
candidate=equilibration/attempt-00001

campaign generate "${scope[@]}" &&
campaign equilibrate "${scope[@]}" --parent "$generation" &&
campaign inspect "${scope[@]}" --parent "$candidate" || exit 1
```

The path variables above describe fresh first attempts. If a failure was
retained, use `campaign status "${scope[@]}"` and substitute the actual
completed attempt paths. A repeat with identical completed settings verifies
all output hashes and skips the computation.

Inspect the full-strength WCA windows for temperature, WCA/FENE energies,
permanent bond lengths, Rg² and arm extension. Compare early/late blocks and
tail means between separately prepared replicas. The inspection includes
endpoint shape, bending and self-image contact. Run a full-WCA extension if
there is conformation drift, insufficient slow-mode coverage, or concern about
image contact. For N=40 the runner requires review of a sampled extension
before acceptance. Compare Rg, extension, shape, bend and potential-energy
blocks, and check contact incidence across sparse configurations. A
few stable thermal blocks alone do not establish conformational stationarity.

```bash
campaign extend "${scope[@]}" --segment 1 --parent "$candidate" &&
campaign inspect "${scope[@]}" --parent equilibration/segment-001/attempt-00001 || exit 1
```

Use the extension as the candidate if it passes review. It starts from the
chosen endpoint with full WCA and a new GJ seed. It avoids DPD and WCA ramp
repetition. To extend again, use the previous verified extension as parent and
increment the segment index. Retain the reason for rejecting unsuitable
candidates with the `reject` command.

```bash
candidate=equilibration/segment-001/attempt-00001
# If no extension was needed, use candidate=equilibration/attempt-00001 instead.
read -r -p 'Equilibration review reason (temperature, energy, bonds, drift, images): ' reason
campaign accept "${scope[@]}" --parent "$candidate" --reason "$reason" || exit 1
campaign status "${scope[@]}"
```

Use `reject` in place of `accept` to record a rejection with its own reason.
Each review appends a numbered decision with the candidate receipt, diagnostics
and reviewer. The runner requires an accepted candidate and refuses a final or
sampled image contact at the acceptance step. A later decision on the same
candidate supersedes the older one for new launches. Acceptance approves a
measurement start, with dilute-limit qualification still pending.

## 3. First bounded measurement

After the first acceptance is recorded as `decision-001.json`, run:

```bash
campaign measure "${scope[@]}" --decision 1 --segment 1 &&
review segment "${scope[@]}" --attempt measurement/segment-001/attempt-00001 || exit 1
```

The first segment for this N=10 case is 2 million steps or 20,000 τ.
The compact sampling interval is 1 τ. Full dumps are every 200 τ and
checkpoints every 2,000 τ. The initial schedules are configurable in
[settings.json](settings.json) and through `--steps`, `--every`, `--dump`
and `--restart`. Durations and cadence arguments are in MD steps. Keep the
chosen output intervals as divisors of the segment length.

| Arm length N | Full-WCA E1 suffix (τ) | Optional full-WCA extension (τ) | First measurement (τ) | Compact cadence (τ) | Full dump cadence (τ) |
|---:|---:|---:|---:|---:|---:|
| 10 | 6,000 | 6,000 | 20,000 | 1 | 200 |
| 20 | 12,000 | 12,000 | 30,000 | 2 | 300 |
| 40 | 30,000 | 20,000 | 40,000 | 2 | 400 |

The N=10 pilot resolved bending at 1 τ. The 2 τ N=20/40 choice is an
initial dense sampling assumption, with stride sensitivities at 4 and 8 τ
and an onset screen. The N=40 longest pilot estimate was about 2,200 τ.
A 40,000 τ first segment samples roughly 18 times that planning estimate,
subject to drift and replica checks. Use the actual signed curves and split
windows to decide whether to extend. Thermal and stress records retain their
own cadences. The measurement uses dt=0.01, kBT=1, GJ friction 0.5,
skin 0.4, FENE K=30 and R0=1.5, WCA σ=ε=1. The prep uses the audited E1
0.002 DPD and 0.01 WCA steps, full DPD preparation and the 500-step WCA ramp.

To run the other initial boxes, set `case_id` to one of
`F03_N010_O020 F04_N010_O020 F06_N010_O020 F04_N020_O020 F04_N040_O020`
and `rep` to one of `r001 r002 r003`, reset the scope and path variables in
section 2, then repeat sections 2–3 for that box. Review individual attempts
before moving on. For N=40, record the O020 results before authorizing a volume
comparison. The larger O010 alternatives double the target one-star volume
with identical total density and a new preparation. For F04/N40 the exact
generator density argument is 0.00241959918753 and the expected particle
count is 56,558. `campaign plan` shows the rounded written box size and
particle counts for each level.

```bash
# Optional after review. This command launches only generation for one larger box.
campaign generate --case F04_N040_O010 --replica r001 --allow-larger
```

Every operation that changes a larger-box history requires `--allow-larger`.
Run the same equilibration, inspection and measurement sequence one replica
at a time if warranted. The smaller O050 pilot with N=10 encountered its
own periodic image, so O050 is outside this production matrix.

For additional measurement after a completed first segment:

```bash
campaign measure "${scope[@]}" --decision 1 --segment 2   --parent measurement/segment-001/attempt-00001 || exit 1
```

This is an independently seeded segment from the recorded final checkpoint.
Ordinary snapshots preserve configuration and velocities. They lack the RNG
and integrator state for stochastic continuation. Time origins stay within a
single segment. Repeat the same command after interruption to allocate a
fresh attempt from the same verified parent. The earlier attempt and any
partial outputs stay on disk. A successful attempt is reused only after
checksums and requested settings agree. Simultaneous launches in one history
are prevented by a per-history lock. Use a new segment to change the settings
after completion. The workflow resumes from verified final snapshots.

## 4. Aggregate and generate figures

Select one scientifically representative uninterrupted segment per box.
Earlier segments and retries may be analyzed separately. They do not
increase the independent-box count. The following works for the first
available box. Add one row per completed analyzed box before evaluating
replica uncertainty or finite-volume equivalence.

```bash
selection="$(mktemp)"
printf '%s\n' 'case,replica,attempt' \
  "$case_id,$rep,measurement/segment-001/attempt-00001" > "$selection"
summary="$root/analysis/v1/first_review"
review summarize --selection "$selection" --output "$summary" &&
review figures --output "$summary" &&
cat "$summary/report.md" || exit 1
```

Choose a fresh summary name for a new selection. The published selection
CSV, formula tables and receipt hashes stay with each report. After all
histories are available, select one per box at each volume. The summary
table contains per-box estimates and history-level 95% Student-t intervals,
plus an ensemble curve on exact shared saved lags with box and origin
support. A single box provides a descriptive estimate. Correlation origins
and arms within a box contribute to its curve and supply no replica degrees
of freedom.

The equivalence margins in `settings.json` are initial scientific budgets.
Prespecify any changes before viewing box contrasts. A factor of 1.15 in
overlap corresponds to a factor of (1.15^{1/3}) in Rg. The arm-size budget
is a factor of 1.10 and the time budget is 1.30. Equivalence requires a full
90% Welch interval for the log-scale volume contrast to fall within the
specified reciprocal limits. Distinguish an interval outside both limits from
an inconclusive interval that crosses a limit. Both volumes need three boxes,
usable time or size diagnostics and no sampled image contacts for that
observable's automatic qualification. Static qualification and dynamical
qualification are separate.

Size screens inspect first/last quartile shifts and a minimum window set by
the slow planning scale and observed vector time. The time screen checks
onset, split windows, doubled sampling interval and window length relative
to the crossing. The per-history table retains full and split crossings and
early/late shifts. A supportive screen supplements inspection of stationarity,
long-lag noise and the replica distribution. Sparse snapshot image diagnostics
could miss intervening contacts, particularly during early relaxation, and
solvent-mediated finite-volume effects can persist without contact.
Bring forward the original finite-timestep qualification and the N=40
slow-mode uncertainty.

The vector and chord correlations include whole-star rotation. Squared
extension and the cosine between half-arm chords are centered per arm and
rotation invariant. Resolved times use the first measured 1/e bracket beyond
the first positive lag. The first sampled lag bounds unresolved-fast decay.
The last analyzed lag bounds an observed unresolved-slow crossing. Integral
reports use a supported positive first-zero integral and split/stride
sensitivity without tail extrapolation. Each figure has a same-basename
script that only reads the derived CSVs.

The new overlap comparison joins all 23 original conditions to the five
architectures. It preserves the R8a finite-concentration indicator, uses
(n^*=3/(4\pi R_{g,0}^3)) and (\rho_p^*=M n^*) for the dilute-reference
columns, and marks unavailable or provisional radii explicitly. The ratio for
each original condition uses its measured star density and the common
architecture-level reference radius. The one-star reference box's actual Ω
is reported separately from the Bulk target.

## Files and status

```bash
campaign status "${scope[@]}"
ls -l "$history/measurement"
tail -n 40 "$history/measurement/segment-001/attempt-00001/stderr.log"
tail -n 20 "$history/measurement/segment-001/attempt-00001/stdout.log"
```

Within the established `data/analysis/dynamics/dilute_star_reference/`:

- `production/<case>/<replica>/generation/` stores original Bulk output and
  validation. `equilibration/` holds E1 attempts and any full-WCA extensions.
- `production/<case>/<replica>/metadata/` stores review decisions.
  `measurement/segment-*/attempt-*/` holds native compact, dump, thermo,
  restart and log files, with command, failure and completion receipts.
- `analysis/v1/per_history/` contains regenerated compact-derived statistics,
  signed correlations, sampled images and stationarity diagnostics.
  Named report directories under `analysis/v1/` contain summary tables,
  the scientific report and editable figures.
- `r8b_production_build/` contains isolated compiler output and checksums.
  Changing native source inputs requires a new authenticated build.

The source hash and build receipt bind the executables. Per-attempt
records include architecture, nominal dilution, actual box and counts,
seed, parent and input hash, physical settings, steps, cadences, compiler,
GPU and output hashes. Each child records its parent's receipt to retain
the linked preparation and seed history. A completion receipt is
published only after validation. Keep original files immutable. All data
outputs stay in this ignored canonical data subtree. The original
manuscript trajectories, R8a products and R8b pilot tree stay in place.

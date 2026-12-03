# R8b.1 compact star measurements

The optional observer in `examples/KG/kg_uammd.cu` records conformations from the
existing WCA/FENE Grønbech–Jensen measurement driver. It reads positions at
scheduled steps and transfers only polymer beads to the host. Geometry uses
stable atom IDs and the permanent backbone, including minimum-image
reconstruction of consecutive bonded segments. Force, thermostat, integration
and stress sampling code follow the existing paths.

## Manual titan workflow

Build in a fresh analysis directory. Use the same CUDA 12.8, GCC 11.2 and
`sm_61` configuration as the four pilots. Run the commands below from Bash on
titan. Each command is for manual execution and the resulting logs stay with the
measurement. The build, verification and benchmark are independent steps.

```bash
cd /home/jramirez/UAMMD_KG
unset PYTHONHOME PYTHONPATH
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
r8=examples/KG_Assoc/reviews/molecular_conformations/r8b_observer
root="$PWD/data/analysis/dynamics/dilute_star_reference"
work=$(mktemp -d "$root/r8b_observer.XXXXXX")
mkdir "$work/mpl"
export MPLCONFIGDIR="$work/mpl"
printf 'Validation directory %s\n' "$work"
nvcc=/usr/local/cuda-12.8/bin/nvcc
cxx=/usr/local/gcc-11.2.0/bin/g++
build=("$nvcc" "-ccbin=$cxx" -std=c++14 --extended-lambda -arch=sm_61 -O3
       -DMAXLOGLEVEL=5 -Isrc -Isrc/third_party
       examples/KG/kg_uammd.cu examples/KG/correlator.cpp -lz -o "$work/kg_uammd")
{
  git rev-parse HEAD
  git status --short --untracked-files=no
  "$nvcc" --version
  "$cxx" --version
  nvidia-smi --query-gpu=name,driver_version --format=csv
  printf '%q ' "${build[@]}"
  printf '\n'
} > "$work/build_provenance.txt"
"${build[@]}" > "$work/build.log" 2>&1
sha256sum "$work/kg_uammd" >> "$work/build_provenance.txt"
```

Continue after a successful build. If the build failed, inspect
`$work/build.log` and use a new build directory for the next attempt.

```bash
"$cxx" -std=c++14 -O2 -Iexamples/KG "$r8/TEST_GEOMETRY.cpp" -o "$work/test_geometry"
"$work/test_geometry"
/usr/bin/python3 "$r8/TEST.txt"
/usr/bin/python3 "$r8/RUN.txt" verify --binary "$work/kg_uammd" --output "$work/verify"
cat "$work/verify/verification.json"
```

These checks cover synthetic backbone geometry, seed keys and file handling.
The verification runner makes short measurements from the accepted
`F04_N010_O020` E1 snapshot. It uses two equal seeds, a different seed and
the equal seed with the observer disabled. It checks full trajectories,
final snapshots, the three independent output cadences and the compact
completion seal. At matching steps it independently reconstructs geometry
from the full-coordinate dump with the pilot reader and R8a formulas.
The maximum absolute errors are saved in `verification.json`. Check the first
failure and native logs if GPU trajectories fail the strict reproducibility
comparison. The verification requires matching text trajectories and, for
the repeated compact runs, matching binary output on this build and device.
It also starts a fresh segment from the final snapshot with a new seed and
verifies the segment step reset.

Benchmark the largest pilot box with identical input, seed, thermostat,
stress and thermo settings. A writes full-solvent gzip dumps, B writes
compact records, and C has no periodic molecular output. All three keep the
legacy full step-zero dump. Each timed mode runs the same number of steps and
A/B use the same sampling cadence.

```bash
large="$root/pilots/F04_N040_O020/equilibrate/attempt-00001/state.e1.lammpsdat"
/usr/bin/python3 "$r8/RUN.txt" benchmark --binary "$work/kg_uammd" --input "$large" \
  --output "$work/benchmark" --steps 20000 --every 100
cat "$work/benchmark/benchmark.csv"
```

The benchmark table reports loop and wall times, full and compact bytes,
sample counts, samples per loop second and loop overhead relative to C.
Repeat in fresh directories if timing variation affects the conclusion.

Run and plot a short, separately seeded measurement once validation passes.
The default input is the accepted N=10, Ω=0.02 pilot snapshot. The example
uses 1 τ compact sampling, sparse full dumps and a 200 τ diagnostic window.
These settings are for checking the output and analysis workflow.

```bash
/usr/bin/python3 "$r8/RUN.txt" measure --binary "$work/kg_uammd" \
  --output "$work/pilot" --seed 12001 --steps 20000 --every 100 \
  --dump 5000 --thermo 1000 --restart 10000
/usr/bin/python3 "$r8/OBSERVABLES.txt" "$work/pilot/segment/input.molecular.bin" \
  --output "$work/derived"
cp "$r8/molecular_relaxation.py" "$work/derived/"
/usr/bin/python3 "$work/derived/molecular_relaxation.py"
ls -l "$work/derived"/molecular_relaxation.{py,pdf,png}
cat "$work/derived/crossings.csv"
```

Use the following from the repository root in another shell with `work` set
to the printed validation directory.

```bash
/usr/bin/python3 "$r8/RUN.txt" status --output "$work/verify"
/usr/bin/python3 "$r8/RUN.txt" status --output "$work/benchmark"
/usr/bin/python3 "$r8/RUN.txt" status --output "$work/pilot"
tail -n 40 "$work/pilot/segment/driver.log"
```

Every invocation takes a fresh output directory and copies its input. The
runner checks the existing E1 receipt hash when available. `command.json`
records arguments, source SHA, executable and input hashes, source snapshot
path, and the build log hash when available. `complete.json` records output
hashes, and `failed.json` describes a caught error. An interrupted attempt
can have only `command.json` and partial outputs. Treat it as incomplete.

## Run settings and restart

Pass `--seed` with a distinct integer from 0 through 4294967294 for each
independent measurement segment. It is the effective Saru key consumed by
the existing GJ integrator. The driver prepares the host RNG state before
the GJ constructor and verifies the expected RNG draws. With the option
omitted, the driver continues to use the native startup seed. Compact mode
records that effective seed when it is used. GJ uses particle ID, integration
step and key. Distinct keys select distinct stream initializations. Exact
trajectory reproducibility should be checked on the same binary and GPU
environment.

`--molecular-every` sets compact cadence in MD steps, with 0 disabling
it. `--dump`, `--thermo` and `--restart` retain independent cadences and
defaults. Zero disables subsequent records of that type. Full dumps and
thermo still record step zero. Restart snapshots alternate, including an
initial snapshot in slot 1 when enabled. Measurement snapshots replace a slot
only after the new file closes. A leftover `.partial` file is an interrupted
write. With either new feature enabled,
full dumps and snapshots write particles in stable ID order, and snapshots
use increased decimal precision. This is an output change only. For direct
driver calls, use one process per fresh input stem. The runner allocates
exclusive directories automatically.

For a new measurement from a verified checkpoint, use the same `measure`
command with `--input /absolute/path/to/input.restartN.lammpsdat`, a new
`--output` and a fresh `--seed`. Inspect the step in the snapshot header and
check its hash against the completed attempt before use. For interrupted
attempts, verify that a chosen snapshot is complete and use the newer
complete slot. These snapshots carry positions, velocities, types and
permanent topology. Their text values, missing GJ state and segment-local
step reset mean this is a new stochastic segment. Analyze each sealed
segment separately. Time origins never cross file boundaries.

For full R8b planning, apply the same `measure` workflow to accepted,
independently equilibrated reference replicas after the dilution and cadence
decisions. Use the pilot stride factors in `crossings.csv` to assess early
decay resolution, then choose a continuous production cadence and window.
Keep dense compact sampling separate from sparse validation dumps. Keep
original architecture, dilution, preparation, seed and replicate identities
with each segment. For one four-arm star, one million compact frames take
about 344 MB before filesystem overhead. No performance or convergence
claim is made from the implementation alone.

## Observables and format

A star contains type-1 backbone beads and type-2 terminal stickers. Type-3
solvent is excluded. The branch point is the unique graph vertex of degree
three or larger. A singly armed linear reference uses the non-sticker
endpoint as its branch. The writer rejects ambiguous or invalid backbones
and requires an orthorhombic box longer than twice the FENE cutoff in each
direction. Arm records are ordered by stable terminal atom ID within each
molecule. All position differences are measured in reduced LJ units.

`Rg²` averages squared distances from the equal-mass COM over all polymer
beads, including the branch point. The arm vector runs from the branch to
the terminal. The midpoint is the bead at contour index `floor(N/2)` from
the branch. The first chord goes from branch to midpoint. The second runs
from midpoint to terminal. A one-bond arm has a zero first chord, so its bend
cosine is undefined.

Files named `*.molecular.bin` use little-endian fixed-width scalars and
IEEE binary64. The measurement companion `*.measurement.json` holds
the effective seed and cadences even when the observer is disabled.

| Section | Fields in written order |
|---|---|
| Header | 8 bytes `KGMOL01\0`, u32 version 1, u64 requested steps, u32 compact cadence, f64 timestep (τ), u32 effective seed, u32 explicit-seed flag, 3 f64 box lengths, u32 star count |
| Topology | For each star, u32 molecule ID, u32 branch atom ID, u32 arm count; then for each arm u32 terminal atom ID and u32 number of backbone segments |
| Frame | u64 segment step, f64 segment time (step × configured dt); then for each star f64 Rg² and for each arm 10 f64 values: vector xyz, squared extension, first chord xyz, second chord xyz |
| Seal | 8 bytes `KGMEND1\0`, u64 final integration step, u64 frame count |

The sample grid starts at zero and includes cadence multiples up through the
last eligible step. The seal is written only at normal completion. The
reader validates file length, step and time, identities and observable
consistency. One four-arm star uses 344 bytes per frame.

The offline tool writes per-star distributions, mean sizes, early and late
blocks, autocorrelations and crossing tables for one segment. Signed
all-origin correlations reuse R8a normalization. Extension squared and bend
cosine are centered per arm; whole-star rotation remains in laboratory arm
and chord vector correlations. The bend cosine provides a rotation-invariant
internal diagnostic. The stored chords resolve coarse internal deformation;
more detailed contour modes require additional beads or compact variables.
A first positive lag below 1/e is unresolved fast. No crossing in the sampled
window is unresolved slow. These are sampling diagnostics, with long-lag
support reported in the CSV. Independent replica histories supply uncertainty.

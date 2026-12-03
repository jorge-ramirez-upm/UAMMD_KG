# R8b dilute star-polymer reference design

Measure the RMS radius of gyration of an isolated non-associating star
in explicit WCA solvent at total bead density 0.85, and resolve its
lab-frame arm-vector and rotation-invariant internal relaxation. Start
with one star in each of two periodic volumes per architecture. The box
levels are screening choices. The validated dilute result will come from
the finite-size comparison, with a larger box added where needed.

## Verified code and model

### Generation and import

Bulk makes one type-1 branch point and f linear arms of N beads,
with the distal bead of each arm marked type 2. Initial branch points
are uniform in the box. The first direction of each arm is random on
the sphere. The later bonds have length 0.97 σ, a 107.8° bead-centered
bond angle and uniform azimuth. This angle is a generating rule.
There are no angle interactions in the MD model. Each type-3 solvent
bead is placed independently and uniformly. Bulk performs no overlap
rejection, including between the star and solvent. It wraps every
coordinate into the centered cubic box.

The LAMMPS data file contains stable one-based atom IDs, molecule IDs,
types and positions in `Atoms # bond`, plus type-1 permanent bonds.
All solvent beads receive a separate common molecule ID, so use the
atom type and permanent connectivity to separate solvent from polymer.
The file contains unit masses and no velocities. The KG reader imports
the orthorhombic bounds, positions, types, bonds and an optional velocity
section. UAMMD centers the periodic box, folds the initial coordinates,
assigns unit masses and preserves the ID mapping. Absent velocities start
at zero unless the driver initializes them. Validate the star by its
degree-f branch point, f nonbranching length-N arms, and type-2 ends.
[Bulk generator](../../../BulkStars/main.cpp) ·
[LAMMPS I/O](../../../../KG/kg_lammps_io.cuh) ·
[KG runtime](../../../../KG/kg_runtime.cuh)

### Equilibration and measurement

| Path | Verified preparation or integration | Output and continuation |
|---|---|---|
| `examples/KG/kg_uammd_equilibrate` | Stage 1 uses DPD plus FENE with displacement caps, default 4 × 100 steps. Stage 2 removes the cap for 50,000 steps. Stage 3 ramps DPD repulsion over 10 × 100 steps. The first three stages use velocity Verlet with the DPD interactor at kBT=1, γ=4.5, cutoff 1 σ and initial repulsion amplitude 25. Stage 4 runs WCA plus FENE with Grønbech–Jensen NVT. The default `--dt 0.01` is shared across all four stages, with Stage 4 at kBT=1, friction 0.5 and list skin 0.3. | Segment start and thermo at 100, 1,000, 100 and 10,000 local steps respectively. The WCA thermo also checks for nonfinite bonded energy. The stage limits are CLI controls, including `--stage4-steps` and `--max-stage`. The latter stops after a stage. Outputs derive from the input name as `_equilibration.thermo` and `_equilibrated.lammpsdat`. There is no periodic coordinate dump, explicit RNG-seed option or Stage-4-only resume in this driver. All stage count arguments must be positive. |
| Existing star E1 route `kg_assoc_star_equilibrate` | This is the preparer actually recorded for the concentrated controls. It audits star topology, has explicit `--seed`, independent `--dt-dpd 0.002` and `--dt-wca 0.01`, added Stage 3b relaxation and a WCA entry ramp/promotion option. Full-strength Stage 4 uses the same WCA/FENE and GJ parameters. | `--stage4-steps` controls the final segment. `--conformation-every` records aggregate permanent-backbone conformation diagnostics along with thermo and bond health. The output configuration has positions and velocities. Entry and promotion diagnostic modes exit without a usable final E1 snapshot. |
| Published non-associating campaign | The authorized executable takes a permanent-only E1 file via `--input FILE --arms F --narm N --non-associating` and a production seed. The front end sets `nu0=0`, and the event-loop guard skips chemistry and candidate searches. The temporary partner bank is empty, hence zero temporary forces and events. GJ uses dt=0.01, kBT=1 and friction 0.5 from `damp=2`. It retains the imported velocities. | Fixed 100 million steps in the campaign front end. Thermo TSV every 1,000 steps (10 τ), continuous COM and association topology every 10,000 (100 τ), v2 binary full-bead frames every 100,000 (1,000 τ). It writes native events, final associations, a final position/velocity snapshot, an atomic completion record, and a six-channel stress correlator sampled each step. The non-associating records contain no reversible events or edges. |
| Existing configurable `examples/KG/kg_uammd` | Takes the same LAMMPS data, uses the campaign's shared stress-aware WCA and permanent FENE force implementations and the same GJ integrator. It has no reversible association. Set skin 0.4 for parity with production. Retain the imported velocities. Leave the optional velocity reinitialization and periodic COM velocity removal disabled. | `--steps` and `--dump` are runtime controls. Full text dump includes step, box, stable ID, type, xyz and velocity, optionally gzip. It includes a step-zero frame. Permanent bonds and molecule IDs come from the input file. Thermo, stress-correlation cadence and alternating position/velocity restarts have independent controls. There is no explicit RNG-seed option in this driver. Use this path for bounded cadence exploration with the existing software. |

The measurement Hamiltonian is shifted WCA for all bead-type pairs and
permanent FENE for each backbone bond. WCA is
`4ε[(σ/r)^12 − (σ/r)^6] + ε` below `2^(1/6) σ` and zero above,
with σ=ε=1. FENE is `−K R₀² ln[1−(r/R₀)²]/2`, with K=30 and R₀=1.5 σ.
WCA already includes permanently bonded pairs. The FENE term supplies
only the spring. All beads, including solvent and type-2 ends, have
mass 1 and the same thermostat parameters. The DPD push-off and
reduced-strength WCA ramp are preparation only. Allocate no measurements
to those stages. The standard Stage-4 force templates and campaign
stress-aware kernels implement the same potentials and minimum-image
geometry. Their implementation and floating-point reduction order can
differ. The production inputs in the canonical manifest trace to the
non-associating front end built at
`c1e0b5d472dbf0c5e09274f8079cd92a92d7d3dd`. The campaign source,
force header and GJ integrator were checked against that revision.
The model is matched at the same finite timestep. Preserve the
established finite-timestep qualification for nonlinear observables.
[KG equilibrator](../../../../KG/kg_uammd_equilibrate.cu) ·
[Star E1 equilibrator](../../../kg_assoc_star_equilibrate.cu) ·
[Campaign front end](../../../kg_assoc_campaign_production.cu) ·
[Production implementation](../../../kg_assoc_production.cu) ·
[Configurable KG driver](../../../../KG/kg_uammd.cu) ·
[Compatibility evidence](../../nonassoc_compatibility_20261119/README.md)

A final LAMMPS data snapshot stores positions, velocities, topology
and box. Reading it can start a new NVT segment, with the same density
apart from text serialization. It does not restore the integrator's RNG
or continuous observer state. Keep segments distinct and never use a
time-correlation origin whose window crosses a snapshot restart.
Feeding a snapshot back to the KG or star equilibrator replays its
preparation stages. For extending a settled state, continue under full
WCA through the measurement driver in a new attempt instead. The
campaign's archival final-association file cannot resume a continuous
campaign. Its runtime `--steps`, `--frame-every` and output changes are
unavailable through the fixed campaign CLI, and `--com-every` is not a
bead sampling control.

## Candidate volumes and cost

Use the sealed R8a non-associating RMS Rg at polymer bead density 0.80
for all five architectures. These inputs use a common reference
concentration. For one star, target Ω with
`V_target = (4π/3) Rg_ref³ / Ω` and `ρp_arg = M / V_target`, with
`M = 1 + fN`. Bulk computes
`N_solv = llround[M(0.85 / ρp_arg − 1)]`, sets
`V = (M + N_solv) / 0.85`, and derives `L = V^(1/3)`.
It writes ±L/2 at default six-significant-digit stream precision before
raising coordinate precision. The matrix distinguishes the ideal side
from the side a LAMMPS reader will actually load and reports the resulting
densities. Total density inferred from those bounds is within
7.1 × 10⁻⁶ of 0.85 for the listed commands. The resulting
Ω values use the R8a proxy radius and the written bounds.

| f | N | Beads per star | R8a RMS Rg (σ) | Ω=0.05 L (σ) | Solvent | Total | Ω=0.02 L (σ) | Solvent | Total |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 10 | 31 | 2.51366 | 10.99886 | 1,100 | 1,131 | 14.92688 | 2,796 | 2,827 |
| 4 | 10 | 41 | 2.64856 | 11.58902 | 1,282 | 1,323 | 15.72952 | 3,267 | 3,308 |
| 6 | 10 | 61 | 2.82446 | 12.36000 | 1,544 | 1,605 | 16.77302 | 3,950 | 4,011 |
| 4 | 20 | 81 | 3.79349 | 16.59836 | 3,806 | 3,887 | 22.52780 | 9,637 | 9,718 |
| 4 | 40 | 161 | 5.41582 | 23.69780 | 11,151 | 11,312 | 32.16240 | 28,118 | 28,279 |

[Exact Bulk commands](BULK_COMMANDS.md) · [Machine-readable matrix](system_matrix.csv) ·
[R8a overlap table](/home/jramirez/UAMMD_KG/data/analysis/dynamics/molecular_conformations_v1/summaries/overlap.csv)

At the same density, particle updates and short-range neighbor work
scale approximately with particle count for equal simulated steps.
The Ω=0.02 boxes cost about 2.5 times as many particle updates and
payload bytes per frame as Ω=0.05. GPU occupancy, list rebuilding, I/O
and synchronization must be measured in the pilot before projecting
wall times. The initial CPU closest-pair diagnostic in the equilibrators
and configurable KG driver loops over all pairs. The largest proposed box
has roughly 400 million such comparisons per startup. The matrix gives
counts and the native v2 frame payload of 20 + 12 × total beads in bytes,
excluding its once-per-file topology header. For the largest box this is
339,368 bytes per frame, or 339 MB per 1,000 frames. A text dump including
velocities can be larger. A polymer-only stream for that box needs
1,932 bytes for xyz per frame at float32 before metadata. Compact scalar
and arm-vector records are smaller still.

## Validation of the dilute limit and periodic size

The two box sides are approximately 4.38 and 5.94 times the proxy Rg.
Both exceed twice the 1.122 σ WCA cutoff, so the pair cutoff fits.
These checks do not bound an extended arm or guarantee that a star
avoids its own periodic images. The (f=4,N=10) R8a control at density
0.20 already has RMS Rg≈2.825 σ. At that size the two target boxes would
give Ω≈0.061 and 0.024. Use both boxes initially, especially for N=40,
and measure their true Ω after equilibration. Use consecutive bond
minimum images to reconstruct the unwrapped star. Monitor max projected
span, branch-to-end quantiles, and the distance between backbone beads
and nonzero replicas of the same star using the reconstructed molecule
and lattice translations. Check all shifts capable of reaching within
the WCA cutoff, including shifts beyond adjacent images if the
reconstructed span requires them. Report the incidence by independent box
and block. If the smaller box shows appreciable image contact or the
shape/relaxation contrasts fail the precision rule below, add a larger box.
The two volumes are sensible starting candidates, with Ω=0.02 the stronger
initial dilute candidate. Their adequacy is an empirical result.

A one-star volume change simultaneously changes nominal star density
and image spacing. Rg and arm-size agreement tests static box bias.
Test vector, length and internal correlations independently because
solvent-mediated friction, thermostat dynamics and periodic size effects
can change time scales even when statics agree. At fixed bead density
there is no barostat or solvent exchange. The actual density remains
fixed throughout each MD segment. Per-particle Langevin thermostatting
also constrains the interpretation of solvent dynamics. Do not borrow
a finite-size hydrodynamic correction from a different thermostat.

Start with at least three independently generated and thermalized boxes
per architecture and level. Use independent box means as the units.
For each primary size and characteristic time, estimate the contrast
between levels with a Welch interval on the log scale. Use a prespecified
scientific equivalence margin tied to the intended downstream inference.
For example, if the permitted multiplicative error in inferred overlap
density is a factor of 1 + δρ, use `ln(1 + δρ)/3` for the
absolute log-Rg margin because the overlap density scales as Rg⁻³.
Similarly set the log-time margin by the uncertainty budget for
free-residence/arm-time comparisons and the size margin for arm
extension by the intended reported precision. Accept equivalence when
the whole two-sided 90% interval lies within the corresponding margins
(two one-sided tests at 5%). Choose those scientific budgets before
unblinding the box comparisons. An interval crossing a margin with
insufficient precision calls for more independent boxes or longer
averaging. A reproducible practically important volume shift calls
for larger boxes. Evaluate short/intermediate correlation bands and
positive tails as well as time point estimates.

Use one star per box for the primary reference. At equal nominal star
density a box of k stars needs k times the volume and roughly k times the
linear particle workload, with box side larger by (k^{1/3}) and
startup pair checks scaling roughly as (k^2). Several stars in one
box share solvent and can encounter one another. Averaging the stars
within it improves precision only to the extent that their estimates
are uncorrelated. The box remains the independent unit. If a volume
effect persists, a multi-star diagnostic at matched nominal density
varies L and also introduces real encounters. A companion larger
one-star box makes those effects easier to diagnose. Track interstar
contact and report explicitly if encounter-free conditional statistics
are used. Avoid treating the resulting multi-star ensemble as the
isolated-star reference by default.

## Equilibration and stationarity plan

1. **Prepare independent inputs.** Check actual counts, bounds, wrapped
   backbone lengths and topology in every generated file. Keep generators,
   equilibration attempts and measurement segments in separate directories
   with immutable input files and logs. Inspect the closest-pair diagnostic
   because Bulk allows overlaps. Use DPD push-off on generated inputs.
   Do not start hard WCA directly from random solvent placements.
2. **Use the recorded E1 route for tagged stars.** Prefer
   `kg_assoc_star_equilibrate` with its independent seeds, DPD timestep,
   Stage 3b and WCA ramp. The more generic KG equilibration program is
   useful for understanding the stages and can read the same input, but
   lacks the seed and molecular diagnostics of the recorded E1 path.
   The N=40 r001 historical control used 8 million full-WCA Stage-4 steps
   after its ramp. This duration is historical context. It establishes
   neither the dilute equilibration duration nor a minimum to copy.
3. **Monitor the full-strength WCA suffix.** Read temperatures, potential
   energies, pressure, min/max permanent bond length, Rg² and mean
   center-to-terminal squared distance from the E1 diagnostics. Check
   thermal stability and finite energies, verify every bond remains
   below R₀, and confirm box and solvent counts are preserved from the
   accepted file. Compare the first usable tail with later windows for
   each independent box. For N=40, include slow arm extension, Rg,
   gyration-shape and chord-bend diagnostics from the pilot. Verify
   stationarity before merging time origins across the usable suffix.
4. **Choose tail length from the data.** Estimate decorrelation using
   stationary pilot windows. Make contiguous drift blocks longer than
   the measured slow conformation scale and compare first/last late
   blocks. Across independent replicas, use the within-run late-minus-early
   shifts and their confidence interval on the same scientific precision
   scale as the volume equivalence test. Require compatible tail means
   across starts, stable distribution quantiles and stable correlation
   estimates on time splits. Increase the Stage-4 window for systematic
   shifts or unresolvable slow modes. Thermal stability alone is
   insufficient, particularly at N=40.

## Cadence pilot and independent information

R8a supplies a bound at a 1,000 τ stride. All N=10 control arm vectors
and extensions are already below 1/e at the first positive lag. The
concentrated N=20 control vector crosses at about 1,341 τ, while extension
is unresolved fast. N=40 crosses for the vector at about 5,676 τ and
for extension at about 1,084 τ. The control half-arm bend mode is
unresolved fast for all architectures, including N=40. Even the N=20
vector and N=40 extension crossings are only just bracketed by the
coarse positive lags. The dilute-mode times could differ from these
reference values. [Resolved and unresolved R8a times](/home/jramirez/UAMMD_KG/data/analysis/dynamics/molecular_conformations_v1/summaries/arm_times.csv)

First run bounded pilots at Ω=0.02 for (f=4,N=10) and (f=4,N=40),
with a second-volume check on both. The shorter arms screen early
modes and N=40 screens the long observation window. Screen one pilot
for each remaining architecture before fixing its cadence. For highly
resolved early diagnostics, use a short dense burst subject to the
disk budget, plus a longer lower-rate segment for the slowest vectors.
An existing solution is the variable-`--dump` KG executable with
`--dump-gz` if the pilot I/O benchmark supports it. A dense burst as
fine as one integration step is possible in principle for the early
resolution check. Measure its overhead first, especially in the
28,279-particle box. Select a practical first stride substantially
finer than 1,000 τ against a fixed budget. Refine the pilot by an
integer factor if the first nonzero lag has appreciable unexplained
decay or the (1/e) bracket is only one interval from zero. Keep the
same dt for every trial. Downsample the finest trace on aligned
grids and look for the coarsest grid that reproduces the early decay,
resolved crossing and integrated-correlation estimates within their
box/block uncertainty and the required precision. This procedure
selects a cadence rather than assuming one from the concentrated data.

Estimate signed vector, star-mean vector, centered arm-extension and
internal-mode correlations. Use enough separated lags to resolve the
fastest decay and a long window for the slowest lab vector and
rotation-invariant mode. Extend if a crossing or the late-noise/tail
assessment is still window-dependent. Test robustness with first/last
stationary windows and progressively longer truncation. Track origins
versus lag and use blocks that contain the requested lag windows.
The number of stored frames is not the independent sample count.
For stationary scalar averages, T/(2τ_int) based on the integrated
autocorrelation time τ_int in the usable continuous block is
a planning estimate. For vector correlations and crossing times,
estimate between-box and long-block variance of the lagged products
and resulting times. Allocate more wall time or independent replicas
until the uncertainty budgets for overlap and relaxation are met.
A power law, unresolved tail or unstable positive-portion integral
does not justify a definitive duration estimate.

For future free-residence comparisons, hold the distinction between
dilute reference arm times, concentration-matched control arm times,
and arm relaxation while free in the associating ensemble. Compare
R8a survival at the measured reference times with uncertainty and
state whether the relevant mode is orientational or internal. A
free interval longer than one reference time does not establish
complete conformational equilibration.

## Production output specification and gaps

For each retained sample record step, time, box/reference identity,
and per-star Rg² over the branch and all arm beads with equal mass.
Record per arm, keyed by branch and terminal IDs, the full
branch-to-terminal vector **R**, R², and |**R**|.
Use the same permanent-backbone unwrapping as R8a. Record the two
half-arm chord vectors **A** and **B**, so their cosine, chord
lengths, and lab-frame segment-orientation correlations are recoverable.
The internal scalar correlations of |**R**|, chord lengths and the
angle cosine between **A** and **B** subtract each arm's stationary
mean. These scalars remove rigid rotation and translation. Lab
arm-vector, half-arm vector and star-averaged arm-vector correlations
retain rigid rotation. An optional contour mode can use translation-free
cosine weights applied to backbone-ordered positions and a stated
normalization. A vector mode still rotates. An optional invariant
inter-arm angle or gyration eigenvalue can test additional internal
relaxation when a single bend mode misses it. A body-frame method
would need comparison against rigid rotations and flexible-arm
rearrangements before scientific use.

Use the existing full text dump for bounded pilots and parse by
stable IDs using the permanent topology from the deposited input.
R8a already contains the backbone and conformation computations for
the native v2 binary format. Its current campaign driver assumes 1,000
fixed-cadence frames and synchronized COM. A future adapter would
accept variable snapshot counts and either the text dump or the proposed
compact stream. Do not feed KG text dumps into R8a as if they were
native campaign binary frames.

For longer runs, a minimal optional observer would write topology
identity and units once, then streamed binary records or TSV with
explicit step, τ, stable star/arm IDs, Rg², branch-end vector and
half-arm chords. Buffer writes and synchronize the position snapshot
before writing. Use independent observables and full-particle snapshot
cadences, with a retained start and final configuration and periodic
validation frames with box and stable IDs. Cross-check online values
against the offline R8a geometry functions on common frames, verify
invariance to particle ordering, translations and PBC, and assess
writer cost in the pilot. Keep the force kernels, integrator,
thermostat and RNG paths identical. An adjustable bead-output cadence
in a separate, provenance-bound campaign derivative is an alternative
to the observer. The campaign stress correlator is not needed to
measure dilute arm times. Do not change the authoritative campaign
binary, and do not adjust any force or thermostat parameters to
reduce I/O.

## Manual execution outline

After design approval, build or locate the matching audited binaries
on titan and use the exact [Bulk commands](BULK_COMMANDS.md) for the pilot
cases. Run the E1 preparer and the bounded configurable KG pilot with
independent directories. The placeholders below are deliberate pilot
decisions. Use positive integer step counts and intervals, the case's
architecture, and a distinct E1 seed. Archive the input hash, RNG-seed
policy, compiler, binary hashes and exact commands with each attempt.

```bash
# From a fresh equilibration attempt directory on titan
"$repo/examples/KG_Assoc/kg_assoc_star_equilibrate" \
  --input "$generated_file" --output state.e1.lammpsdat --diagnostics diagnostics.tsv \
  --arms "$f" --narm "$N" --seed "$e1_seed" \
  --temperature 1 --friction 0.5 --sigma 1 --epsilon 1 --fene-k 30 --fene-r0 1.5 \
  --dt-dpd 0.002 --dt-wca 0.01 --wca-ramp --wca-ramp-steps 500 \
  --stage4-steps "$stage4_steps" --conformation-every "$eq_diag_steps"

# From a fresh measurement attempt directory containing a copy of the E1 snapshot
"$repo/examples/KG/kg_uammd" --input pilot.lammpsdat --steps "$pilot_steps" \
  --dt 0.01 --temperature 1 --friction 0.5 --sigma 1 --epsilon 1 \
  --fene-k 30 --fene-r0 1.5 --skin 0.4 \
  --dump "$pilot_dump_steps" --dump-gz --thermo "$thermo_steps" \
  --restart "$checkpoint_steps" --ncorr "$stress_sample_steps"
```

With the existing KG pilot, there is no explicit RNG override and
hence no reproducible stochastic continuation promise. Choose a nonzero restart interval that divides the requested
pilot length when the final state must be saved. Copy a verified restart
into a fresh run directory before further continuation. A production
choice requiring a fixed RNG seed and compact high-rate observables
needs the separately reviewed observer or seed-control change. After
the sampling and stationarity gates, compare the two Ω levels for
every architecture and extend only unresolved cases. Report Rg,0
and its history-level uncertainty, the accepted box size, actual
`Ω₀ = (4π/3) Rg,0³ / V`, the arm time estimators and observed lag
support. Then populate the isolated-star overlap fields in a new
comparison with `n*_star = 3/(4π Rg,0³)` and `ρ*p = M n*_star`.

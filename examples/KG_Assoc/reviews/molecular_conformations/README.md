# R8a molecular dimensions, arm relaxation and free sticker residence

## Execute on titan

```bash
cd /home/jramirez/UAMMD_KG
git pull --ff-only origin KremerGrest
unset PYTHONPATH PYTHONHOME
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR="$(mktemp -d)"
script=examples/KG_Assoc/reviews/molecular_conformations/R8A.txt

/usr/bin/python3 "$script" --check
/usr/bin/python3 "$script" --conformations
/usr/bin/python3 "$script" --arm-dynamics
/usr/bin/python3 "$script" --free-residence
/usr/bin/python3 "$script" --summarize
```

The work uses system Python with NumPy, SciPy and Matplotlib, and a
C++17 compiler. Use the same environment for
`/usr/bin/python3 "$script" --status`. Repeat an interrupted stage to
resume. Stages lock independently and validate history identities and
product sizes and hashes before reusing a complete attempt. A fresh
attempt preserves any interrupted one. Each stage reports history
progress. The chemistry stage can run independently. Arm dynamics
runs in either order with conformations. Run conformations first to
reuse sealed arm features and avoid another raw bead/COM pass.

Use `--smoke` for two bead histories with 64 frames each and one complete
associating chemistry history. Query it with `--status --smoke-output`.

The production output directory is
`/home/jramirez/UAMMD_KG/data/analysis/dynamics/molecular_conformations_v1/`.
Each stage has `histories/<system>/<replica>/attempt-*` and a run manifest.
Summarization verifies stage products and reads tabulated results.
Start with `summaries/report.md`, `summaries/overlap.csv`,
`summaries/free_arm_comparison.csv` and `summaries/r8b_requirements.csv`.
`summaries/r8a_review_figures.zip` contains the report, editable figures
and their CSV inputs. After extraction, for example, run
`/usr/bin/python3 figures/arm_vector.py` from the archive root.

## Molecular dimensions

The stage authenticates the native v2 full-bead and corrected continuous
COM files against R4 and production receipts. It borrows the established
binary header parser and stream stride check. Stable IDs and permanent
bonds identify each tree, unique functionality-degree branch point,
and arm paths. Only polymer bead types 1 and 2 enter these trees.
Solvent beads contribute to the total bead count only. A branch-rooted
contour sum reconstructs each molecule with consecutive minimum-image
bond vectors. It checks the permanent-bond FENE limit and independently
compares every retained equal-mass COM with the concurrent corrected
R4 COM modulo the box. Neither a wrapped independent-bead average nor a
time-unwrapping rule with assumed winding is used.

The outputs retain per-frame and per-star Rg², Rg, extension and
asphericity, per-arm means and fluctuations, fixed-bin distributions,
first/second half differences and ten temporal blocks. Asphericity is
(3/2) tr(G²)/tr(G)² − 1/2 for gyration tensor G. Arm identities use the
first bead following the branch point. The within-star arm SD is computed
across the arms at each frame and then averaged. Independent histories
supply system uncertainty. Stars, arms and temporal blocks are correlated.

The overlap table uses the finite-concentration RMS Rg and 3/(4πRg³).
Multiplying by the beads per star gives the geometric polymer-bead
overlap indicator, and division gives the sampled-to-geometric overlap
ratio. Terminal density includes all permanent arm ends. The controls
have zero active sticker density. The isolated-star fields remain blank
until dilute Rg,0 is available. Conformational stationarity in slow
systems, especially N=40, retains its earlier production qualifications.

## Arm correlations and resolution

The conformation stage caches four float32 features per arm and frame
in the sealed attempt, approximately 64 MB for a full 1,000-star,
four-arm history. The calculation uses one history at a time.
The branch-to-terminal vector and the per-frame average arm vector
remove translation. Both retain whole-star rotation. The scalar
extension and the cosine between the two half-arm chords remove
translation and rotation. Their fluctuations are centered separately
for each arm over the analyzed window. The chord observable is an
internal bending diagnostic and need not share an orientational or
extension time. No body-frame fit is used.

The FFT evaluates the linear, all-origin correlation at each observed
lag. The numerator is divided by its origin count and the lag-zero
second moment (or variance for scalar fluctuations). All measured signs
and support are preserved. A first measured point at or below 1/e is
unresolved fast. A crossing must be bracketed by positive-lag samples
for linear interpolation. Other curves can be unresolved slow or
undefined. The summary preserves how many histories resolve each
quantity. A positive-portion integral is supplied only when a resolved
1/e crossing is followed by a supported first zero in the first half
of the lag window and at least three subsequent nonpositive points
including that zero among four measured lags. This is a finite
truncated estimate. Early and late window crossings describe
sensitivity without supplying extra replicas.

## Chemistry and comparisons

The scanner reuses R3 event grammar and the R5 ordered valence-one
interpretation. The accepted E2 bank initializes reciprocal partners.
Every event checks its native sticker identities and 1 τ sweep grid.
A break starts two incident free intervals. A formation closes the
two free intervals associated with its sticker endpoints. The native
sweep can revisit a sticker through a different candidate, so the
scanner retains zero-duration intervals and file order. It retains age
zero and age one separately. Checks include exact R3 event and final
partner totals, and R5 all-endpoint same-sticker rebinding and
never-bound totals.

An initially free sticker has unknown age and is accounted for
separately. A known-origin free interval still open at the endpoint
is right censored. Each completed interval is classified first as
same sticker, then as a different intrastar sticker, a different
sticker on the old partner star, or a new star. The intrastar
destination count independently includes returns to an original
intrastar sticker. Exact age histograms preserve the completed
partner-conditional distributions and censoring counts. Kaplan–Meier
uses incident spells, including tied age-zero events. The unrestricted
mean is supplied only when survival reaches zero, and restricted
mean is reported through 10,000 τ where supported.

Reference comparisons use the same-density non-associating system.
All three reference histories must resolve the measure to use its
mean time. Unanimously fast or slow trajectories support one-sided
bounds. Free survival is evaluated per associating history with the
non-associating reference time held fixed. This is a descriptive
comparison rather than a free-state autocorrelation. Values at
1,000 and 2,000 τ quantify survival over one or two snapshot spacings.
Event-resolved memories at reassociation would need synchronized,
finer conformational output. The requirements table lists the
unique dilute architectures and the measured resolution limits
before choosing an R8b pilot cadence. No new simulation machinery
is introduced.

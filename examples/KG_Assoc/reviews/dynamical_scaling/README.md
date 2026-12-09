# R10 Dynamical scaling

R10 uses the 69 published history-level results, including the 24 matched
non-associating controls. It reads canonical manifests and derived CSVs. The
workflow runs on CPU and has no simulation dependency.

## Run on titan

```bash
cd /home/jramirez/UAMMD_KG &&
git switch KremerGrest &&
git pull --ff-only origin KremerGrest &&
r10=examples/KG_Assoc/reviews/dynamical_scaling &&
env -u PYTHONPATH -u PYTHONHOME PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 \
  /usr/bin/python3 -m unittest discover -s "$r10" -p test_r10.py &&
"$r10/launch.sh" --check &&
"$r10/launch.sh"
```

Check progress with
`./examples/KG_Assoc/reviews/dynamical_scaling/launch.sh --status`.
Each launch creates a new attempt in
`data/analysis/dynamics/dynamical_scaling_v1/`. It prints the attempt path.
A successful attempt contains `report.md`, `tables/`, `figures/`, `run.log`
and an atomic `complete.json` with input and output hashes and the analysis
configuration. On failure, see `run.log`. A rerun creates a fresh attempt and
preserves prior evidence. Every figure can be regenerated with
`/usr/bin/python3 /path/to/figure.py` using the CSVs in the same attempt.
Use the system Python with NumPy, SciPy and Matplotlib. The launcher clears
Python user overrides to avoid the SciPy import mismatch seen on titan.

## Sources and definitions

| Observable | Existing analysis | R10 definition |
|---|---|---|
| Stress | R1 signed multiscale correlations, R3 comparison | First downward crossing of absolute G=0.01 starting at 102.4 τ. |
| Viscosity | R2 primary totals, cumulative curves and fits, R3 tail sensitivity | Per-history published total, integral at the published cutoff and identifiable primary tail. The common finite cutoff for matched excess is the smaller of the two published cutoffs. |
| Bond lifetime | R3 | Continuous bond survival 1/e. |
| Partner persistence | R5 | Renormalized sticker-partner survival 1/e with returns to the same partner. |
| Sticker-free time | R8a | Incident sticker-free survival 1/e. |
| Interstar-edge lifetime | R7 | Continuous simple edge survival 1/e. Bond turnover can leave an interstar edge intact. |
| Diffusion and MSD | R4 | Direct use of the qualified laboratory late-window D. Global COM-subtracted MSD is lab MSD minus the MSD of the instantaneous mean star position. |
| Geometry and memory | R8a, R8b and R8c | Principal Rg² measured at finite concentration. Dilute radii, overlap labels and predictions of reassociation memory are separate. |
| Structure | R3, R7 and R9 closure | Intramolecular bonds are excluded from interstar bond density. Each intermolecular bond counts once. Degree and cores use the simple graph. Excess clustering is observed minus Null B. Wrapping is the measured finite-box probability. |

Preflight checks canonical manifests, R1/R2/R5 history inventories, R5b COM
identities against R4 and production manifest hashes, and completed R7/R8/R9
table receipts. For older CSVs without an individual published digest, the
attempt records the actual SHA-256 and uses the publication's history identity.
Version paths are explicit in `inputs.py` so later attempts do not silently
pick a different scientific publication.

## R10a Stress shifts

Compare Ea4 with each Ea6/8/10 trajectory from the same E1 family. At each
fixed reference window, compare signed G4(t) with b G_Ea(a t) on 100
uniformly log-spaced times. Interpolate signed ordinates linearly in log time.
Keep original lag zero and all negative stress observations in the input tables.
The horizontal diagnostic minimizes RMS error divided by the RMS Ea4 modulus.
The primary comparison uses b=1. The secondary diagnostic permits positive
b from 0.1 to 10. The optimized shift is searched on a log grid and refined
locally over a from 0.25 to 512 within measured support. Candidate fits use
positive lags with at least 100 pairs. The fixed primary window is 256–4,096 τ,
with 128–2,048, 512–8,192 and 32–512 τ sensitivity windows. The early
window allows comparison to large time shifts. Physical shifts use
τ_Ea/τ_Ea4 and may fall outside the empirical search bounds if covered by
measured lags. A physical shift without complete overlap is marked unavailable.
Negative fractions, reference and target lag coverage, bin counts and bound
hits flag fragile comparisons. A dense evaluation grid is integration
weighting and does not increase statistical sample size.

ΔG subtracts the matching E1 control on the identical published lag grid.
It is a diagnostic difference. The cutoff-matched viscosity difference is also
reported separately. The signed-curve figure illustrates the intermediate
window and the tables retain the full measured range, including the noisy
terminal region. Only direct R2 viscosities enter the primary joint comparisons.
R2 Ea8, Ea10 and EE12 provisional totals and the R3 alternative-tail
sensitivities remain available with their qualifications.

## R10b–d Transport, scattering and rheology

MSD normalization uses each history's finite-concentration rms Rg. Time
normalization uses the separately published 1/e bond and partner clocks.
Both reference frames retain finite-time mobility MSD/(6t). Only R4-resolved
laboratory diffusion enters D-based ratios. Global COM subtraction removes
translation by the full population mean and does not track the local network.
Normalization by intermolecular bond density and star number density makes
no assumption about the concentration of mechanically active strands.

R5 and R5b are retained as separate scattering sources. R5 crossings below
the first sample are explicitly unqualified in R10. R5b retains its published
history and group statuses and bounds. Apparent diffusivity is
1/(q²τ_s) for the resolved groups with three qualified histories. The tables
carry 1/q and the wavelength 2π/q separately. A same-frame comparison with
asymptotic D is available only in the laboratory frame.

The transport and rheology tables describe total motion and stress. They
do not assign independent walking or hopping diffusivities to the
connectivity-conditioned intervals characterized in R6.

For the Gaussian comparison, use exp(−q² MSD/6) separately for each history
and frame before averaging. R4, R5 and R5b use all possible origins on the
same verified continuous 100 τ frame grid. Check per-lag origin and star
counts. Only retain shared measured lags. The missing-lag count is reported
rather than filled by interpolation or extrapolation. R5 reciprocal-axis
averages and R5b deterministic angular quadrature remain separate. The
isotropic Gaussian model can fail because of directional anisotropy or
higher displacement moments. The residual screen is descriptive and uses
|mean residual| ≥0.05 with a nominal pointwise history interval excluding zero.

## Uncertainty and interpretation

Ratios of matched observables are formed history by history using the
original E1 family. Shared controls and the Ea4 reference introduce
correlations between estimates from different states. System tables report
number of available histories, mean, between-history sample SD and nominal
95% Student intervals when at least two histories contribute. Conditional
interpretation of incomplete results must retain the reduced coverage.
Resolved scattering summaries require all three histories. Plots displaying
error bars use between-history SD. No correlated lags, q values or
time origins count as additional experimental units.

Use the central Ee=8 Ea series to compare changes in kinetic clocks with the
observed range of degree, conversion, core and excess clustering. Compare the
Ee series at Ea=4 and the density, arm-length and functionality series
separately. No universal exponent or causal control is inferred from these
small series. The N=40 preparation and dilute-reference uncertainty,
Ea10/EE12 terminal-stress limitations and R4 unresolved D are retained.
Dilute-reference free-arm memory is a model prediction for reassociation,
with its original R8c limits. These finite boxes do not establish a
thermodynamic-limit threshold or mechanical rigidity.

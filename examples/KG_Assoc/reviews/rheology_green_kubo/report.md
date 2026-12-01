# Practical Green–Kubo viscosity estimates

Twenty systems admit a useful direct estimate from the measured cumulative
integral. Three central-geometry systems use a single-exponential terminal
correction. At fixed (E_e=8), increasing (E_a) from 4 to 8 increases the
estimate from 92.8 to 970. The (E_a=10) estimate is about 2,740 and the
(E_e=12, E_a=4) estimate is about 2,230. Both are poorly constrained by
the spread of the three histories.

## Integration and uncertainty

Each of the 69 signed stress histories was reread with the established
six-channel parser. The stress file, temperature companion and native
completion matched their authenticated receipts, and all 195 lag/count
pairs and signed moduli matched R1 exactly. The composite trapezoid uses
the original lag spacings, including the measured lag-zero point. Through
(t=1.28), the first interval contributes 0.360–0.639 across histories,
and negative trapezoids contribute as much as −0.682. The net signed
integral over this early span is 2.47–3.03. This matters for the lowest
viscosity systems, whose full estimates start near 5.4.

The direct estimate is the mean of the three integrals at a common
observed cutoff chosen after inspecting the stress decay and cumulative
curve. Cutoff sensitivity is the minimum and maximum of the system mean
over all measured endpoints in the stated window. These windows avoid
the very late random walk of the integral. A wider window generally
increases scatter as the underlying pair support falls. At (f=6,N=10)
with association, the integral falls from about 113 near (t=7{,}864)
during a coherent negative lobe. The direct estimate near 94 uses the
flatter region after that lobe. The later direct estimates for (E_a=6),
(E_e=10), and (N=40) retain moderate reliability.

The nominal 95% history intervals use Student's (t) with two degrees
of freedom. Direct intervals are centered on the reported estimate.
Extrapolated intervals are centered on the mean of the three independently
fitted history estimates. The reported extrapolated point estimate uses
the ensemble-mean stress fit. The two centers can differ, especially for
(E_e=12). Negative lower limits indicate imprecision in a nominal
interval. Pair counts indicate correlation support. They do not enter
the replica statistics or serve as effective sample counts.

## Terminal corrections at F04/N10/ρp=0.80

The primary fits regress (log G) against measured time over a contiguous
region with positive ensemble and replica values and visibly declining
stress. All included bins receive equal weight. These fits describe the
resolved decay in each chosen window. Alternate earlier and later windows,
plus an earlier matching lag with the primary fit fixed, give within-model
sensitivity. The very late bins are excluded. The extrapolated integral
is the sum of the measured signed integral to (t_c) and (A	au e^{-t_c/	au}).
The complete fit file includes fitted and observed (G(t_c)), residual
scale, all variants, and one independent fit for each history per variant.

| (E_e,E_a) | Fit window in τ | (t_c) | (A) | (	au) | Measured + tail | Tail fraction | Pooled window/match range |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8, 8 | 20,972–73,400 | 73,400 | 0.0220 | 39,733 | 832 + 138 | 14% | 970–987 |
| 8, 10 | 31,457–146,801 | 146,801 | 0.0211 | 126,987 | 1,899 + 844 | 31% | 2,540–2,944 |
| 12, 4 | 20,972–73,400 | 73,400 | 0.0322 | 67,743 | 1,488 + 738 | 33% | 2,154–2,282 |

The (E_a=8) histories give primary estimates of roughly 941–1,007.
The (E_a=10) histories give 1,847–4,433, with fitted timescales from
82,000 to 169,000. For (E_e=12), two histories give roughly 1,340–1,390
while r002 gives about 4,890 with a much slower decay. The primary
(E_a=10) and (E_e=12) windows each span less than one fitted e-fold.
The narrow pooled sensitivity ranges therefore capture only the tested
choices within a single exponential model. They do not bound model-form
error or resolve the terminal timescale of these two systems.

## System comparisons

- At the central geometry the control is 22.5 and (E_e=4,E_a=4) is
  24.2. The nominal paired interval for the enhancement includes one.
  With (E_a=4), increasing (E_e) through 6, 8 and 10 raises the
  direct estimate to about 39.6, 92.8 and 363. At (E_e=12) the increase
  continues descriptively, with much wider uncertainty.
- At fixed (E_e=8), (E_a=4,6,8,10) give about 92.8, 215, 970 and
  2,740. The (E_a=8) enhancement is about 43×, with a nominal
  family-paired interval of 41–45×. The (E_a=10) point enhancement
  of about 122× and (E_e=12) of about 99× should be read as approximate.
  The paired intervals are about 39–362× and 15–587×, respectively.
- At fixed (f=4,N=10,E_e=8,E_a=4), increasing polymer density from 0.20
  to 0.80 raises the direct estimate from 14.4 to 92.8. The matched
  controls rise from 5.39 to 22.5, and the enhancement rises from
  2.67× to 4.12×.
- At fixed density 0.80 and (N=10), associated estimates for (f=3,4,6)
  are about 82, 93 and 94, with considerable overlap in history
  intervals. At fixed (f=4), increasing (N) from 10 to 40 raises the
  associated estimate from about 93 to 176, while the control rises from
  22.5 to 98.4. The enhancement correspondingly drops from about 4.12×
  to 1.79×.

The point enhancement is the ratio of the two reported estimates. The
paired interval uses the three within-E1-family log ratios and is
centered on their geometric mean. A separate sensitivity range uses
the two endpoint or fit ranges. E1 pairing identifies the preparation
groups. Strong covariance is not assumed.

The original E1 provenance gaps, finite-timestep uncertainty and possible
N=40 slow conformational relaxation still apply. The (E_a=10) production
starts retain the E2 88M qualification and unresolved r003 triangle and
conformation regime. Initial GPU state readback and the runtime candidate
oracle retain their original `not_performed` status.

## Master viscosity table

Viscosities are in (epsilon	au/sigma^3). The CSVs contain full
precision, exact cutoffs, individual estimates and original qualifications.
[Viscosities](viscosity.csv) · [Fit details](fits.csv) · [Enhancements](ratios.csv)

| System | η | Nominal 95% history interval | Method | Cutoff τ | Tail | Reliability |
|---|---:|---:|---|---:|---:|---|
| `F03_N010_RP080_EE08_EA04` | 82.5 | [38.2, 127] | direct | 1.05e+04 | 0 | moderate |
| `F03_N010_RP080_NONASSOC` | 19 | [15.8, 22.3] | direct | 2.62e+03 | 0 | good |
| `F04_N010_RP020_EE08_EA04` | 14.4 | [13.3, 15.5] | direct | 7.86e+03 | 0 | good |
| `F04_N010_RP020_NONASSOC` | 5.39 | [4.69, 6.08] | direct | 1.97e+03 | 0 | good |
| `F04_N010_RP040_EE08_EA04` | 35.8 | [32.2, 39.4] | direct | 1.05e+04 | 0 | good |
| `F04_N010_RP040_NONASSOC` | 9.49 | [8.91, 10.1] | direct | 2.62e+03 | 0 | good |
| `F04_N010_RP060_EE08_EA04` | 60.3 | [49.2, 71.5] | direct | 7.86e+03 | 0 | good |
| `F04_N010_RP060_NONASSOC` | 14.9 | [14.1, 15.8] | direct | 2.62e+03 | 0 | good |
| `F04_N010_RP080_EE04_EA04` | 24.2 | [21.4, 27.1] | direct | 1.97e+03 | 0 | good |
| `F04_N010_RP080_EE06_EA04` | 39.6 | [37.7, 41.5] | direct | 5.24e+03 | 0 | good |
| `F04_N010_RP080_EE08_EA04` | 92.8 | [90.9, 94.7] | direct | 1.05e+04 | 0 | good |
| `F04_N010_RP080_EE08_EA06` | 215 | [117, 313] | direct | 4.19e+04 | 0 | moderate |
| `F04_N010_RP080_EE08_EA08` | 970 | [883, 1.05e+03] | exponential | 7.34e+04 | 138 | moderate |
| `F04_N010_RP080_EE08_EA10` | 2.74e+03 | [-560, 6.29e+03] | exponential | 1.47e+05 | 844 | poorly constrained |
| `F04_N010_RP080_EE10_EA04` | 363 | [308, 419] | direct | 4.19e+04 | 0 | moderate |
| `F04_N010_RP080_EE12_EA04` | 2.23e+03 | [-2.52e+03, 7.59e+03] | exponential | 7.34e+04 | 738 | poorly constrained |
| `F04_N010_RP080_NONASSOC` | 22.5 | [19.7, 25.4] | direct | 5.24e+03 | 0 | good |
| `F04_N020_RP080_EE08_EA04` | 109 | [66.1, 152] | direct | 1.57e+04 | 0 | moderate |
| `F04_N020_RP080_NONASSOC` | 45.9 | [38.5, 53.3] | direct | 7.86e+03 | 0 | good |
| `F04_N040_RP080_EE08_EA04` | 176 | [109, 243] | direct | 3.67e+04 | 0 | moderate |
| `F04_N040_RP080_NONASSOC` | 98.4 | [85.9, 111] | direct | 2.1e+04 | 0 | moderate |
| `F06_N010_RP080_EE08_EA04` | 94.1 | [75, 113] | direct | 2.62e+04 | 0 | moderate |
| `F06_N010_RP080_NONASSOC` | 23.5 | [21.3, 25.7] | direct | 2.62e+03 | 0 | good |

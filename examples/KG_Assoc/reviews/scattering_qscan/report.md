# Star COM self scattering at six specified wavevectors

R5's original reciprocal-shell results are preserved. This extension uses
$q=0.01,\ 0.0333,\ 0.1,\ 0.333,\ 1.0,\ 3.33$ σ⁻¹ exactly. These are arbitrary
self-scattering magnitudes. The phase uses continuous unwrapped COM
displacements from the authenticated R4 coordinate streams.

Each history averages over stars, every valid origin for the selected lag,
and four equal-weight body-diagonal axes $(1,\pm1,\pm1)/\sqrt{3}$. Cosine
symmetry includes the opposite directions, giving eight sphere points.
The axes integrate the isotropic second moment exactly. The angular
convergence check additionally computes the Cartesian axes and uses a
seven-axis rule with weight 2/15 per Cartesian axis and 3/20 per diagonal
axis. This integrates the isotropic fourth moment exactly. The check covers
r001 of the central control, Ee=8/Ea=4, Ee=8/Ea=10 and Ee=12/Ea=4, and both
frames in the two slow cases. Angular sampling is deterministic and the
check addresses these cases rather than certifying an exact spherical
average for every history.

The R5 sine and cosine FFT autocorrelation averages all origins on the
100 τ frame grid at each retained integer separation. The phase may
be reduced modulo $2\pi$ without changing the cosine. No displacement
is folded and there is no trajectory interpolation. The last analyzed
lag is 900,000 τ, with 1,000 origins per star. The analytic value at zero
lag is one. The CSVs list positive lags. Ensemble means and nominal
95% intervals use the three independent histories. For the three slow
central systems, relative curves subtract the instantaneous mean star
displacement before projection. Laboratory curves remain the primary
observable and are retained separately.

A resolved crossing is interpolated between positive measured lags.
Below $1/e$ at the first positive lag gives **too fast**, with an upper
bound of 100 τ. No crossing through the last lag gives **too slow**, with
a lower bound of 900,000 τ. A crossing followed by at least two consecutive
retained lags more than 0.03 above $1/e$ is **uncertain**, as is a mismatch
among the ensemble and history classifications. Uncertain cases retain
their individual evidence without a system-level numerical time or bound.
The output distinguishes the crossing of the mean curve from the mean and
interval of the three individual crossings.

## Resolution across the six q values

Counts below are physical systems, with three histories in each system.
The laboratory tally covers all 23 systems at each q. The separately
reported relative-frame tally covers the three slow central systems.

| q [σ⁻¹] | Lab resolved | Lab too fast | Lab too slow | Lab uncertain | Relative resolved / 3 |
|---:|---:|---:|---:|---:|---:|
| 0.01 | 0 | 0 | 23 | 0 | 0 |
| 0.0333 | 9 | 0 | 14 | 0 | 0 |
| 0.1 | 21 | 0 | 0 | 2 | 0 |
| 0.333 | 23 | 0 | 0 | 0 | 3 |
| 1.0 | 23 | 0 | 0 | 0 | 3 |
| 3.33 | 2 | 21 | 0 | 0 | 0 |

All relative-frame cases at q ≤ 0.1 are too slow. The three at q=3.33
are too fast. The laboratory uncertainties at q=0.1 occur for central
Ee=8/Ea=10 and Ee=12/Ea=4. In each, some individual histories cross and
others stay above 1/e. At q=3.33, only the associated and control N=40
systems resolve a crossing. Their times, approximately 128 and 120 τ,
are interpolations in the first measured bracket, 100–200 τ. The other
21 systems have the upper bound of 100 τ.

## Diffusive scaling and collective motion

For the nine systems resolved at both q=0.0333 and 0.1, the two-point
exponent in τq proportional to q⁻ᵖ ranges from **1.996 to 2.036**.
Their measured time over 1/(Dq²) is 0.988–1.025 at q=0.0333. At q=0.1 the
ratio is 0.968–1.020 across all 20 systems with resolved R4 D. It is
0.909–0.993 at q=0.333 and 0.281–0.899 at q=1.0, where relaxation is
substantially faster than the late-diffusion prediction in several systems.
The measured small-q times support diffusive scaling over the range that
relaxes within this record. At q=0.01 there are only lower bounds. The
three slow systems without resolved R4 D have no diffusive prediction
or ratio, even where scattering itself gives a resolved crossing.

At q=0.333, subtracting collective motion changes the central crossings
from about 59,400 to 91,600 τ for Ee=8/Ea=8, from 112,900 to 411,000 τ for
Ee=8/Ea=10, and from 102,600 to 293,400 τ for Ee=12/Ea=4. At fixed Ee=8,
the laboratory crossing grows across Ea=4, 6, 8 and 10. The corresponding
Ee series at fixed Ea=4 also shows progressively longer relaxation.
The relative-frame contrast supports a substantial collective contribution
to the laboratory decay in the slow systems. It does not identify a unique
network-frame relaxation.

## Angular check and remaining limits

The four-axis and seven-axis rules give the same resolution classification
for all 36 checked history/frame/q cases. Among the 17 checked resolved
crossings, the median shift is 0.058% and the maximum is 2.65%. The largest
first-lag change is below 0.00005. Late shapes are less converged. The largest
observed difference is 0.173 in Ee=12/Ea=4 r001 at q=0.1 and 900,000 τ
(the estimates are approximately −0.203 and −0.031). These results support
the checked crossing classifications, with quantitative angular sensitivity
for some late tails. The orientation check is a subset of histories.

The extension provides input for R6 at well-resolved wavevectors such as
0.1 and 0.333 σ⁻¹, with the mixed slow cases at 0.1 kept explicit. The COM
cadence remains 100 τ and still limits displacement attribution during
short attachment changes. Original R5 curves, R4 diffusion estimates and
earlier scientific qualifications remain intact.

[System relaxation table](relaxation.csv) · [Counts](resolution_counts.csv) ·
[Orientation check](orientation_check.csv) · [Small-q exponents](q_scaling.csv)

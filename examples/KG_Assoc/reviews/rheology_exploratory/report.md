# Exploratory stress relaxation across 69 production histories

All 23 systems show substantial stress relaxation over the observed lag range.
The clearest systematic differences are the larger intermediate-lag modulus
with association and the more persistent positive signal for high Ee or high
Ea at the central geometry. The longest lags have weak support and substantial
between-history uncertainty. Terminal relaxation remains unresolved.

## Data and statistical scope

The analysis used the 45 associating and 24 non-associating production
histories on titan. Each stress file, its thermodynamic temperature companion,
and native completion were verified against the canonical manifest and the
authenticated receipt. The established parser verified the six finite
volume-normalized channels and reconstructed G(t) with weights 1/(5T)
on Gxy, Gxz and Gyz and 1/(30T) on GNxy, GNxz and GNyz. All histories had
T=1, dt=0.01, no initial step-zero sample, 100 million every-step samples and
the identical 195-bin multi-tau grid. Lag zero is the autocorrelation of the
sampled stress with itself.

Each mean, sample standard deviation, standard error and nominal two-sided
95% Student-t interval uses three histories and two degrees of freedom.
Intervals are pointwise. Their small-sample calibration depends on the
distribution across preparation histories, and adjacent lags share stress
data. The maximum change in the mean after leaving out one history is a direct
sensitivity diagnostic. The signed mean divided by its standard error provides
pointwise signal-to-noise. For matched contrasts, the same calculation is
applied to three within-E1-family differences. The two trajectories in a pair
start from their respective qualified E1 or E2 states. A common E1 ancestor
provides a matching key, and the data here do not establish persistent
statistical correlation between the runs.

## Supported observations

- At t=102.4, all 23 ensemble means have pointwise intervals above zero.
  At t=983.04, all 15 associating means and three control means do. At
  the latter lag, the mean association-minus-control difference is positive
  for all 15 conditions. Thirteen paired intervals exclude zero on the
  positive side. The two intervals including zero are Ee=4 at the central
  geometry and N=40 at Ee=8, Ea=4. These are individual comparisons,
  with no simultaneous inference over conditions or lags.
- At fixed Ea=4 and F04/N10/ρp=0.80, G(983.04) rises from about 0.00131
  at Ee=4 to 0.0383 at Ee=12. Lower Ee curves become hard to distinguish
  from zero earlier. At t=10,485.76, Ee=10 and Ee=12 retain positive
  pointwise intervals. Their relative late ordering is uncertain.
- At fixed Ee=8 and the same geometry, the Ea=4 estimate at t=10,485.76
  is 0.000286 with a zero-crossing interval. Ea=6, 8 and 10 give
  0.00493, 0.0191 and 0.0208, each with a positive pointwise interval.
  Ea=8 and Ea=10 overlap there, and their ordering differs at t=983.04.
  Stress relaxation alone cannot establish structural equivalence across Ea.
- At fixed F04/N10 and Ee=8, Ea=4, increasing ρp from 0.20 to 0.80
  increases G(983.04) from 0.00324 to 0.0251. The matched differences
  increase from 0.00309 to 0.0239. The four controls also show increasing
  mean G(t) at t=102.4 as ρp rises. Their late values are much smaller,
  and fine ordering there is sensitive to the lag.
- At ρp=0.80 and N=10, associating G(983.04) is about 0.0210,
  0.0251 and 0.0311 for f=3, 4 and 6. This is a descriptive trend.
  At f=4, the N=10, 20 and 40 associating means are relatively close
  at that lag while their control means increase from 0.00122 to
  0.0111 and 0.0166. The N=40 control and associated curves both retain
  a positive interval at t=10,485.76.

Moduli above are in ε/σ³ and lag times in τ. The complete [23-system table](summary.csv)
includes all measured anchor values, standard-error ratios, sign diagnostics
and leave-one-history-out shifts.

## Tentative and unresolved late behavior

The late diagnostics start at the first lag at or above 100, t=102.4.
Every system has late bins with mixed replica signs, ranging from 5 to 66
bins depending on the system, and every system has late intervals that touch
or include zero. The strongest sustained positive signals over the displayed
intermediate-to-late window occur for high Ee, high Ea and N=40. For example,
Ea=10 shows no nonpositive late ensemble means, but its last interval spans
approximately −0.00595 to 0.0177 with a single raw pair per history. At
t=10,485.76, the f=6 associated history mean is negative with a wholly
negative pointwise interval. That finite-lag feature warrants checking
time stability. It does not set the sign or value of an asymptote.

Raw pairs per history fall from 97,646 at t=102.4 to 12,195 at t=983.04,
754 at t=10,485.76 and one at t=838,860.8. The reference window
100 ≤ t ≤ 10,000 is descriptive. The P4.2 classifier uses overlapping
five-bin windows by default, a raw-pair cutoff of 1,000 for this sample
count, and a run of three compatible windows. The raw-pair cutoff would
end at t=9,830.4 here. Its label “resolved decay to zero” can follow from
low precision and repeated use of the same bins. R1 keeps the measured
signs, intervals, raw support and sensitivity diagnostics. Neither a
zero-compatible interval nor an isolated nonzero interval verifies terminal
decay or a persistent asymptote.

N=40 may retain slow collective relaxation. Nonlinear finite-timestep
accuracy remains unresolved, and ten E1 families lack contemporaneous
input and executable hashes. The Ea=10 starts are qualified 88M endpoints
with unresolved r003 triangle/conformation behavior. The original limits
on initial GPU state readback and the runtime independent candidate oracle
remain `not_performed`. No qualification was relaxed for this analysis.

## Design of the next Green–Kubo analysis

1. Prespecify signed quadrature on the native lag grid, including lag zero,
   and verify the short-time integration against the observed signed
   oscillations. At t=0.07, 21 of 23 ensemble means have wholly negative
   pointwise intervals. Log plotting omits those values from the display.
2. Inspect cumulative integrals separately for each history across a
   prespecified cutoff range. Compare cutoff sensitivity with between-history
   variation and family-matched contrast uncertainty. Treat the six channels
   and overlapping origins as contributions to one history.
3. Check time stability and the terminal tail before reporting a zero-shear
   value. The current whole-run correlator cannot recover early/late stress
   blocks, so design that check around suitable independently available
   data or future explicitly approved block-resolved sampling. Pay particular
   attention to high Ee, high Ea, and N=40. Use the known E2 and timestep
   qualifications when deciding what additional evidence is needed.

R1 reports no viscosity estimates or fitted tails.

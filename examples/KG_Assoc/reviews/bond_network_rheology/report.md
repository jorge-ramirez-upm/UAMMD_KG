# Bond kinetics, network structure and viscosity

At fixed $E_e=8$, raising (E_a) from 4 to 10 increased the characteristic
continuous bond lifetime **339-fold**, close to the **338-fold** prediction
from the implemented finite-sweep rule. Over the same series the stress
threshold time increased **35-fold** and viscosity about **30-fold**.
Sticker occupancy and basic interstar connectivity stayed nearly constant.
This supports slower bond turnover as the leading explanation for the
(E_a) trend in stress persistence. Viscosity was much less sensitive
than the lifetime of a single bond.

## Implemented kinetics

UAMMD writes the seven-column campaign event stream in
`kg_assoc_production.cu` and calls the ordered sweep in
`kg_assoc_kinetics.cuh`. The candidate search in
`kg_assoc_star_runtime.cuh` uses periodic minimum-image distance strictly
below the reaction cutoff. The local LAMMPS reference branch
`feature/associating-stickers` at
`1c6faf70e94aef2389c208e8c80c60c084a96907` implements the same probabilities
in `src/ASSOCIATING/fix_associating_kinetics.cpp` and the shifted energy in
`src/ASSOCIATING/pair_associating.cpp`. Its neighbor loop additionally
excludes directly bonded 1–2 special pairs. Distinct terminal stickers in
these production stars have no direct permanent sticker–sticker bond.

With chemistry interval $\Delta t_c=N_{\mathrm{every}}\,dt$, the attempt
rate is $\nu=\nu_0 e^{-E_a/T}$ and the exact probability per sweep is
$q=1-e^{-\nu\Delta t_c}$, computed with `-expm1`. The formation energy
change is $\Delta U(r)=U_{\mathrm{FENE}}(r)-U_{\mathrm{FENE}}(r_*)-E_e$,
where $U_{\mathrm{FENE}}=-KR_0^2\log[1-(r/R_0)^2]/2$ and $r_*$ minimizes
the standard WCA-plus-FENE bonded potential. The transient interaction
contributes only shifted FENE.

- Creation has probability $q\min(1,e^{-\Delta U/T})$ when both stickers
  are free when their edge is reached in the ordered sweep.
- Breaking has probability $q\min(1,e^{\Delta U/T})$ when the two stickers
  are each other's active partners.
- Both require $r<r_{\mathrm{assoc}}=1.25$. An active bond outside that
  kinetic cutoff still acts mechanically within the FENE domain $r<R_0=1.5$.
  Valence is one, and eligibility is updated after each accepted reaction.
- At fixed geometry, a transition with per-sweep probability $p$ has
  geometric mean waiting time $\Delta t_c/p$. The corresponding exponential
  rate on the sweep grid is $-\log(1-p)/\Delta t_c$, approximately
  $p/\Delta t_c$ for small $p$.

Here $K=30$, $T=1$, $\nu_0=20$, $dt=0.01$, and $N_{\mathrm{every}}=100$,
so $\Delta t_c=1$. At $r_*$ and positive $E_e$, the breaking
probability is $q e^{-E_e/T}$. At fixed $E_e$ and $r$, the ratio between
intrinsic lifetimes is $q_1/q_2$, approaching
$e^{(E_{a,2}-E_{a,1})/T}$ in the small-attempt-probability limit.
The exact predicted four-point ratios relative to $E_a=4$ are
1, 6.34, 45.87 and 337.94. The asymptotic last-point ratio $e^6$
is 403. An observed lifetime also samples changing lengths, cutoff
eligibility and the interacting environment. $E_a$ affects the attempt
scale in both directions. $E_e$ changes their energetic balance.

## Bond episodes and network sampling

All 45 associating histories were reconstructed from the accepted initial
bond sets and recorded events. Their totals were 141,072,579 formations and
141,072,619 breaks. The scan matched all 450,000 saved topology frames and
every final association state. The 24 controls had empty event and final
pair files and 10,000 zero-pair topology frames each.

Initial bonds have unknown ages. They contribute to the exact event-integrated
exposure and break count, while their residual ages are excluded from incident
lifetime estimation. Of 77,645 initial bonds, 271 persisted to the end.
An additional 77,334 observed formations were right-censored at the end.
The characteristic lifetime is the age at which the Kaplan–Meier curve
first reaches $1/e$. History tables also give medians, means restricted
to 250,000 τ where supported, and turnover lifetimes (bond exposure divided
by all breaks). Uncertainty is across the three histories.

A continuous bond episode ends at the first recorded break. At $E_e=8,E_a=4$,
7.0% of breaks are followed by reformation of the same pair within one sweep
and 45.8% within 100 sweeps. At $E_a=10$ the corresponding fractions are
0.012% and 0.316%. Denominators include only breaks with sufficient follow-up.
Returns can follow intervening other partners. The event stream has no
continuous pair-distance record, so permanent separation and geometric
contact lifetimes are unresolved.

## Central geometry at fixed Ee=8

| Ea | Breaks per τ per system | Occupied stickers | Largest component | Bond $1/e$ age (τ) | Stress threshold (τ) | R2 viscosity |
|---:|---:|---:|---:|---:|---:|---:|
| 4 | 1.822 | 89.69% | 99.79% | 984 | 2,561 | 92.8 |
| 6 | 0.2869 | 89.69% | 99.79% | 6,256 | 6,190 | 215 |
| 8 | 0.03972 | 89.65% | 99.80% | 45,034 | 31,312 | 970 |
| 10 | 0.005380 | 89.70% | 99.79% | 333,508 | 89,814 | 2,743 |

The observed lifetime ratios are 1, 6.36, 45.75 and 338.82, within
0.4% of the fixed-distance ratios. The characteristic times agree closely
with the exposure-based timescales. The mean bond count stays near
1,793–1,794, about 5% of bonds are intrastar, and the simple interstar graph
has roughly 666–670 independent cycles. Average connectivity cannot
exclude changes in individual motifs, residence times or rare rearrangements.

The stress scale is the first downward crossing of ensemble $G(t)=0.01$
after $t=102.4$, interpolated between measured lags. It is a descriptive
scale, with no terminal-time interpretation. Relative to $E_a=4$, the
three successive viscosity ratios are 2.32, 10.45 and 29.57. The stress
threshold ratios are 2.42, 12.23 and 35.07. The four-point log–log slopes
against bond lifetime are about 0.60 for viscosity and 0.63 for the stress
threshold. These are descriptive slopes, with a poorly constrained viscosity
at the last point.

## Association energy changes structure and kinetics

At $E_a=4$, increasing (E_e) from 4 to 12 raises the bond $1/e$
age from 38 to 38,005 τ and the occupied fraction from 45.34% to 98.55%.
The largest component grows from 61.6% of stars at $E_e=4$ to 98.6%
at $E_e=6$, then approaches saturation. The simple graph's cycle rank
rises from about 26 to 826. Intrastar loops, excess parallel bonds and
simple-graph cycles are reported separately. The component distributions
include isolated stars. None of these graph observables assigns mechanical
load or identifies the lifetime of the load-bearing subset.

The $E_e=12,E_a=4$ bond lifetime of roughly 38,000 τ is shorter than
the 45,000 τ for $E_e=8,E_a=8$, while the former has greater occupancy,
a longer stress threshold and a higher but poorly constrained viscosity.
The Ea series separates much of the kinetic effect from mean structure.
The Ee series changes both. This supports a kinetic contribution to
stress persistence without establishing causal mediation or a universal
viscosity–lifetime proportionality.

The N=40 slow-mode and finite-timestep limits, historical E1 provenance
gaps, Ea10's qualified 88M starts and unresolved r003 triangle/conformation
behavior remain. GPU readback and runtime candidate oracle limitations
are unchanged. The R2 values for Ea10 and Ee12 remain model-dependent.
A fixed-stretch alternative moves each by approximately 13%, below their
between-history spread. [R2 verification](R2_VERIFICATION.md)

[System comparison](comparison.csv) · [Kinetics by system](kinetics_systems.csv) ·
[Topology by system](topology_systems.csv)

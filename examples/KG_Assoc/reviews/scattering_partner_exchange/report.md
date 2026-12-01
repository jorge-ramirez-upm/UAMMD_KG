# Star self scattering and sticker partner persistence

## Measured observables

The star COM self correlation uses the continuous, independently initialized
R4 coordinate streams at 100 τ cadence. Each cubic box contributes the
reciprocal axis shells ±(h,0,0), ±(0,h,0), and ±(0,0,h), in units of 2π/L,
for h=1,2,4. These are symmetry-equivalent directions within each shell.
The central q values are 0.169, 0.338 and 0.677 σ⁻¹. Shells at the larger
boxes have smaller q, so an equal harmonic is not an equal physical
wavevector across architectures. The phase autocorrelation averages all
stars and valid time origins at each retained integer frame lag. Zero lag
is exactly one by definition. FFT correlation of cosine and sine phases
computes the real, symmetry-averaged function. The first positive lag is
100 τ. Lags extend through 900,000 τ with at least 1,000 origins per star.
Nominal pointwise intervals use three histories.

For the three slow central systems, the additional relative-frame
correlation subtracts the instantaneous mean star displacement before
evaluating the phase. The laboratory-frame observable is retained for all
systems. The relative frame measures motion inside the polymer population.
It does not identify a unique drift or mechanical mode.

Each sticker in an observed incident partner-persistence episode has its
own reference partner. A break and same-partner return leaves the episode
open. Its first different partner ends the episode and starts a new one
in recorded event order. Unbound gaps are included. Initially bound
stickers have unknown partner ages and remain excluded from incident survival
through returns to that initial partner. Initially unbound stickers enter
incident survival at their first recorded attachment. Sticker episodes with
no exchange before the final step are right-censored whether bound or free.
The analysis recorded 188,834,761 observed replacements of incident episodes
and 182,322 right-censored incident episodes, including 27,717 ending unbound.
The 45 replays matched R3 formation and break counts and final bond states.

## Partner persistence and reattachment

| Central condition | Continuous 1/e lifetime [τ] | Partner 1/e lifetime [τ] | Partner / continuous | Same-partner return among completed-episode breaks |
|---|---:|---:|---:|---:|
| Ee=8, Ea=4 | 984 | 2,134 | 2.17 | 48.2% |
| Ee=8, Ea=6 | 6,256 | 8,816 | 1.41 | 20.2% |
| Ee=8, Ea=8 | 45,034 | 54,038 | 1.20 | 6.12% |
| Ee=8, Ea=10 | 333,508 | 383,631 | 1.15 | 1.51% |
| Ee=4, Ea=4 | 38 | 115 | 3.03 | 22.6% |
| Ee=6, Ea=4 | 179 | 379 | 2.12 | 34.1% |
| Ee=10, Ea=4 | 5,944 | 16,180 | 2.72 | 61.4% |
| Ee=12, Ea=4 | 38,005 | 141,631 | 3.73 | 69.1% |

Lifetimes average three per-history Kaplan–Meier 1/e crossing ages.
The return fraction counts each sticker endpoint separately and is conditional
on eventual replacement within the record. The history table also reports
the less restrictive fraction among all observed next attachments following
a break. At Ee=12 it is about 73%, compared with 69% in completed episodes.
Unresolved next attachments do not enter either fraction. A continuous bond
can be counted once in R3 and give different endpoint outcomes here.

Among central interstar-to-interstar sticker replacements, only about
1–4% switch to another sticker on the same partner star. The others
change the identity of the partner star for that sticker. This count
does not measure addition or deletion of a neighbor from the entire
star's simultaneously occupied neighbor set. Intrastar-involved
transitions have a separate count. Neither definition measures permanent
geometric separation.

At Ee=8, Ea=4, changing density from 0.20 to 0.80 reduces partner persistence
from about 2,713 to 2,134 τ. At density 0.80, f=3, 4 and 6 at N=10 all give
approximately 2,130–2,141 τ, even though transport changes with functionality.
Increasing arm length from N=10 to 40 at f=4 lengthens persistence from
2,134 to 2,839 τ, while the continuous lifetime changes little.

## Scattering and timescale comparison

All 69 laboratory histories crossed 1/e at each of the three wavevectors.
The lowest first-lag correlation was 0.843 across all histories, frames and
shells. The grid brackets all measured crossings and resolves the early
part of each selected decay, while dynamics below 100 τ remain unsampled.
We use the first downward crossing of the measured correlation, with
linear interpolation. No continuation of the function is fitted. The
relaxation table distinguishes crossings of the ensemble curve from the
mean and nominal interval of the three history crossings. The latter
intervals can be broad, particularly for Ee=12.

| Central condition | Low-q lab time [τ] | Low-q relative time [τ] | Mid-q lab time [τ] | Mid-q relative time [τ] |
|---|---:|---:|---:|---:|
| Ee=8, Ea=8 | 249,904 | 384,595 | 57,315 | 88,354 |
| Ee=8, Ea=10 | 461,982 | unresolved through 900,000 | 105,522 | 392,779 |
| Ee=12, Ea=4 | 400,355 | unresolved through 900,000 | 97,977 | 280,749 |

None of the individual relative-frame histories crossed at low q in either
of the last two conditions. At mid q, subtracting collective motion increases
the crossing time by factors of about 3.7 and 2.9, respectively. Laboratory
relaxation therefore includes substantial collective translation in the
slowest conditions, consistent with the R4 COM result. Its microscopic
origin is unresolved.

For the 20 systems with resolved R4 diffusion, the lowest-q laboratory
crossing is 0.961–1.009 times the diffusive prediction 1/(Dq²).
At the middle shell the ratio is 0.906–1.001, and at the highest shell it is
0.604–0.978. In the central geometry the highest shell is particularly
fast relative to this prediction at Ea=6 and Ee=10. The low-q agreement is
a cross-check against the measured late MSD. It does not imply Gaussian
motion across all times or length scales. The three systems without a
resolved R4 D have no diffusion prediction.

At fixed Ee=8, increasing Ea from 4 to 10 increases the low-q lab time
from about 61,100 to 462,000 τ, a factor of 7.56. Partner persistence
increases 180-fold, versus 339-fold for continuous bonds. The stress
threshold time and viscosity increase about 35-fold and 30-fold.
Partner persistence is closer in *relative growth* than the continuous
lifetime in this Ea comparison, but still grows far faster than stress
or scattering. At fixed Ea=4, increasing Ee from 8 to 12 increases
partner persistence 66-fold and continuous lifetime 39-fold, versus
6.55-fold for low-q scattering, 30-fold for the stress threshold and
about 24-fold for viscosity. Including rebinding does not improve the
relative-growth match for this Ee comparison. Changes in occupancy and
network structure along the Ee series, and collective translation in
the slow cases, are relevant. The data support distinct molecular,
partner-exchange and stress timescales rather than a single proportionality.

For Ee=8, Ea=4, the lowest-shell crossing at density 0.20 is about
59,400 τ versus 61,100 τ at density 0.80 for f=4,N=10. The dilute
box probes a smaller q, which offsets its higher D. Use the q-specific
prediction when comparing these geometries. At density 0.80, the
lowest-shell times increase from 36,300 to 61,100 to 127,700 τ
across f=3,4,6 at N=10, and from 61,100 to 164,000 to 533,000 τ
across N=10,20,40 at f=4. Both q and D change. At the central
geometry the control low-q time is about 20,200 τ.

## Next transport-mechanism analysis

Use the ordered sticker histories to distinguish a change of sticker
partner on the same star from a genuine change in the star's occupied
neighbor set. For the latter, track neighbor multiplicities and interstar
valence. Mark continuously attached intervals with neighbor exchanges,
and fully detached intervals followed by reattachment. Keep returns to an
old neighbor as a separate outcome. Measure displacements only across
intervals bracketed by the 100 τ COM samples. Report the unresolved
short detachments and vary the minimum detached duration. Compare lab
and relative motion and retain displacement cross-correlations before
considering any additive decomposition of diffusion.

A targeted bead self-scattering analysis would separate arm-scale motion
from COM relaxation at selected q, with the coarser 1,000 τ cadence.
Collective density scattering at a few reciprocal shells could test
whether the slow systems have persistent network-scale density modes.
R5 calculated neither bead nor collective density scattering.

R2's Ea10 and Ee12 viscosities retain their tail-model uncertainty. The
N=40 slow-mode caveat, finite-timestep limitations, E1 provenance gaps,
and Ea10's qualified E2 preparation remain. Event ordering determines
partner identities on the chemistry grid. It cannot determine permanent
geometric separation or the lifetime of a mechanically active network.

[Scattering relaxation table](relaxation.csv) · [Partner-persistence table](partner_systems.csv) ·
[Joined timescales and transport](comparison.csv)

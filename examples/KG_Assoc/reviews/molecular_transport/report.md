# Molecular transport and cluster-size distributions

Association slows molecular center-of-mass motion across the eight matched
geometries. Twenty systems, including all eight controls, support a late
diffusion estimate over the observed window. The other three are the same
central-geometry conditions that required a viscosity tail fit in R2.
They have finite-time mobilities and substantial collective COM motion.

## Coordinates and estimator

All 69 COM inputs passed SHA256 comparison with their independent receipts.
The version-2 headers identify an independent production segment, stable star
IDs, a fixed orthorhombic box and temporally continuous unit-mass COMs.
The native GJF positions evolve without folding. The observer adds immutable
per-bead image offsets from a permanent-backbone traversal at the start and
restores the original box-center shift. No temporal minimum-image correction
or sampled unwrapping was applied. Such a correction would alias real
displacements spanning several boxes. Times and star IDs were checked at every
record. There are 10,000 frames per history, from the first output at 100 τ
after the origin through the final output at 1,000,000 τ.

Topology frames have the same cadence and phase and contain active sticker
pairs with their two molecule IDs. R3 had already reconstructed these frames
from the reaction history and initial state. The bead companion uses
little-endian KG_BEADS_BIN_V2, with stable atom ID, molecule, type and
permanent bond lists, fixed bounds, and 1,000 framed float32 coordinate
snapshots at 1,000 τ. Its writer saves native positions plus the box-center
shift, without per-frame wrapping, image counters, or the COM's backbone
offsets. Same-atom displacements stay on the native continuous branches.
Whole-molecule geometry from bead coordinates requires reconstruction on
the permanent backbone. The complete bead bytes retain their closure
authentication. R4 checked frame layout and endpoints for every file.

The MSD uses every available origin and every star at each selected integer
frame separation through 500,000 τ. There is no decimation of the contributing
origins. An FFT computes the same displacement sum as direct subtraction,
with 9,999 origins per star at the first positive lag and 5,000 at the
longest. MSD at lag zero is identically zero. All statistics use three
independent histories. The effective coefficient is MSD/(6t), and the
local logarithmic slope uses five neighboring lags. The resolved-window
estimate is the slope of MSD versus time divided by six, with a free
intercept. Over 100,000–400,000 τ each history must have log slope
0.9–1.1, half-window fitted coefficients within 20% of its full fit,
and effective mobility variation no greater than 20%. These are practical
finite-record criteria. They do not prove an asymptotic law.

## What changes transport

At F04/N10/ρp=0.80 the control diffusion estimate is 1.66×10⁻³ σ²/τ.
At fixed Ea=4, the associated estimates for Ee=4, 6, 8 and 10 are
1.52, 1.10, 0.565 and 0.204 ×10⁻³ σ²/τ. At fixed Ee=8, increasing Ea
from 4 to 6 lowers the resolved estimate from 5.65×10⁻⁴ to 3.06×10⁻⁴.
The two larger barriers and the strongest association are reported as
finite-time mobility:

| Central condition | Effective mobility at 400,000 τ [σ²/τ] | History log-slope range in fit window | Collective share of MSD at 400,000 τ |
|---|---:|---:|---:|
| Ee=8, Ea=8 | 1.53×10⁻⁴ | 0.887–1.098 | 39% |
| Ee=8, Ea=10 | 7.34×10⁻⁵ | 0.836–0.904 | 64% |
| Ee=12, Ea=4 | 9.39×10⁻⁵ | 0.722–1.303 | 66% |

The nominal history interval at this lag for Ee=12 includes zero because
between-history variance is large. The individual mobilities are positive.
The collective share is the MSD of the mean star position divided by
the molecular MSD. It measures the part shared by the polymer population.
It does not identify whether the motion reflects a translating network,
a finite-size effect or other collective drift. The primary MSD retains
that motion. The central control gives a collective share of about 1.5%.

At Ee=8, Ea=4 the associated-to-control D ratios span 0.30–0.62 for
the eight geometries. At f=4, N=10, increasing polymer density from 0.20
to 0.80 lowers associated D from 1.47×10⁻³ to 5.65×10⁻⁴ and control D
from 3.14×10⁻³ to 1.66×10⁻³. At density 0.80 and N=10, associated D
decreases across f=3, 4 and 6 (7.98, 5.65 and 3.55 ×10⁻⁴).
At f=4 and density 0.80, associated D also decreases across N=10, 20
and 40 (5.65, 3.23 and 1.60 ×10⁻⁴). The control decreases faster over
that length series, so the associated-to-control ratio rises. These
are observed trends in the finite periodic systems. The R1–R3
finite-timestep, N=40, historical E1 and Ea10 preparation qualifications
remain in force.

## Connected components

Distributions pool component counts within each history and then average
the three independent histories. Number weighting samples a component.
Star weighting samples a star and reports the size of its component.
The finite distributions and means remove exactly one largest component
per frame, including a tie. They include isolated stars and report
the multistar finite fraction separately. In controls every component
is a singleton, so the largest share is 0.1% and the multistar finite
fraction is zero. For 42 associated histories a unique majority
component occurred in every frame, so the R3 histogram determines its
distribution exactly. The three Ee=4 histories at the central geometry
needed a targeted read of the topology frames to recover their largest
component order statistic. Recovered means match R3.

At fixed Ea=4, increasing Ee from 4 to 6 to 8 reduces the fraction of stars
outside the largest component from 38.41% to 1.42% to 0.213%. It falls to
0.073% at Ee=12. The mean finite-cluster size falls from 2.22 to 1.03
stars between Ee=4 and Ee=12. Star weighting highlights the broader
finite population at Ee=4, for which the star-weighted mean is about
8.02 stars. Graph connectivity alone gives no mechanical classification.

At fixed Ee=8, the stars outside the largest component stay at
0.200–0.213% across Ea. Most finite clusters are singletons.
The distributions are qualitatively similar but differ at finer
resolution. The total-variation distance between full star-weighted
Ea=4 and Ea=10 histories is 0.087–0.259 across history pairs, compared
with 0.024–0.046 between baseline histories. This is driven mainly by
redistribution among precise sizes near the giant-component peak. After
excluding that component and renormalizing on the small finite population,
the respective distances are 0.036–0.093 and 0.004–0.011. These pairwise
ranges are descriptive and share histories. They do not establish that
Ea changes equilibrium topology. The stable gross connectivity and strong
transport changes are consistent with the earlier lifetime mechanism.

## Next analysis

**Self-intermediate scattering.** Start with COM self scattering on the
existing 100 τ grid. Average cosine phases of the continuous COM
displacements over origins, stars and symmetry-equivalent reciprocal
vectors, then summarize across histories. Box lengths are 33.84–58.96 σ
and the smallest reciprocal wavevector magnitudes are 0.107–0.186 σ⁻¹.
At the central geometry, the first COM RMS displacement is 1.11–1.23 σ
and grows to 15–71 σ by 500,000 τ. Begin with reciprocal shells spanning
roughly 0.17–0.8 σ⁻¹ in the central box. Check that the first lag resolves
the initial decay and that later lags bracket the decay for slow systems.
Report unresolved crossings at low q. Comparing laboratory-frame and
collective-motion-subtracted COM phases would clarify the slow cases.

Bead self scattering and collective density correlations are feasible
at 1,000 τ and longer, using stable bead IDs and reciprocal box vectors.
Select polymer or sticker density explicitly. A coherent correlation of
the star COM density is also possible at 100 τ, with different physical
meaning from the bead density correlation. For coherent functions use
q = 2π(nx/Lx, ny/Ly, nz/Lz), for which phase is invariant under box
translations of individual particles. Wavevectors probing bead-scale
motion may decorrelate before the first bead frame. Use a short
early-lag pilot to select q. R4 performed no scattering calculation.

**Walking and hopping.** Initialize partner state from the accepted bond
bank and replay ordered reactions by sticker and by star, as in R3.
Track total reversible valence and interstar valence separately.
An intrastar loop can leave a star without any network neighbor.
At the chemistry grid of 1 τ, a candidate walking interval has
continuous interstar attachment and one or more distinct neighbor
exchanges. A candidate hop contains detachment from every interstar
neighbor followed by reattachment. Retain same-neighbor returns as a
separate class. Quantify displacement only for events bracketed by
measured COM samples. Label intervals that mix attached and detached
states, and vary the minimum resolved detached duration (for example
one or two COM intervals). Many chemistry-scale excursions within a
100 τ COM interval remain spatially unresolved, so event timestamps
alone cannot assign their displacements. Cross terms between successive
displacements also prevent a direct additive diffusion decomposition
from these labels.

[Transport table](transport_systems.csv) · [Cluster table](cluster_systems.csv) ·
[Ea distribution distances](Ea_distribution_distances.csv)

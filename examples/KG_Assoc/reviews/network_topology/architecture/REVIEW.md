# R7c findings

R7c compares five systems at Ee=8, Ea=4 and polymer bead density 0.80.
Each system contributes three histories of 1,000 stars. The shared
f=4, N=10 baseline links two controlled series. The study does not
estimate f × N interactions.

| f | N | Neighbors/star | Neighbors/sticker | Bridge fraction | Cycle rank/star | Local clustering | Fraction in ≥3 core | D (σ²/τ) | Viscosity |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 3 | 10 | 2.565 | 0.855 | 0.0773 | 0.291 | 0.0107 | 0 | 7.98e-4 | 82.5 |
| 4 | 10 | 3.328 | 0.832 | 0.0155 | 0.667 | 0.0232 | 0.000016 | 5.65e-4 | 92.8 |
| 6 | 10 | 4.697 | 0.783 | 0.00141 | 1.350 | 0.0540 | 0.966 | 3.55e-4 | 94.1 |
| 4 | 20 | 3.249 | 0.812 | 0.0189 | 0.628 | 0.0165 | 0 | 3.23e-4 | 109 |
| 4 | 40 | 3.096 | 0.774 | 0.0294 | 0.552 | 0.0111 | 0 | 1.60e-4 | 176 |

At fixed N=10, increasing functionality lowered the distinct-neighbor
count per available sticker while raising the absolute degree. The
networks became more redundant. The bridge fraction fell by about 55×
and the 3-core went from effectively absent at f=3 and f=4 to roughly
97% of stars at f=6. The fraction of interstar bonds in multibond pairs
rose from 2.20% to 10.7%, and intrastar bonds rose from 3.52% to 7.79%
of all reversible bonds. Simple cycle rank per star increased by 1.06
against a maximum history SD of 0.00116 and a maximum half-run shift
of 0.0058. Diffusion decreased across the series. The R2 viscosity
intervals overlap, so the topology changes are much clearer than a
viscosity trend.

At fixed f=4, longer arms lowered local clustering, sticker occupancy
and the 2-core fraction. Intrastar bond share fell from 5.10% to 2.63%.
The bridge fraction increased from 1.55% to 2.94% while almost all
stars remained in the largest component. The 2-core endpoint change
was −0.0214 against a maximum history SD of 0.000187 and maximum
half-run shift of 0.00115. N=40 diffused about 3.53× slower and had an
estimated viscosity about 1.90× higher than N=10, despite having
fewer cycles per star. The longer-arm boxes have lower star and
sticker number densities at the same polymer bead density. Molecular
friction, chain relaxation and topology can all contribute.

Sticker-bond and interstar-edge 1/e lifetimes clustered near 1,000 τ.
The f=6 network nevertheless exchanged neighbors faster per star and
lost uninterrupted membership of the original set sooner. Along the
arm-length series, the renormalized partner time increased from 2,134
to 2,839 τ while interstar-edge survival changed little. The observations
distinguish persistence of sticker partners, pair connectivity and
neighborhoods. These graph statistics describe redundancy and do not
establish which strands carry stress.

N=40 retains its early-swelling, limited effective sampling and
slow-mode qualifications. Snapshot and temporal-block agreement
leaves full conformational and peripheral topology stationarity open.
History means provide the independent uncertainty units.

The complete history tables and figures are under
`data/analysis/topology/network_topology_v1/architecture/`.
The narrow clustering scan used 7,500 already-selected R7 snapshots
and reproduced the sealed 2-core fraction at every frame. R7 static
and event-dynamics stages were reused without reruns.

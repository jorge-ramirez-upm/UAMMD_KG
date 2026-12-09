# R9 theoretical connectivity and periodic wrapping

## Execute on titan

Run from the repository root in Bash. The synthetic validation command compiles
the CPU scanner and runs small fixtures in a temporary directory. The regular
launcher builds the same scanner and processes existing trajectories only.

```bash
cd /home/jramirez/UAMMD_KG
git switch KremerGrest && git pull --ff-only origin KremerGrest
r9=examples/KG_Assoc/reviews/network_percolation
env -u PYTHONPATH -u PYTHONHOME PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 \
  /usr/bin/python3 -m unittest discover -s "$r9" -p 'test_r9.py' &&
"$r9/launch.sh" --check &&
"$r9/launch.sh"
```

From another shell at the repository root, inspect status with:

```bash
./examples/KG_Assoc/reviews/network_percolation/launch.sh --status
```

Requires GCC with C++17, zlib development headers, and the system Python with
NumPy, SciPy and Matplotlib used by earlier analyses. Use the launcher inside
tmux for unattended execution. It runs up to three histories at once by
default. Set `--workers` from 1 through 8 to suit disk and CPU capacity.
The worker count can change on restart. Numerical settings must match the
recorded run configuration. `--help` lists the null sampling, finite size cutoff
and seed options. The program streams one bead frame and one topology frame
per worker. It stores graph summaries for randomized draws and gzip-compresses
the observed sticker translations.

`--check` reads manifests, completed analysis evidence, source receipts and bead
headers/endpoints. New histories verify the two raw file digests and pin file
identities around the native scan. Valid completed attempts and reports are
reused on restart. Failed or interrupted attempts remain available with their
logs. Rerun the same launch command to continue. `--status` checks completion
records and output sizes without walking the raw trajectories. The analysis
uses three E1 histories per condition and paired E1 contrasts for the central
Ea and Ee series.

## Inputs and outputs

The input scope is the 45 validated associating production histories in
`data/manifests/trajectories.csv`. The R7 publication and stage manifest bind
pooled results and the R3/R4 component comparisons. R7c supplies normalization
and clustering context for the matched architecture series. All output goes
under `data/analysis/topology/network_percolation_v1/`.

| Path | Contents |
|---|---|
| `run_manifest.json` | Input identities, qualifications, hashes and R9 numerical configuration |
| `histories/<system>/<replica>/attempt-*/` | Absolute-step snapshot predictions and wrapping, null summaries, joint counts, block distributions, compressed lattice records, logs and receipts |
| `publication-*/history_*.csv`, `system_*.csv` | History and system predictions, uncertainty, component distributions, functionality and occupancy |
| `publication-*/temporal_blocks.csv`, `null_diagnostics.csv`, `paired_E1_*.csv` | Temporal, Monte Carlo and E1-paired diagnostics |
| `publication-*/report.md`, `methods.md`, `figures/` | Results, methods, and standalone same-basename Python, PDF and PNG figure sets |

Run a generated Python plot script in its figure directory to regenerate its
PDF and PNG from the publication CSVs.

## Branching approximations

The three Flory–Stockmayer inputs are total occupied stickers, intermolecular
occupied stickers, and twice the simple-edge count, each divided by original
sticker capacity. Total conversion deliberately includes stars' internal bonds.
The simple-edge input discounts repeated neighbors and is an effective
connectivity descriptor. Each is supplied separately to the independent-arm
tree equation from the task. The heterogeneous baseline subtracts two
endpoints for each intrastar bond, measures conversion on the remaining
capacity, and assumes equal, independent occupancy of those sites.
The joint distribution and conditional mean and variance of the intermolecular
bond count at fixed capacity enable a comparison with that binomial assumption.
All stars, including degree-zero stars, contribute to the configuration-model
generating functions.

The solver factors out the unit root and bisects when the model is
supercritical. A branching factor within 1e-12 of one is assigned the
ordinary critical limit, with zero predicted giant fraction. A deterministic
one-child law is flagged separately. All its fixed points are formally
solutions and the finite-network macroscopic component behavior is sensitive
to the structure of the ensemble, as in random degree-two graphs.
Zero capacity and zero edges give a zero giant fraction and unit extinction.
A regular fully converted graph with functionality at least three has
branching factor greater than one and zero extinction.

R7 pooled prediction uses the completed 500 retained R7 frames per history.
Matched pooled prediction and mean of matched snapshot-specific predictions
use all 1,000 synchronized bead frames. Report the observed largest fraction
for the corresponding support and expose exclusions from undefined models.
The comparison of the two matched summaries isolates nonlinear averaging.

For theoretical finite tree components, let $G_0$ be the degree polynomial and
$G_1=G'_0/G'_0(1)$. The size-one star mass is $P(0)$. For size $s$ at least two,
Lagrange inversion gives the coefficient of degree $s-2$ in $G_1(z)^s$ times
the mean degree divided by $s-1$. Divide star mass by $s$ for component
number density per star. Total finite star mass is $G_0(u)$ and total finite
number density is $G_0(u)-G'_0(1)u^2/2$, using the degree-law
extinction root. The default cutoff is 96 stars. CSVs retain omitted mass and
number density and use the analytic totals for finite-component normalization.
Degenerate tree cases retain undefined distributions. A finite observed box uses
its actual component sizes, either all components, all nonwrapping components,
or the R4 exclusion of one largest component. The CSV names identify the
convention. Snapshot histograms are normalized on their available support,
then averaged equally over contributing frames.

## Rigorous periodic geometry

The synchronized absolute grid starts at production origin +100,000 MD steps.
Topology cadence is 10,000 MD steps and bead cadence is 100,000. The R7
static sample starts at the first topology frame and does not provide these
coincident frames. The scanner validates the bead file version and layout,
box against the accepted initialization, stable one-based atom IDs, molecule
labels, valence, and each permanent branch/arm and reversible endpoint on
the matched frames. It streams the topology text and verifies every frame's
step, time and pair count. Geometry uses the same orthorhombic per-bond minimum
image as the production forces, independent of stored absolute bead images.

Let $q_a$ be the integer offset of bead (a) accumulated on the permanent
backbone, and $n_{ab}$ the minimum-image translation of raw coordinates
along a reversible bond. The contracted edge translation is
$n_{ab}+q_a-q_b$. The atom identifiers and all such translations are
retained in `lattice.csv.gz`. Intrastar bonds are separate self-edges in
this audit. The traversal first measures the complete interstar multigraph,
then includes intrastar winding cycles in a full bonded-graph result.
Winding arises from a nonzero integer cycle residual. The output retains
an independent vector basis of its span for each wrapping component.
A diagonal rank-one winding can activate all three direction flags. The
all-three-axes flag also permits contributions from different components.
Largest fraction, wrapping fraction, and maximum component winding rank
are separate observables.

Ambiguous half-box images within 1e-7 in scaled coordinates, nonfinite values,
zero bond length, and reconstructed bond lengths at or above $R_0=1.5$
stop that history and retain the failing absolute step in the log.
Valid frames report maxima of permanent and reversible bond lengths.
The closure and matched simulation geometry make the minimum image unique
for a valid FENE bond. Finite-box wrapping supports no inference of a
thermodynamic-limit threshold. The historical P4.8 COM analysis remains
separate legacy evidence.

## Randomized reference sampling and inference

**A.** Label all remaining sites and choose a random ordered prefix of
$2B_{inter}$ sites without replacement. Pair consecutive sites and
reject the entire candidate on any same-star edge. Partial Fisher–Yates
sampling with early rejection produces the uniform distribution on
loop-free labelled endpoint matchings at the exact bond count. Site
labels within a star are exchangeable and need no physical coordinates.
Projected unlabeled multigraphs inherit multiplicity weights from their
number of labelled matches. Feasibility requires
`sum(min(F_i, B_inter)) >= 2*B_inter`; individual stars cannot provide more
than one endpoint of each bond. Rejection, acceptance, and any exhausted
draws are retained. Exhausted draws supply neither a fake graph nor zero.
Parallel bonds are permitted. Simple-network metrics use their deduplicated
projection.

**B.** The state is a labelled simple graph of the observed exact degree
sequence, including isolates. One symmetric proposal chooses two edges
uniformly and one of the two cross-pairings uniformly. Shared endpoints,
repeated edges, and invalid proposals leave the chain unchanged. A
half-probability hold makes the chain lazy. No connectedness or component
constraint is imposed. The chain targets the uniform simple-graph ensemble.
Each frame starts two independently seeded chains from the observation.
The defaults are eight attempted proposals per edge for burn-in and two
per edge between draws on each chain. Proposal counts include holds.
Every retained graph is checked for exact degree invariance and simple
edge count. A graph with no possible pair of edges has a unique available
state. Histories with larger graphs and no accepted switches retain
mixing flags and descriptive null estimates.

At each frame A estimates its Monte Carlo SE from the independent accepted
draws. B reports half the difference between two chain means as a
two-chain Monte Carlo diagnostic. The first, middle and final synchronized
frames of r001 in **every system** include weak and strong association and
all architectures. These frames double the second B chain's burn-in.
Audit frames increase both draw counts in pairs when the MC screen fails,
up to the configurable default cap of 40. The default screen compares
conditional MC error with 0.02 absolute for scalar fractions and
correlations, or 0.02 times max(1, magnitude) for susceptibility. Recovery
from A rejection can also use spare draw slots. Accepted proposals, overlap
with the initial edge set, chain means, unresolved flags and counts are
retained. Two chains and three audit frames per system give a practical
screen. They cannot establish uniform mixing or precision on rare events.
Signals below the recorded MC error or with unresolved mixing remain
tentative.

Observed-minus-null differences are calculated within a matched frame.
Assortativity is the R7 symmetric endpoint correlation, and the R7c
clustering convention assigns zero local clustering to degree below two.
Transitivity is closed wedges over all wedges, with undefined zero-denominator
frames recorded by coverage. Bridges refer to the simple projection, and
core fractions count vertices. Degree distributions in B and endpoint
capacity and inter-bond count in A are constraints. All graph-only references
carry no spatial wrapping interpretation.

Between-history summaries use equal history weights and nominal Student-t
intervals. Contiguous 100,000 τ block means and half-record changes describe
within-history evolution, without treating snapshots as independent.
Monte Carlo uncertainty refers to conditional random draws. Comparisons at
fixed preparation reuse E1 pairing where documented. Prior limitations
including N=40 slow modes, Ea10 preparation, finite timestep and historical
provenance remain in the output inventory. R9 makes no inference about
critical exponents, mechanical moduli, or time–kinetic superposition.

## Theory references

- Classical branching and gelation. [Flory (1941)](https://doi.org/10.1021/JA01856A061) · [Stockmayer (1943)](https://doi.org/10.1063/1.1723791)
- Degree generating functions and finite component sizes. [Newman, Strogatz and Watts (2001)](https://arxiv.org/abs/cond-mat/0007235) · [Newman (2007)](https://arxiv.org/abs/0707.0080)
- Periodic cluster winding via displacement bookkeeping. [Newman and Ziff (2001)](https://doi.org/10.1103/PhysRevE.64.016706)

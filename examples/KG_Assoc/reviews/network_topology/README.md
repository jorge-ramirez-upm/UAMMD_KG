# R7 reversible-network topology and rearrangement

## Execute on titan

```bash
cd /home/jramirez/UAMMD_KG
git pull --ff-only origin KremerGrest
unset PYTHONPATH PYTHONHOME
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR="$(mktemp -d)"
script=examples/KG_Assoc/reviews/network_topology/R7.txt

/usr/bin/python3 "$script" --check
/usr/bin/python3 "$script" --static --static-stride 20
/usr/bin/python3 "$script" --dynamic --dynamic-stride 10
/usr/bin/python3 "$script" --summarize
```

The two production stages can run in either order. Repeat the same stage
command and stride after interruption. Each stage has its own manifest and
lock. The worker reuses a history only when its completion identity and
output hashes validate. It preserves incomplete attempts and allocates
another attempt. The manifest binds the stride and source code. To change
a stride after a run, preserve the current output under a different directory
name before starting the new version. In a second shell with the same Python
environment, run `/usr/bin/python3 "$script" --status`. Status reads history
markers and file sizes. The summary authenticates both stages' files and
reads their CSVs. It performs no graph or event replay.

The output directory is
`/home/jramirez/UAMMD_KG/data/analysis/topology/network_topology_v1/`.
Each stage has `histories/<system>/<replica>/attempt-*` and a run manifest.
See `summaries/report.md`, `summaries/comparison.csv`, and the six editable
figure sets under `summaries/figures/`. The portable
`summaries/r7_review_figures.zip` contains the report, figures, scripts, and
the input CSVs those scripts need. To regenerate a figure after extraction,
run `/usr/bin/python3 neighbor_and_structural_persistence.py` from `figures/`.

`--smoke` uses Ea10 r001 in the separate `network_topology_v1_smoke` directory.
It compares nested stride-5 and stride-20 static means and processes the
same history dynamically. Query it with `--status --smoke-output`.

## Graphs, topology and sampling

Every star is a vertex, including isolated stars. Distinct interstar pairs
are simple edges. The multigraph has one edge per interstar sticker bond,
with the native sticker identities available in the validated snapshot and
event records. Intrastar sticker bonds consume two stickers and are counted
separately. The 24 non-associating trajectories have the degenerate graph
of isolated stars, zero interstar edges and zero cycle rank.

The static scanner reads the authenticated topology and checks exact R3/R4
component statistics across all saved frames. Expensive measurements
default to every 20th frame beginning at frame one (500 frames at 2,000 τ
spacing). Separate tables give distributions for simple and bond-level
quantities and preserve every observed bin. Static counts are pooled over
frames within each history. Cluster probabilities use either the number or
mass of clusters. Finite statistics remove one largest component per frame.
Multiplicity conditional on degree uses the number of incident
star-neighbor pairs at that degree. Neighbor-degree assortativity is
Pearson correlation over both orientations of each simple edge.

Cycle rank is E−V+C. The interstar multigraph has the same components
and its excess cycle rank is the number of parallel bonds above one per
pair. A nonbridge incident edge indicates local participation in a simple
cycle. Linear-time DFS detects bridges, articulation vertices and blocks.
Bridge split sizes are relative to the parent component. A simple bridge
with multiplicity above one represents a critical star-pair connection
with redundant individual bonds. Bridge-connected groups remove all
simple bridges. The biconnected block histogram counts edge-containing
blocks, including size-two bridge blocks. Largest-component ties select
the first component in star order.

The 2-core recursively drops degree-zero and degree-one vertices.
An induced-core DFS independently identifies core articulations.
Dangling depth is distance to the nearest core vertex for non-core
vertices attached to a component with a core. Coreless connected
components are reported separately. These graph statistics describe
connectivity and redundancy. Mechanical load bearing needs additional
evidence.

Temporal blocks span 100,000 τ within each history. Use block means and
late-minus-early changes alongside between-history variation to assess
drift and fixed-Ee static similarities. Neither the blocks nor the
snapshots are independent simulation replicates. The nested smoke
sampling result applies to that history. For a stronger sampling check,
retain a denser stride for the production static stage and use the provided
stride-20 comparison columns when the retained stride divides 20.

## Event and endpoint dynamics

R7 reuses the validated R6b ordered replay in a temporary build, with
sparse seen-neighbor sets and new analysis callbacks. It starts from
the accepted restart bank and requires exact agreement with every
post-sweep topology snapshot and the final associations. There is no
COM read or MD integration. It verifies R6 births, losses, multiplicity
edits, detachments, connected additions/losses and neighbor returns.
The published R6 replacement totals are joined directly.

The event clock is 1 τ. Sticker-bond episodes end at dissociation. Interstar
episodes start at the first bond and end at the last break, allowing
multiplicity changes during uninterrupted presence. A same-sweep loss and
return opens a new episode. Kaplan–Meier curves use known births and censor
still-active spells at the production endpoint. Initial edges/bonds have
unknown age and are accounted for separately. Gap-return probabilities
at 1, 10, 100 and 1,000 τ use breaks with a full observation window.
Waiting histograms report successive births, breaks and per-star distinct
neighbor edits. The count of connected additions indicates a new
connection while an old connection is still present. The R6 replacement
statistic also requires loss of an old neighbor across the attached spell.

Degree, interstar bond count and endpoint neighbor overlap use the native
100 τ frames. Jaccard averages over pairs with nonempty union. Retained
neighbor count includes empty origins. Original-set continuity asks
whether all original neighbors persisted continuously, allowing extra
neighbors. Unchanged-set persistence also excludes any edit to the set.
Both condition on nonempty origins. Edge endpoint retention permits a
return. Continuous edge survival tests the ordered episode identity.
Degree and bond-count correlations are Pearson correlations of paired
star values across origins. Constant samples give undefined correlations.

The more expensive structural calculations default to every tenth frame
(1,000 τ). Use a dynamic stride of 1 for full 100 τ structural sampling.
The structural correlation CSV preserves its actual lag support. Core,
dangling, articulation and largest membership correlations describe
endpoints, as do bridge retention and rank correlations. A prior
nonbridge has an alternative path in the earlier sampled graph. An edge
lost between samples can also have connected endpoints in the later
graph. Neither statistic determines whether a path existed at its
individual break time. Cohort turnover results include unchanged or
≥95%-overlapping largest membership and fragmentation among losses
from the earlier largest component. They leave sub-snapshot global
connectivity unresolved.

System statistics weight histories equally, reporting SD and nominal
three-history Student-t intervals where defined. Persistence crossing
times are reported only when supported measured points bracket 1/e.
The report joins existing R2–R6e transport and rheology statistics. The
relationship among network, stress and transport times is descriptive.

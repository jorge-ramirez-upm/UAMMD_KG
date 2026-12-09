# R9 scientific synthesis and closure

**R9 can close for finite-box connectivity, periodic wrapping and the main graph comparisons.**
The 45 histories and 45,000 saved configurations support three principal findings. Degree
alone predicts the largest component well across most conditions. EE04 is the clear
exception. Genuine periodic winding is widespread, including at EE04. Local clustering
remains substantially higher than in degree-preserving random networks, with distinct
density and architecture effects.

## Analytical network predictions

The table gives absolute error in **percentage points of stars**. For each model and
sampling convention, first average across the three histories within each system,
then take the absolute model-minus-observed difference and weight systems equally.
Each estimate is compared with observations on its own sampling grid.

| Baseline | Snapshot mean, all 15 | Snapshot mean, excluding EE04 | Matched pooled, all 15 | Matched pooled, excluding EE04 | R7 pooled, all 15 | R7 pooled, excluding EE04 |
|---|---:|---:|---:|---:|---:|---:|
| FS total sticker conversion | 1.3700 | 0.5128 | 1.3799 | 0.5136 | 1.3826 | 0.5147 |
| FS interstar conversion | 0.6942 | 0.3142 | 0.7090 | 0.3167 | 0.7101 | 0.3175 |
| FS distinct neighbors | 0.4555 | 0.1890 | 0.4715 | 0.1922 | 0.4718 | 0.1929 |
| Heterogeneous remaining functionality | 0.4765 | 0.05154 | 0.4905 | 0.05384 | 0.4918 | 0.05465 |
| Configuration model (CM) | 0.2692 | 0.02757 | 0.2955 | 0.02999 | 0.3002 | 0.03016 |

Removing intrastar endpoint consumption and repeated-neighbor counting substantially
improves the simple FS baselines. The remaining-functionality model performs better
than FS distinct outside EE04. At EE04 it predicts 0.68066 against 0.61639 observed,
even though it uses measured intrastar losses. CM gives 0.65291. The smaller
observed giant therefore persists after accounting for the measured degree distribution.

### Focal histories

These are matched snapshot means. The last row of each group is the between-history
sample SD in the same fraction units. The supplemental CSV also gives nominal 95%
Student-t intervals based on the three histories.

| System | History | Observed | FS total | FS inter | FS distinct | Heterogeneous | CM |
|---|---|---:|---:|---:|---:|---:|---:|
| EE04 | r001 | 0.618600 | 0.749984 | 0.676284 | 0.658026 | 0.680442 | 0.653030 |
| | r002 | 0.615154 | 0.750022 | 0.676588 | 0.658466 | 0.680699 | 0.652390 |
| | r003 | 0.615425 | 0.750295 | 0.676708 | 0.658297 | 0.680832 | 0.653321 |
| | SD | 0.001916 | 0.000169 | 0.000219 | 0.000222 | 0.000198 | 0.000476 |
| RP020 | r001 | 0.967465 | 0.997747 | 0.983299 | 0.973909 | 0.972168 | 0.969476 |
| | r002 | 0.967098 | 0.997765 | 0.983190 | 0.973725 | 0.971958 | 0.969096 |
| | r003 | 0.966767 | 0.997747 | 0.983062 | 0.973606 | 0.971799 | 0.969053 |
| | SD | 0.000349 | 0.000010 | 0.000118 | 0.000153 | 0.000185 | 0.000233 |
| F03 | r001 | 0.989870 | 0.998417 | 0.996065 | 0.995019 | 0.990738 | 0.990422 |
| | r002 | 0.989995 | 0.998418 | 0.996110 | 0.995071 | 0.990862 | 0.990610 |
| | r003 | 0.989602 | 0.998422 | 0.996117 | 0.995108 | 0.990876 | 0.990517 |
| | SD | 0.000201 | 0.000003 | 0.000028 | 0.000045 | 0.000076 | 0.000094 |

The observed 95% intervals are 0.61163–0.62115 (EE04), 0.96624–0.96798
(RP020), and 0.98932–0.99032 (F03). At EE04, averaging predictions over snapshots
rather than solving once with pooled inputs lowers the predicted giant by 0.138,
0.188, 0.194, 0.178 and 0.361 percentage points in model order. Differences between
matched pooled and R7 pooled predictions at EE04 are 0.033–0.106 points. Outside
EE04, the mean absolute nonlinear shift is at most 0.0033 points across histories,
for any baseline. Nonlinearity matters most at EE04 and accounts for only part
of its prediction error.

### Remaining functionality and finite components

At fixed remaining functionality, site occupancy is close to the common mean.
For EE04 it is 0.4442 at F=2 and 0.4409 at F=4, against a common 0.4410.
At RP020 those values are 0.7655 and 0.7621, against 0.7625. At F03 they are
0.8944 at F=1 and 0.8926 at F=3, against 0.8927. Across the 93 history bins
with at least 1,000 star-frame observations and F>0, the median absolute
occupancy difference is 0.00035 and the largest is 0.01069 (Ea10 r001, F=2).
For supported F≥2 bins, observed interstar bond-count variances are 0.940–1.060
times the common-p binomial variance. These first two moments support equal
occupancy and independent-site thinning as useful local approximations.
They leave room for modest deviations and do not establish joint independence
of sites or tree-like network structure. The support cutoff is descriptive.
Correlated star-frames provide no extra independent histories.

The finite-component comparison uses total variation (TV) on size bins
1–96 plus a single tail bin, separately for number and star weighting.
Against observed distributions after excluding one largest component, mean
history-level number/star TV is 0.043/0.058 (FS total), 0.021/0.022 (FS inter),
0.013/0.024 (FS distinct), 0.025/0.032 (heterogeneous), and 0.165/0.186 (CM).
At EE04, CM gives 0.013/0.054, but still places too little star mass in the
tail above 96 stars. The high overall CM TV is concentrated in almost fully
connected cases. For F06, only 171–190 of 1,000 frames per history have any
observed finite cluster. Equal-frame normalization of the predicted
conditional finite law gives 18–19% singletons by star weight, versus
98–99% observed. The model's absolute finite star mass is only about
0.00019–0.00021 per vertex. Pooling **predicted** mass before normalization
gives 98.3–98.5% singletons. This is a weighting sensitivity of the rare
finite complement. The pooled-theory sensitivity and the frame-normalized
observations are different estimands. A good giant-fraction prediction does
not qualify the conditional CM satellite distribution.

## Spatial percolation

The other 14 systems wrap on all axes and reach maximum component winding
rank three in every matched frame. EE04 wraps in 2,984 of 3,000 frames.
Its all-axis probability is 0.90233, while its rank-three probability is
0.88733. These metrics differ because winding can project onto several axes
without spanning three independent directions.

| EE04 | x | y | z | Any | All axes | Mean rank | Wrapping star fraction | Rank 0 / 1 / 2 / 3 counts |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| r001 | 0.968 | 0.958 | 0.951 | 0.996 | 0.900 | 2.856 | 0.61795 | 4 / 18 / 96 / 882 |
| r002 | 0.949 | 0.960 | 0.956 | 0.991 | 0.897 | 2.845 | 0.61135 | 9 / 20 / 88 / 883 |
| r003 | 0.967 | 0.959 | 0.961 | 0.997 | 0.910 | 2.865 | 0.61515 | 3 / 26 / 74 / 897 |
| Pooled counts | | | | | | | | 16 / 64 / 258 / 2,662 |

The rank distribution is 0.53%, 2.13%, 8.60% and 88.73% for ranks 0–3.
The nonwrapping and largest-excluded histograms agree exactly outside EE04.
For EE04 the TV distance is 0.000058–0.000083 by cluster number and
0.00199–0.00477 by star weight across histories. Removing one largest cluster
is numerically close for these distributions, even though its physical
definition differs from removing wrapping clusters.

There were zero logged ambiguous images and zero intrastar winding bonds.
The maximum reconstructed permanent and reversible bond lengths were 1.24628 σ
and 1.22347 σ, both below the 1.5 σ FENE limit. Full-graph and interstar
wrapping agree. No sampled **condition** shows evidence of a nonpercolating
associating state in these finite boxes. The 16 nonwrapping EE04 snapshots
are retained. The campaign supplies no thermodynamic-limit threshold.

## Randomized networks

The absolute history and system tables include the observed, Null A and
Null B values, coverage, between-history SD and 95% intervals. Selected
system means below are in observed / A / B order. Bridge fraction is per
simple edge. Articulation and core fractions are per star.

| Condition | Clustering | Assortativity | Bridges | Articulation | 2-core | 3-core |
|---|---|---|---|---|---|---|
| EE04 | .00653 / .00057 / .00054 | −.00174 / −.00183 / −.00221 | .71869 / .66867 / .70317 | .44053 / .41838 / .43110 | .23311 / .26035 / .23368 | 0 / 0 / 0 |
| RP020 | .03715 / .00141 / .00127 | .02058 / −.00088 / −.00139 | .13675 / .10756 / .13286 | .16232 / .13375 / .15570 | .80282 / .83197 / .80569 | .000039 / 0 / 0 |
| F03 | .01064 / .00110 / .00107 | .03004 / .00129 / −.00114 | .07760 / .06979 / .07514 | .09569 / .08667 / .09217 | .89378 / .90219 / .89627 | 0 / 0 / 0 |
| F04/N10 baseline | .02311 / .00192 / .00188 | .03050 / .00040 / −.00103 | .01553 / .01364 / .01533 | .02557 / .02291 / .02517 | .97223 / .97481 / .97253 | .000021 / 0 / 0 |
| F06 | .05401 / .00353 / .00331 | .02920 / .00016 / −.00108 | .00144 / .00113 / .00144 | .00338 / .00278 / .00337 | .99642 / .99703 / .99643 | .96547 / .97511 / .96620 |

Clustering exceeds Null B in all 15 systems, with positive nominal 95%
history intervals throughout. Assortativity excess has the same sign in
all 15, with 14 positive intervals. EE04 is the weak exception in
assortativity: its observed and random values are all near zero. Relative
to B, bridge and articulation fractions are higher in 14 of 15 systems,
with positive intervals in 11 and 12, respectively. The 2-core fraction is
lower in 14, with 11 negative intervals. The largest practically important
changes are in the weaker or more dilute networks. At F06 the 2- and 3-core
fractions are close to B despite pronounced excess clustering. Local
triangles and simple-graph fragility therefore carry different information.
These graph metrics supply no measure of mechanical load bearing. The
fixed-Ee R7 comparison also showed small changes in average structure
across Ea, consistent with kinetic slowing being distinct from the static
clustering and connectivity contrasts reported here.

CM and Null B agree closely for the **giant fraction**. The mean absolute
history-level gap is 0.0224 percentage points across all 45 histories and
0.00186 without EE04, with a maximum of 0.00821 outside EE04. At EE04 the
gap is +0.310 points (95% interval +0.269 to +0.351), while observed minus
B is −3.342 points (−3.762 to −2.922). RP020 has a smaller, consistently
negative observed-minus-B gap of −0.214 points. The small but resolved
EE04 difference between CM and B leaves the main degree-based discrepancy
intact. This agreement concerns giant fractions and does not qualify
conditional satellite or higher-core statistics.

## Precision and mixing audit

Each null has 540,000 frame–metric slots (45,000 frames × 12 metrics),
45,000 per metric and 1,000 per history and metric. The audit subset has
540 slots per null (45 frames × 12 metrics), or 45 per metric. Some
finite-susceptibility slots have no defined null value because the
largest-excluded set is empty. Eligible slots total 537,865 for A and
534,160 for B. The table counts flags against **all assigned slots**.
Use the CSV for system × history × metric × null counts and eligibility.

| Metric | A precision | B precision | B mixing |
|---|---:|---:|---:|
| Largest fraction | 8 | 152 | 0 |
| Clustering | 0 | 0 | 0 |
| Assortativity | 1 | 1,312 | 0 |
| Bridge fraction | 76 | 263 | 0 |
| Articulation fraction | 0 | 9 | 0 |
| 2-core | 0 | 85 | 0 |
| 3-core | 14 | 1,631 | 0 |
| 4-core | 835 | 0 | 0 |
| 5-core, 6-core and transitivity | 0 | 0 | 0 |
| Finite susceptibility | 30,178 | 23,814 | 14 |
| **Total** | **31,112 (5.76%)** | **27,266 (5.05%)** | **14** |

Within the audit subset A had 31 precision flags and B had 14.
All 14 B mixing flags lie in those same 14 B precision slots
(2.59% of audit slots). There were no A matching failures. For flagged
finite-susceptibility slots with a numerical MC error, median / 95th
percentile / maximum errors are **0.083 / 0.481 / 8.65 stars** for A and
**0.080 / 0.541 / 16.37 stars** for B. A further 1,727 A and 1,315 B flagged
slots have undefined MC errors. All giant-fraction flags occur at EE04.
For those frames the median errors are 0.0213 and 0.0231 in giant-fraction
units for A and B, and the maxima are 0.0313 and 0.0489. These are
frame-level errors from small null ensembles. They are distinct from
between-history uncertainty on the history means.

All 14 B mixing flags are for **finite susceptibility in r001 audit
frames**, across nine systems. Three are at EE04. Each used the full 40
draws. Both chains accepted 19,879–47,154 switches per flagged frame and
retained only 0.26–0.45% of the starting edges on average. Numerically
defined half-chain-mean differences range from 0.033 to 0.502 stars,
with two undefined because a chain has no defined susceptibility samples.
The recorded trigger is the audit precision/disagreement screen. It is
evidence of unstable finite-cluster estimates at those frames. Accepted
switches and edge turnover show substantial move activity, with no
proof of uniform mixing. The exact steps, chain means, counts and errors
are in the 14-row flag CSV.

For a diagnostic sensitivity check, omit flagged rows before computing
matched history means. At EE04 the largest-fraction observed-minus-null
shift is 0.000092 for A and 0.000288 for B, far below
the substantive deficit. Clustering changes by zero. The largest
system-mean change for B is 0.000303 in assortativity,
0.000149 in bridge fraction, 0.0000232 in articulation,
and 0.0000735 in 2-core. This deletion is a sensitivity
diagnostic because the retained frames can be a selected population.
It supports retaining the full matched estimates for the giant,
clustering and broad redundancy conclusions.

Quantitative null susceptibility and some higher cores remain less
stable. Most B 3-core flags occur at EE10 (1,609 of 1,631), with a maximum
MC error of 0.360 in 3-core fraction. A 4-core flags occur at F06 (835),
with a maximum MC error of 0.136. Treat fine comparisons in those modes
as descriptive. For example, EE10 mean 3-core fractions are 0.187 observed
and 0.469 in B, with substantial variability. The A estimate of 0.052 for
F06 4-core membership compares with near-zero observed and B estimates.
**No corrective calculations are needed for closure.**
If the manuscript needs precise EE04 susceptibility or quantitative
EE10 3-core and F06 Null A 4-core claims, targeted additional null draws
would address those claims. The current scientific conclusions do not
depend on them.

## Dilute overlap and excess clustering

At fixed f=4, N=10, Ee=8 and Ea=4, increasing polymer density from 0.20 to
0.80 raises the qualified dilute-reference ratio from 0.490 through 0.980
and 1.469 to 1.959. Excess clustering over Null B falls monotonically
from **0.03588 to 0.02123** (intermediate values 0.02898 and 0.02438).
The horizontal uncertainty in this series shares one dilute reference
radius. It should not be treated as independent across the four points.

For N=10/20/40 at fixed f=4 and density 0.80, overlap rises
**1.959 → 3.443 → 6.071**, while excess clustering falls
**0.02123 → 0.01468 → 0.00949**. The N=20/40 horizontal values remain
provisional. N=40 also carries the original conformational and slow-network
sampling qualifications. The arm-length contrast agrees in direction with
the density series. It also changes chain architecture.

At fixed N=10 and density 0.80, f=3/4/6 gives overlap
**2.164 / 1.959 / 1.612** and excess clustering
**0.00957 / 0.02123 / 0.05070**. F03 uses a provisional radius.
The F06 condition has roughly twice the excess at nearby overlap compared
with the f=4 density series. Combined with R7c's local-clustering and
coreness trends, these results support a role for architecture beyond a
single geometric overlap variable. The three controlled paths do not
establish a common scaling law.

## Manuscript use and remaining limits

- **Main text.** Use observed versus analytical giant fractions, with an
  EE04 inset including both random references. Pair this with finite-box
  wrapping and the EE04 rank distribution. A third figure should show
  excess clustering against dilute-reference overlap in separate controlled
  series, with provisional radii marked. The new connectivity figure
  also shows the numerical agreement between CM and Null B.
- **Supporting Information.** Include absolute observed and null network
  metrics with history intervals, matched versus pooled contrasts,
  conditional occupancy and variance by F, number- and star-weighted
  finite distributions and their small-complement normalization
  sensitivity. Include the rank counts, geometry maxima, and the complete
  flag and per-step mixing audit.
- **Limitations.** The comparison uses three independent histories per
  system. Closely spaced frames and repeated null draws do not increase
  the replica count. The study has no finite-size series and provides
  no thermodynamic threshold, universal overlap scaling, or assignment
  of mechanical stress-bearing strands. Original N=40, Ea10, finite-timestep
  and historical E1 qualifications remain in force. Precise null
  susceptibility and selected higher-core contrasts remain unresolved.

This synthesis uses the sealed R9 publication, its snapshot and null CSVs,
and existing R3, R7, R7c and R8b summaries. No trajectories or randomized
networks were regenerated. The closure script writes the companion CSVs,
four editable PDF/PNG figure sets and a checksum manifest to its own
attempt directory.

To regenerate the complete closure bundle on titan from the repository root:

```bash
env -u PYTHONPATH -u PYTHONHOME PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 \
  /usr/bin/python3 examples/KG_Assoc/reviews/network_percolation/closure/summarize.py
```

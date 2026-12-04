# R8c conformational memory at sticker reassociation

Run on titan from the repository root.

```bash
./examples/KG_Assoc/reviews/molecular_conformations/r8c_memory/launch.sh
./examples/KG_Assoc/reviews/molecular_conformations/r8c_memory/launch.sh --report
```

The first command reads the published R8a and R8b.2 tables and generates the
analysis using CPU. The second prints the latest completed report and exact
paths. New runs keep their own attempt directory and detailed log under
`data/analysis/dynamics/molecular_conformations_v1/r8c_reassociation_memory_v1/`.
The completion marker records input and output hashes. Source trajectories and
earlier results are read-only.

## Estimators

R8a supplies exact integer sweep-age counts from 45 independent histories.
Each age is in τ, including valid same-sweep age zero. Histograms contain
incident free episodes beginning at observed dissociation. Initially free
stickers have unknown onset ages. Their outcomes are counted separately.
Censored episodes contribute to the censor audit and incident-event bounds.
The primary distribution uses observed completed durations, with equal
history weight after normalization of each history's histogram. Late
dissociations and long residence times can be underrepresented because of
right censoring. The previously calculated all-incident Kaplan–Meier median,
1/e time and restricted mean are retained in the censor table as separate
descriptors.

The four endpoint classes reproduce R8a's precedence. A return to exactly the
same sticker belongs to that class even when the previous pair was intrastar.
An intrastar return to a different sticker appears in the intrastar column.
R8a counts intrastar same-sticker completions in its summary, but the overlap
of the two categories cannot be resolved by duration using the saved columns.
The pooled different-partner group includes a new sticker on the previous
partner's star, a different star and an intrastar new sticker. A censored
episode's eventual partner type is unknown.

For each residence history and dilute reference box, integrate the signed
normalized curve against the histogram via a weighted sum. Reference samples
are linearly interpolated in time at the integer chemistry ages. Ages below
the first positive reference lag are interpolated between zero and that lag,
with the fraction requiring this interpolation reported separately. The
observables are whole-arm branch-to-end vector, centered squared extension
and centered cosine between internal half-arm chords. The last two are
rotation invariant.

The primary support for each architecture is the first quarter of the
shortest published reference window across the six boxes. Short and full
sensitivities use the first tenth and the full common window. The common
cutoff exposes volume sensitivity without changing which events enter each
estimate. The primary cutoff reduces exposure to the sparsest long-lag ACF
tail. It retains signed fluctuations inside the window. Coverage is the
fraction of completed events entering the weighted sum. The memory column is
the conditional mean on that support. When coverage is one it estimates the
whole completed-event expectation. Otherwise the all-completed lower/upper
columns allow each missing value to range over [−1, 1], the population
correlation range. Individual finite-sample estimates are preserved as
stored. The further all-incident bounds also allow unknown censored episodes
to range over [−1, 1], conditional on eventual reassociation. Partner-specific
censor correction is unavailable. Neither censoring nor the unmeasured
correlation tail is imputed as zero.

Completed-event median, numerical reference 1/e time, their ratio and
P(T_free > τ_ref) are evaluated per history–box pair. The probability uses
the full empirical completed-duration distribution, with strict inequality.
An unresolved reference time has no point ratio or probability, and its
R8b status/bound is retained. The whole-arm vector includes rotation.
The dilute reference predicts remaining reference correlation and cannot
account for concentration-dependent motion or select an arm conformation
conditioned on its actual future partner.

## Uncertainty and review

The deterministic two-sample bootstrap resamples the three associating
histories and the three reference boxes independently. It preserves the
full distribution and curve from each sampled unit. Percentile intervals
are nominal and limited by three independent units on each side. Estimates
with fewer than three contributing histories or reference boxes retain
their counts and omit the interval for that statistic. O010−O020
contrasts share the residence-history draw. Same-sticker versus different-
partner contrasts share both the residence and the reference draws.
Controlled-series endpoint contrasts share original E1 families by replica
where they match and share reference draws when the architecture matches.

See `memory.csv` for estimates, coverage and outer bounds,
`series_contrasts.csv` and `contrasts.csv` for comparisons,
`per_history_pairs.csv` for the individual history-by-reference results,
`completed_durations.csv` for exact distributions, and `censoring.csv`
for coverage of the free episodes. Reference curves, source hashes and
qualification flags are saved with the analysis. The primary report
uses O010. Pending reference qualifiers, including N=20/40 stationarity
and finite-volume limitations, remain visible. These are separate from
the statistical uncertainty of the predicted memory.

Each generated figure has its own same-basename Python script beside PDF and
PNG copies. Run that script in place to redraw from the saved CSVs. Open points
indicate reference quantities with pending two-volume qualification or
insufficient partner coverage where shown.

To run the focused CPU regression checks manually from the repository root:

```bash
env -u PYTHONPATH -u PYTHONHOME PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 \
  /usr/bin/python3 examples/KG_Assoc/reviews/molecular_conformations/r8c_memory/test_memory.py
```

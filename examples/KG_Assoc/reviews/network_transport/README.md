# R6 Walking and hopping in the transient star network

This workflow processes the 45 associating histories and 24 matched
non-associating transport references. The full run is manual on titan.
The smoke uses central Ee=8/Ea=10 r001 and the matched control r001.
It generates case-level tables and figures without an ensemble claim.

## Run on titan

Use the repository checkout at its original path. The Python stack is the
distribution Python used in R5b. The CPU readers require g++ with C++17
support and zlib development headers.

```bash
cd /home/jramirez/UAMMD_KG
git pull --ff-only origin KremerGrest
script=examples/KG_Assoc/reviews/network_transport/R6.txt
unset PYTHONPATH PYTHONHOME
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR="$(mktemp -d)"
/usr/bin/python3 "$script" --check
/usr/bin/python3 -u "$script" --execute
```

Run the last command yourself in a persistent terminal. It processes one
history at a time. It checks the input digests before each new attempt
and uses the validated R4 reader and the R3 event grammar. It verifies
all topology rows and the final pair state against the ordered replay.
The COM scratch array is about 240 MB for a 1,000-star history and is
discarded when the history finishes. Compressed detachment records
stream to disk. Runtime varies with event count and input size.

Run the status command from a second terminal.

```bash
cd /home/jramirez/UAMMD_KG
env -u PYTHONPATH -u PYTHONHOME PYTHONNOUSERSITE=1 \
  /usr/bin/python3 examples/KG_Assoc/reviews/network_transport/R6.txt --status
```

Status reads the manifest and receipt markers. After an interruption,
rerun the same execute command once the earlier process exits. Each
completed attempt is reauthenticated against its history, configuration
and derived file digests. A partial or invalid attempt remains in place
and receives a fresh attempt directory. The run lock prevents concurrent
writers. A failed figure build leaves a separate results-pending directory.
A completed results directory is reused when its table identities match.
If a completed summary is damaged, move that results directory aside and
rerun the driver. To change the analysis sources or inputs, designate a
new canonical sibling with the `--output` option.

## Neighborhood and event definitions

The compiled scanner reuses the event grammar and starts from accepted E2
pairs. It processes same-sweep events in recorded order. A neighbor enters
when its first interstar bond forms and leaves when its last one breaks.
The scanner counts bond multiplicity edits and intrastar bonds separately.
An intrastar loop leaves interstar valence unchanged. Star counts are
endpoint counts, so one interstar reaction can affect two stars.

Each new uninterrupted attachment starts with its distinct neighbor set as
an anchor. A walking replacement completes when at least one anchor neighbor
has been lost and at least one distinct non-anchor neighbor is present.
The anchor then resets to the current set. A complete replacement is the
subset whose anchor intersection is empty at that completion. The scan
also reports standalone additions while attached, losses that preserve
attachment, returns to previously observed neighbors, multiplicity-only
edits, attached exposure, mean neighbors and the neighbor count at each
replacement. The waiting-time histogram records time between successive
confirmed walking completions for the same star, including any intervening
detachment. An interval marked walking includes a completion, whose
preceding edits can start before that COM interval.

Detachment begins on the loss of the last interstar neighbor. The next
addition ends it. The detailed gzip table records age, censoring, loop
state, the last removed and first added neighbors and whether that
neighbor was ever observed for this star earlier in the segment. Those
boundary sets contain one neighbor on each observed side by construction.
A return to the last removed neighbor has a separate counter. Initial
detached stars have unknown onset ages. Their attached transition is
counted separately from observed detachments. A zero-age return preserves
event order within one sweep, and contributes no detached exposure.
The survival curves use known onsets, zero-age observations and
right-censored endpoints.

## Displacements and time resolution

A COM interval uses events in the interval open at the first saved time
and closed at the second. Its category is:

- **Connected unchanged** for continued attachment with the distinct
  neighbor set unchanged. Multiplicity edits can occur.
- **Walking** for continued attachment with a confirmed replacement.
- **Detached** for an interval wholly detached.
- **Mixed** for intervals containing detachment or reattachment or a
  distinct edit without a confirmed replacement. The mixed counts
  separately record intervals with both a replacement and detachment,
  detachment transitions alone, and unmatched neighbor edits.
- **Control** for a non-associating reference interval.

The 100 and 200 τ residence thresholds are both tabulated. An interior
hop displacement requires two distinct saved COM positions strictly
inside one completed detached episode. Its signed displacement is from
the first to the last such sample. Even some episodes lasting 200 τ have
insufficient interior samples because of grid alignment. This observable
covers the resolved detached interior. Mixed intervals stay separate,
and no COM position is interpolated at an event timestamp.

The laboratory increment uses continuous COM coordinates. Global subtraction
removes the mean star increment. The local frame subtracts the mean
increment of the distinct neighbors present at the interval start. A fixed
set within each interval prevents coordinate-origin jumps when neighbors
change. The local frame is defined only for attached starts. The comparison
figure uses stable and walking intervals, where all three frames use the
same events. Shared neighbors and time correlations stay in the data.

Per-history outputs include signed component histograms and moments,
displacement-magnitude histograms, conditional mean-square displacement,
and signed adjacent-increment dot products by ordered category pair.
The reported cross terms are diagnostic and do not close a diffusion
decomposition over other lags. The history is the uncertainty unit.
Nominal intervals use the three histories.

## Locate results and regenerate figures

Production output is at
`/home/jramirez/UAMMD_KG/data/analysis/dynamics/walking_hopping_v1/`.
`histories/` holds restartable per-history attempts, and
`results/` holds the generated report, tables and seven figure sets.
The joined table carries R3 stress and continuous lifetime, R5 partner
persistence, R4 resolved diffusion or finite-lag mobility, R2 viscosity
and R5b crossing information at 0.333, 0.68 and 1.0 σ⁻¹. A marker near
the scattering shoulder can suggest a comparison, with no mechanism
assignment from temporal coincidence alone.

```bash
cd /home/jramirez/UAMMD_KG/data/analysis/dynamics/walking_hopping_v1/results
ls *.csv report.md figures
cd figures
env -u PYTHONPATH -u PYTHONHOME PYTHONNOUSERSITE=1 /usr/bin/python3 rates_vs_Ea.py
```

Each figure entry point reads only the local derived CSVs and its
colocated helper, and writes PDF and PNG in place. The source and test
scripts use the established text suffix to preserve the production
source inventory.

## Development validation

With the environment above, use the commands below for the separate
smoke directory. An existing valid smoke is reused.

```bash
cd /home/jramirez/UAMMD_KG
d=examples/KG_Assoc/reviews/network_transport
timeout 600 /usr/bin/python3 "$d/R6.txt" --smoke
timeout 600 /usr/bin/python3 "$d/TEST.txt" --smoke-data
```

The repository includes [preflight](preflight.log), [smoke output](smoke.log),
[tests](tests.log) and [resume evidence](resume.log). The compact sample
table is [smoke_event_statistics.csv](smoke_event_statistics.csv).

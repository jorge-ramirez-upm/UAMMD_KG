# R6e duration-matched attachment-state mobility

## Run on titan

```bash
cd /home/jramirez/UAMMD_KG
git pull --ff-only origin KremerGrest
unset PYTHONPATH PYTHONHOME
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR="$(mktemp -d)"
script=examples/KG_Assoc/reviews/episode_mobility/R6E.txt
/usr/bin/python3 "$script" --check
/usr/bin/python3 "$script" --execute
```

Use the same environment in a second shell and run
`/usr/bin/python3 "$script" --status`. Repeat the execute command to resume.
Completed history products are reused after their identities and hashes
validate. Incomplete attempts are preserved and the next attempt gets a new
directory. One CPU history is processed at a time under a run lock.
`--smoke` processes only Ea10 r001 in a separate directory.
Query it with `--status --smoke-output`.

The production output directory is
`/home/jramirez/UAMMD_KG/data/analysis/dynamics/attached_detached_mobility_v1/`.
See `results/report.md`, `results/history_curves.csv`, `results/ensemble_curves.csv`
and `results/episode_coverage.csv`. Start with `msd_ratio`, `detached_coverage`
and the central Ee/Ea figures under `results/figures/`. Every figure has an
editable script beside its PDF and PNG. Keep the three result CSVs one
directory above the figure scripts when moving them off titan.

## Episode and sampling definitions

R6 stores each known-onset detached spell and one longest-interior COM
displacement for eligible complete spells. Its records omit the boundaries
of initially detached spells. R6c and R6d condition entire observation
intervals on events and store aggregate moments. None of these products
provides both state episode boundaries with the fixed-lag, all-origin
displacements. R6e therefore reuses the established streaming R6b/R6c
ordered replay in scratch, starting from the accepted association bank and
checking every saved topology frame and the endpoint. It reads COM with the
validated R4 reader. R6 episode counts, censoring and accumulated attachment
time independently check the replay.

An episode ends on a transition between zero and at least one active
**intermolecular** bond, including transitions that reverse in the same
chemistry sweep. Intramolecular bonds cannot make a star attached. Sticker
or distinct-neighbor changes can occur while attachment continues. The
10 tested durations are 100, 200, 500, 1,000, 2,000, 5,000, 10,000,
20,000, 50,000 and 100,000 τ.

Each pair uses saved COM points strictly after the episode start and strictly
before an observed closing transition. The final saved frame is eligible in
a right-censored episode that was already open before the endpoint. Production
has no t=0 COM sample. A boundary-censored episode can supply valid interior
pairs. Its observed duration is a lower bound on its lifetime. There is no
interpolation. All measured pairs that fit each lag are included, even when
their times overlap. The optional A/B split of attached pairs uses the
validated distinct-neighbor edit counter, so reverted edits still count in B.

The history curve CSV reports per-state distinct stars, distinct contributing
episodes and pairs. It includes conditional MSD and MSD/(6 lag) in lab and
global COM-subtracted frames. Global subtraction uses every star at each
frame. The ratio is paired within a history at the same lag and frame.
Undefined values are blank. Ensemble summaries use equal weighting across
defined histories, sample SD and nominal 95% Student-t limits for three
defined histories. Faint figure curves indicate low or incomplete coverage.
Dotted lines show individual histories. This is a descriptive comparison of
the episodes that support each lag. Long-duration eligibility selects a
different population, and neither the ratio nor MSD/(6 lag) establishes an
asymptotic diffusion coefficient.

## Episode archive

Each history's `episodes.bin.gz` stores its ordered boundary records as
five native-endian signed 32-bit integers per record on titan. Columns are
zero-based star index, observed start τ, observed end τ, attachment indicator
and right-censor indicator. A start of zero marks left truncation. For example,
to stream the records in Python on titan:

```python
import gzip
import struct

with gzip.open("episodes.bin.gz", "rb") as stream:
    for block in iter(lambda: stream.read(20 * 4096), b""):
        for star, start, end, attached, right_censored in struct.iter_unpack("=5i", block):
            pass  # Apply the recorded censoring and COM sampling rules here.
```

The archive is compressed from a per-history scratch file. All output and
scratch requirements scale with that history's episode count. The coverage
CSV is the small human-readable alternative. Its bins begin at 0, 1, then
the ten analysis lags, and the final bin is open-ended.

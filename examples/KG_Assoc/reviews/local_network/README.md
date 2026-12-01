# R6c local-network-relative relaxation

## Run on titan

```bash
cd /home/jramirez/UAMMD_KG
git pull --ff-only origin KremerGrest
unset PYTHONPATH PYTHONHOME
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR="$(mktemp -d)"
script=examples/KG_Assoc/reviews/local_network/R6C.txt
/usr/bin/python3 "$script" --check
/usr/bin/python3 "$script" --execute --threads 4
```

In a second shell with the same environment, use `/usr/bin/python3 "$script" --status`.
Repeat the execute command to resume. Complete histories are checked against
their bound identities and output digests, and an incomplete attempt is
preserved while a fresh attempt is made. As in R6b, concurrent writers are
excluded by the run lock. The optional `--smoke` instead processes just the
Ea10 r001 history in the dedicated `local_network_relaxation_v1_smoke` sibling
directory. Use `--status --smoke-output` for that run.

The full output is
`/home/jramirez/UAMMD_KG/data/analysis/dynamics/local_network_relaxation_v1/`.
The report appears at `results/report.md`. Start with `retaining_scattering`,
`retaining_msd`, and `msd_shares` under `results/figures/`. Every figure has
an independent editable script alongside its PDF and PNG. Keep the ensemble
CSV files one directory above the scripts when moving the figures.

## Measurement and validation

The reducer instruments validated R6b replay in scratch using checked source
anchors. It keeps R6b's post-sweep start and ordered events in (start, end].
The accepted association bank initializes the replay. Distinct neighbors
are recorded in a compact CSR index at the 100 τ COM frames. The index is
transient and bounded by one history. It deduplicates multiple bonds and
excludes intramolecular bonds. The origin set remains fixed for the entire
lag, even when its members stop being neighbors. Initially detached stars
have no local reference. Subtraction removes the selected neighbors' mean
translation, leaving effects of deformation and rotation.

Every one of R6b's 138 lags and all its valid star-origin pairs are used.
The reducer independently accumulates total lab and global COM-subtracted
MSD and compares it with the reconstructed sum. The comparable R4 lags
also check lab MSD and lab MSD minus collective MSD. R4 inputs retain the
24 non-associating reference histories in
`data/analysis/dynamics/com_transport_v1/history_msd.csv`.
The original R6b lab/global conditional scattering is reused exactly, including
its authenticated R5b comparison. R6c checks matching A/B/C counts and local
eligibility against sealed R6b outputs. The four R6b equally weighted diagonal
axes give the product of three Cartesian cosines for the local scattering.
Signed curves are retained.

For lab/global curves, category fractions use all observations. Local fractions
use initially attached observations only. The eligible fraction is in the
reconstruction CSV. Class A has identical support in all three frames. The
class A neighbor-count CSV stratifies those observations by the initial
distinct-neighbor count. Stars and origins labeled R6b are source coverage
counts for the full category. In local C these counts bound eligible coverage
from above. Neither repeated origins nor individual stars are independent
replicas. Ensemble means and uncertainty use histories, with nominal
pointwise Student-t limits for three defined histories and shaded sample
standard deviations in the plots. Missing conditional values are blank.
The C share of MSD is averaged from history-level shares.

C residence histograms use bins [0,1), [1,100), [100,200), [200,1,000),
[1,000,10,000), [10,000,100,000), and [100,000,∞), in τ. The zero-dwell
bin can contain an ordered same-sweep detachment and reattachment. Residence
integrates time in the detached state from the cumulative counters. The C
CSV gives lab/global conditional MSD in each bin, fractions initially
detached or detaching after the start, fraction attached at the endpoint,
and mean episode and reattachment counts. A spell already present at the
origin counts as one intersecting episode. The C contribution can include
attached motion. Weighted MSD shares are observational statistics.

Source-controlled scripts, including the C++ reducer, use text suffixes to
preserve the existing native source inventory. The smoke and test setup
is documented separately from the production results.

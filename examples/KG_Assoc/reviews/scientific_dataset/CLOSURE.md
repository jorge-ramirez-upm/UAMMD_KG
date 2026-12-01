# Final scientific production closure

**PASS for numerical and provenance closure of the exact 24 non-associating
histories in `nonassoc8_uninterrupted100m_20261119_v1`.** All eight systems
have their three approved direct-E1 starts. Each native run records exactly
100,000,000 uninterrupted additional steps, from step 0 to 100,000,000.
All 24 have ordinary independently validated receipts with authenticated
outputs. The audit accepted no failure, recovery, unapproved substitution
or partial run. The compact [24-history inventory](manifests/nonassociating.csv)
records per-history status, seeds, output size, chemistry and receipt digest.

The [authority audit](nonassociating.log) used the activated driver to validate
the original release, exact approvals, plan and E1 identities, source and
build maps, executable bytes, seeds, argv, started/finished journals and
native completion. It checked the entire production-directory inventory,
rehashing each scientific payload and comparing the original SHA256 evidence.
It also reauthenticated the nine compatibility runs through their published
digest map. The compatibility reconciliation for F03/r001 remains confined
to the smoke campaign and preserves its original failure journal.

The [control replay](control_checks.log) rechecked all eight E1 acceptance
triplets and the original stationarity evidence, including the exact
RP060/r002 registered attempt001 and retained failed attempt. For every
production history, it checked the actual stress file, the zero-chemistry
trace and the final snapshot. The estimator is
`G=(Gxy+Gxz+Gyz)/(5T)+(GNxy+GNxz+GNyz)/(30T)` with volume normalization
already in the channels. Every run has 100 million stress samples and
195 actual multi-tau bins with exact pair counts. The actual event and
final reversible-pair files contain zero data rows. There were zero chemical
sweeps, creations, ruptures and temporary-association energy. Authenticated
source and empty partner states exclude reversible stress by construction.

The authenticated endpoint receipts cover 100,000 thermo samples,
10,000 synchronized COM/topology frames, 1,000 full-bead frames and a
valid final configuration per history. The replay additionally checked
the final particle identities, permanent topology and box against E1,
finite positions and velocities, and final FENE geometry. The complete
trajectory files were authenticated against the original independent
endpoint validation receipts.

## Combined manuscript inventory

The associating preservation audit reauthenticated the 45 ordinary receipts,
original production payloads and the 5,536 historical preservation bindings.
The separate [associating inventory check](associating_checks.log) replayed the stress grids and
verified all E1 ancestries and permanent identities. The published
associating compatibility review covers 15 native smoke runs.
The qualifying E2 starts and complete lineage for all 45 associating histories
are recorded in [trajectories.csv](manifests/trajectories.csv).

The combined inventory covers **69 trajectories and 6,900,000,000 MD steps**.
The nine native scientific outputs per history total 98,992,743,616 bytes
for associating production and 45,268,503,806 bytes for controls. The per-row
CSV byte totals also include native stdout and stderr.
It has 24 distinct geometry/replica E1 families covering eight geometries,
with three independent preparations per geometry. Native scientific files,
the original records and all approval and receipt paths remain at their
authenticated paths.

## Scientific scope

N=40 can retain slow collective relaxation. Nonlinear finite-timestep
accuracy remains unresolved. Ten historical E1 families lack contemporaneous
input and executable hashes. For associating production, the per-system E2
qualifications remain in full, including Ea10's qualified 88M endpoints
and the unresolved elevated triangle/conformation regime for r003. The
approved initial GPU-state readback and runtime independent candidate oracle
certifications remain `not_performed`. Numerical completeness does not
establish equilibrium, terminal stress relaxation or viscosity convergence.

## Reproduce on titan

Use the clean checkout of this dossier at its original absolute repository
location. Each command is CPU-only and bounded at 600 seconds. A timeout
or exception leaves the corresponding closure unverified.

```bash
cd /home/jramirez/UAMMD_KG
export PYTHONDONTWRITEBYTECODE=1
d=examples/KG_Assoc/reviews/scientific_dataset
timeout 600 python3 "$d/AUDIT.txt" nonassociating
timeout 600 python3 "$d/CHECK_CONTROLS.txt"
timeout 600 python3 "$d/AUDIT.txt" associating
timeout 600 python3 "$d/CHECK_ASSOCIATING.txt"
timeout 600 python3 "$d/TEST_NAVIGATION.txt"
```

The audit reuses each SHA256 only while file identity, size and timestamps
remain stable, with a final signature check. Associating validation also
uses the published same-input acceptance and snapshot result cache.
Reproduce while the immutable datasets are quiescent. The link utility
checks current receipt and parent digests without repeating a full production
payload hash pass. [Preservation report](PRESERVATION.md)

To regenerate the CSVs from the published audits and authenticated original
records, use a fresh scratch directory and compare the resulting inventories.

```bash
scratch=$(mktemp -d)
timeout 600 python3 "$d/INVENTORY.txt" "$scratch/manifests"
diff -r "$d/manifests" "$scratch/manifests"
```

# R7c architecture contrasts

Five systems at Ee=8, Ea=4 and polymer bead density 0.80 give two
controlled series. The functionality contrast uses f=3,4,6 at N=10.
The arm length contrast uses N=10,20,40 at f=4. Both reuse the same
f=4, N=10 reference, with three independent histories per system.

The reports and portable figures are in
`data/analysis/topology/network_topology_v1/architecture/`.
The base report is `report.md`, the supplementary report is
`clustering/report.md`, and the complete archive is
`clustering/r7c_architecture_review.zip`. Each Python plot script can
regenerate the corresponding PDF and PNG from the archive's adjacent CSVs.
For example, after extraction, run `python3 figures/degree_functionality.py`
from the archive root.

The main calculation reads sealed R7 summary tables, original initialization
headers and the published R2/R4/R5 tabulations. The narrow clustering scan
uses only the 500 retained R7 static snapshots per history and verifies the
entire 2-core fraction series against the sealed R7 per-frame data. It reuses
the authenticated R7 static reader and does no dynamic event replay. The
higher-core history and ten-block tables preserve the independent units for
comparison. There is no full R7 rerun.

The analysis can be regenerated in a fresh output directory by moving the
existing architecture folder aside first. With the standard environment on
titan, the commands are:

```bash
cd /home/jramirez/UAMMD_KG
unset PYTHONPATH PYTHONHOME
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
export MPLCONFIGDIR="$(mktemp -d)"
script=examples/KG_Assoc/reviews/network_topology/architecture/ARCH.txt
/usr/bin/python3 "$script"
/usr/bin/python3 "$script" --extra
```

`--smoke` scans only the baseline r001 history and writes to the distinct
`architecture_smoke` directory. Publications are staged in a temporary
directory so failed builds leave existing reports intact.

## Conventions

- Distinct-neighbor count per site is the mean simple degree divided by
  functionality. The degree distributions retain the actual degree.
- Bond count per site counts bonds once. The fraction of sites on
  interstar bonds counts two endpoints per interstar bond.
- Intrastar bond share divides intrastar by all reversible bonds. Bridge
  fraction uses simple edges. The parallel excess uses the difference of
  multigraph and simple cycle ranks per star.
- Neighbor exchange uses the R6 walking definition and total observation
  time per star. It is not inferred from the change between two snapshots.
- Local clustering is the mean over stars with zero assigned at degree
  below two. Transitivity pools closed and all wedges within each frame,
  then averages the resulting frame ratios. Triangles are simple graph
  triangles. Coreness is the highest k at which a vertex survives.
- Nominal Student-t intervals and sample SD use three history means.
  The half-run shift is a descriptive scale for drift. N=40 carries the
  original slow-mode, swelling and stationarity qualifications.

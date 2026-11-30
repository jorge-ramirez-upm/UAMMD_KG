# R2 Green–Kubo viscosity

The full results are at
`/home/jramirez/UAMMD_KG/data/analysis/rheology/green_kubo_v1`.
The [report](report.md) includes the master table and the
[full-precision CSV](viscosity.csv) includes all three history estimates,
cutoffs, uncertainty, sensitivity and scientific qualifications.

The local output includes `curves/` (23 system CSVs, 69 history curves),
`input_manifest.csv` with receipt hashes and E1/E2 identities,
`early_oscillations.csv`, `fits.csv`, `ratios.csv` and `provenance.json`.
The latter records the source and starting Git identities and SHA256 digests
of the complete R1 tree. New calculations preserve the signed measured lag
grid and do not mutate R1. The Git archive includes all seven figures
and the derived CSVs needed to reproduce them.

## Edit and regenerate a figure

Python 3.10 or newer, Matplotlib and NumPy are sufficient. Each script
uses the parent directory's CSVs and the colocated `plot_r2.py` helper.
Colors, fonts, limits and plotted systems are at the top of the script.

```bash
cd /home/jramirez/UAMMD_KG/data/analysis/rheology/green_kubo_v1/figures
python3 cumulative_vs_Ee.py
```

The [figure archive](figures.zip) can be extracted to a separate directory.
Run the scripts from its `figures/` subdirectory in the same way. The
basenames are `cumulative_vs_Ee`, `cumulative_vs_Ea`,
`association_vs_control`, `viscosity_summary`, `tail_EE08_EA08`,
`tail_EE08_EA10` and `tail_EE12_EA04`.

## Reproduce the CPU analysis on titan

From the repository root, choose a fresh version. The analyzer refuses
an existing output directory. `choices.csv` and `tail_windows.csv` contain
the scientifically selected windows at the observed lags. The tests
rerender every figure from derived CSVs alone in an isolated directory.

```bash
d=examples/KG_Assoc/reviews/rheology_green_kubo
out="$PWD/data/analysis/rheology/green_kubo_v2"
export PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR="$(mktemp -d)"
timeout 600 python3 "$d/ANALYZE.txt" --output "$out"
timeout 600 python3 "$d/FIGURES.txt" --output "$out"
timeout 600 python3 "$d/TEST.txt" --output "$out"
```

The starting SHA is `29ce9fec2228b4b4d06f4a597eb26cf300a67cf1`.
The commit containing this README is the publication revision. Text-suffixed
analysis sources preserve the frozen production source inventory. Generated
figure entry points use `.py`. [CPU checks](tests.log)

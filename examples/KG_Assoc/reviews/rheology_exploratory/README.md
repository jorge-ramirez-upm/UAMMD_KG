# R1 exploratory rheology

The complete analysis is on titan at
`/home/jramirez/UAMMD_KG/data/analysis/rheology/exploratory_v1`.
Use [report.md](report.md) for the scientific findings and [summary.csv](summary.csv)
for the 23-system table. The starting dataset commit was
`3fa621ab3149b274fcdbd17175d715ccf8e6039a`. The commit containing this
dossier publishes the analysis code and review. The runtime provenance records
the checkout SHA, analysis source hashes, parser hash, canonical manifest
digests, input histories and receipt hashes. No simulation code was used
to generate new measurements.

## Local files

- `curves/` contains one full-precision signed CSV per system. Columns
  include all three histories, mean, sample SD, SE, pointwise 95% interval,
  signed mean/SE, maximum leave-one-out shift and raw pair count.
- `matched/` contains 15 signed association-minus-control contrasts and
  the exact E1-family identities for all 45 matched pairs. It uses the
  same columns as `curves/`. Shared-control contrasts are dependent.
- `input_manifest.csv` preserves original parents, every history and
  receipt digest, and the original scientific qualifications.
- `figures/index.csv` maps every scientific figure script to its plotted
  system IDs and display mode. Each category has a small shared
  `plot_style.py`. Every PDF and PNG has a same-basename Python entry point.

All main G(t) panels use log-log axes. The plot code replaces nonpositive
values with NaNs for display, leaving breaks in the lines. It draws selected
log error bars only when the whole interval lies above zero. The 23 long-time
figures add signed replica curves, signed intervals, and raw pair support.
Curves on disk retain lag zero and all signed values.

## Regenerate one figure

The script reads the relative `../../curves/` directory and imports the
colocated plotting helper. Use Python 3 with Matplotlib and NumPy. Size, colors,
fonts, limits, legends and formats are editable at the top of each entry point.

```bash
cd /home/jramirez/UAMMD_KG/data/analysis/rheology/exploratory_v1/figures/energy
python3 Gt_vs_Ee.py
```

The Git review includes [selected figures](selected_figures.zip). The archive
contains the PDFs and PNGs, colocated editable scripts and only the CSVs
required by the selected figures. Extract it and invoke a script from its
own folder with the same command.

## Reproduce the full CPU workflow

From the repository root, use a fresh version. The analysis refuses any
existing version directory. Figure styles are rendered from the derived CSVs.

```bash
d=examples/KG_Assoc/reviews/rheology_exploratory
out="$PWD/data/analysis/rheology/exploratory_v2"
export PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR="$(mktemp -d)"
timeout 600 python3 "$d/ANALYZE.txt" --output "$out"
timeout 600 python3 "$d/FIGURES.txt" --output "$out"
timeout 600 python3 "$d/TEST.txt"
```

The last command tests the published local `exploratory_v1` figures, including
clean-room regeneration and byte-for-byte comparison. See [CPU tests](tests.log).
The small publication uses text-suffixed source scripts to preserve the frozen
production source inventory. The generated figure entry points use `.py`.

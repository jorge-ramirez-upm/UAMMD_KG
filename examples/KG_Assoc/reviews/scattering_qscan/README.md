# R5 extension: six specified wavevectors

Full results are on titan at
`/home/jramirez/UAMMD_KG/data/analysis/dynamics/com_self_scattering_qscan_v1/`.
The [report](report.md) explains the resolution criteria and physical findings.
The [resolution counts](resolution_counts.csv) and [relaxation table](relaxation.csv)
are the compact results.

The local directory contains `history_curves.csv`, `curves.csv` with
three-history means and nominal pointwise intervals, `history_relaxation.csv`,
`relaxation.csv`, `orientation_check.csv`, `orientations.csv`,
`q_scaling.csv` and the input history manifest. The original R5 axis-shell
calculation remains in its own directory.

The [portable archive](figures.zip) contains five PDF/PNG figure sets, each
with an editable same-basename Python script and the derived input CSVs.
From the extracted `figures/` directory run, for example:

    python3 scattering_vs_Ea.py

For a complete CPU regeneration on titan, use the original checkout and
fresh output path. NumPy, SciPy, Matplotlib and a C++17 compiler are needed.
The compiled tool only parses saved COM records.

    d=examples/KG_Assoc/reviews/scattering_qscan
    export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
    export MPLCONFIGDIR="$(mktemp -d)"
    timeout 600 python3 "$d/QSCAN.txt"
    timeout 600 python3 "$d/SUMMARIZE.txt"
    timeout 600 python3 "$d/FIGURES.txt"
    timeout 600 python3 "$d/TEST.txt"

Starting SHA `24821c07a2741349ddabcbce0142889bbfdfacc4`. The commit
containing this document is the publication revision. [CPU tests](tests.log)

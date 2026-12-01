# R5 self scattering and sticker partner persistence

The scientific interpretation is in [report.md](report.md). Full-resolution
results are on titan in these two canonical directories.

| Directory | Contents |
|---|---|
| /home/jramirez/UAMMD_KG/data/analysis/dynamics/com_self_scattering_v1 | History and ensemble correlations, wavevector-specific crossings and four figures |
| /home/jramirez/UAMMD_KG/data/analysis/dynamics/partner_persistence_v1 | History and system lifetimes, exact incident survival, rebinding and censoring counts, comparison table and three figures |

The [portable figure archive](figures.zip) contains all seven PDF/PNG pairs,
each colocated with an editable Python script and shared plotting helper.
The archive includes the required derived CSVs. Enter the corresponding
extracted figures directory and run a script, for example:

    python3 scattering_vs_Ea.py

To regenerate the numerical analyses from the original titan checkout,
use fresh output directories and Python 3, SciPy, NumPy, Matplotlib, and a
C++17 compiler. The compiled tools are read-only CPU parsers. Each original
trajectory or event stream is read once for the reduction, after a digest
pass. The small R3 and R4 tables supply input identities and reference
results.

    d=examples/KG_Assoc/reviews/scattering_partner_exchange
    export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
    export MPLCONFIGDIR="$(mktemp -d)"
    timeout 600 python3 "$d/EXCHANGE.txt"
    timeout 600 python3 "$d/SCATTER.txt"
    timeout 600 python3 "$d/SUMMARIZE.txt"
    timeout 600 python3 "$d/FIGURES.txt"
    timeout 600 python3 "$d/TEST.txt"

Starting SHA fbc00511a14b5b821381652fbf143b0adeeb3697. The commit containing
this document is the publication revision. [CPU tests](tests.log)

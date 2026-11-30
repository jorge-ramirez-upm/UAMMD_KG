# R4 molecular transport and cluster distributions

See the [report](report.md) for methods, results and the next-analysis plan.
Complete results are on titan beneath the established analysis tree.

| Directory | Contents |
|---|---|
| /home/jramirez/UAMMD_KG/data/analysis/dynamics/com_transport_v1 | 69 history MSDs, 23 replica-resolved system curves, fit diagnostics, matched mobilities, authenticated input identities and four figures |
| /home/jramirez/UAMMD_KG/data/analysis/topology/cluster_distributions_v1 | Full and largest-excluded probabilities, history metrics, Ea distribution distances and two figures |

The [portable figure archive](figures.zip) contains six PDF/PNG figures,
their same-basename editable scripts, the colocated helper and the exact
CSV inputs. From either extracted figures directory, run the script with
Python 3, for example:

    python3 msd_vs_Ee.py

To repeat the full analysis from the repository root, use a checkout at
its original location with Python, SciPy, NumPy, Matplotlib and g++.
The versioned output paths must be fresh. Each command is CPU-only.
The C++ tools parse existing files. They link no simulation code.

    d=examples/KG_Assoc/reviews/molecular_transport
    export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
    export MPLCONFIGDIR="$(mktemp -d)"
    timeout 600 python3 "$d/MSD.txt"
    timeout 600 python3 "$d/CLUSTERS.txt"
    timeout 600 python3 "$d/TRANSPORT.txt"
    timeout 600 python3 "$d/FIGURES.txt"
    timeout 600 python3 "$d/TEST.txt"

Starting SHA 9954cebbd1fb4b21de6d6e2206501abf7e64f4de. The Git commit
containing this document is the publication revision. [CPU tests](tests.log)

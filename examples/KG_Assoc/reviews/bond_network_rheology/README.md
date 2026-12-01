# R3 bond kinetics and network rheology

Start with the [scientific report](report.md) and
[R2 verification](R2_VERIFICATION.md). The full results live on titan.

| Directory beneath `/home/jramirez/UAMMD_KG/data/analysis` | Contents |
|---|---|
| `dynamics/bond_kinetics_v1/` | History and system kinetics, exact Kaplan–Meier steps, comparison to rheology, figures and input provenance |
| `topology/association_network_v1/` | History and system network metrics, first/second-half diagnostics and component-size distributions |
| `rheology/green_kubo_verification_v1/` | Replayed R2 estimates, paired intervals and fixed-stretch sensitivity |

The component distribution weights each snapshot equally within a history.
`pooled_star_fraction` is the fraction of star-frame observations belonging
to a component of that size. `cycle_rank` is (m-n+c) in the simple interstar
graph, including isolated vertices, and `parallel_excess` counts additional
interstar bonds between already linked star pairs. Incident survival uses
chemistry-sweep ages in τ. The comparison uses nominal two-sided
Student-t intervals across three histories. Whole-run metrics can combine
distinct structural regimes.

## Regenerate on titan

Use a checkout at its original location with Python 3.10+, SciPy, NumPy,
Matplotlib and a C++17 compiler. Only the standalone CPU event reader
is compiled. The analyzer requires fresh output directories so the
published versions are preserved.

```bash
cd /home/jramirez/UAMMD_KG
d=examples/KG_Assoc/reviews/bond_network_rheology
export PYTHONDONTWRITEBYTECODE=1
export MPLCONFIGDIR="$(mktemp -d)"
timeout 600 python3 "$d/VERIFY_R2.txt"
timeout 600 python3 "$d/ANALYZE.txt"
timeout 600 python3 "$d/COMPARE.txt"
timeout 600 python3 "$d/FIGURES.txt"
timeout 600 python3 "$d/TEST.txt"
```

The [figure archive](figures.zip) is portable. It includes the four sets of
PDF/PNG/script siblings and the two derived CSVs the scripts read. For example,
extract the ZIP, enter its `figures/` directory and run
`python3 bond_lifetime_vs_Ea.py`. The shared helper `plot_r3.py` is
colocated. The full scan and original trajectories are unnecessary for
figure regeneration.

Starting SHA `eae8071ddacf0db6518138c146722dba2f800c47`. The commit
containing this document is the publication revision. [CPU checks](tests.log)

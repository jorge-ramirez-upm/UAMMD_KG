# R8b.2 unattended dilute-star references

On titan, from the repository root:

```bash
./examples/KG_Assoc/reviews/molecular_conformations/r8b_production/launch_all.sh --check
./examples/KG_Assoc/reviews/molecular_conformations/r8b_production/launch_all.sh
```

The check reports the 30-box matrix, usable CPU/GPU software, particle counts,
disk headroom, projected workload and verified reusable attempts. It starts no
simulation. Launch runs sequentially and can be left in tmux. Repeat the same
command after an interruption. Only progress and log locations go to the
terminal. Native logs stay in the reported attempt, and detailed analysis and
publication logs stay with the campaign run summary.

## Runs and restarts

Each of the five architectures has three one-star replicas at each of O020
and O010. O010 doubles the target O020 volume using the same R8a radii and
one-star overlap convention. Both levels retain explicit solvent at total
density 0.85. The launcher uses Bulk, the standard star E1 preparation and
the validated compact KG observer. The force, integrator and thermostat
settings follow the existing workflow.

| Arm length | Initial full WCA E1 (τ) | Each extra full WCA window (τ) | Production (τ) | Compact spacing (τ) | Full dump spacing (τ) |
|---:|---:|---:|---:|---:|---:|
| 10 | 12,000 | 6,000 | 50,000 | 1 | 1,000 |
| 20 | 24,000 | 12,000 | 100,000 | 2 | 2,000 |
| 40 | 60,000 | 20,000 | 200,000 | 5 | 4,000 |

New boxes receive at least one full-WCA extension after E1, without
repeating the DPD preparation. The launcher checks sealed output, box, topology,
finite thermodynamics, sample spacing and permanent bonds. Extension screening
also checks the first and last blocks for Rg, extension, energy per bead,
shape and bending, as well as sampled periodic-image contacts and temperature.
Drift or sampled contacts can trigger two additional windows. At the limit,
numerically sound candidates with unresolved screening flags can produce
provisional measurements. Their warnings prevent automatic qualification in
the box comparison. A numerical failure stops the individual box. These
screening choices are in [settings.json](settings.json).

The verified F04_N010_O020/r001 20,000 τ segment and its analysis stay intact.
A separately seeded 50,000 τ segment starts from its verified checkpoint and
provides the main estimate at the common N=10 duration. The earlier segment
remains available as a separate diagnostic. Each box supplies one uninterrupted
segment to the main tables. Correlations never cross a restart boundary.

A completed attempt is reused only after checking its command, build and
parent receipts, file hashes and applicable compact completion seal. A native
nonzero exit gets one retry per launch in a fresh attempt. A later invocation
restarts incomplete stages from their verified parent and keeps older partial
results. A corrupt completed record blocks that history and the launcher moves
on to other independent boxes. A per-campaign lock prevents two launchers from
running together. The terminal prints the final summary path and returns a
nonzero exit if the publication failed or boxes are missing.

## Outputs

Everything remains under `data/analysis/dynamics/dilute_star_reference/`.

- `production/<case>/<replica>/` contains native attempts, checkpoints and receipts.
- `analysis/v1/per_history/` contains signed curves, times, distributions and diagnostics.
- `analysis/v1/campaign_runs/` contains live status, launcher logs and a final success,
  failure and warnings list.
- `analysis/v1/campaign-*/` contains the scientific report, box and overlap
  comparisons, and standalone scripts beside each PDF and PNG.

The two-level comparison uses independent boxes and prespecified 90% Welch
equivalence intervals. The initial margins are a factor of 1.15 in geometric
overlap, 1.10 in arm size and 1.30 in relaxation time. The actual overlap
uses the measured reference radius and the written box volume. The original
R8a geometric indicator remains in its own column. Unresolved times retain
bounds. A sparse trajectory with no observed image contacts and a successful
numerical screen alone leave dilute-limit qualification open.

# R6b CPU validation

Starting origin revision: `38b2e341f829f1b9cd626695f78797be617d1b53`.

Preflight validated the 45 associating job bindings without starting a
production analysis. The smoke processed only
`F04_N010_RP080_EE08_EA10/r001`
(history `0d3e2ab4f9682e56b8e1091bfb333a6d7623468a049dea5a0d23cf78e5cb403a`)
with four CPU threads. The history worker took 22.2 s on titan.

| Check | Result |
|---|---:|
| Saved topology frames checked against ordered replay | 10,000 |
| Final association state | Match |
| Bonds formed and bonds broken (R6 counts) | 5,316 and 5,303 |
| Distinct neighbors added and lost (R6 counts) | 9,646 and 9,628 |
| Detachment onsets and multiplicity-only edits (R6 counts) | 61 and 834 |
| Total comparisons with R5b (138 lags × 3 q × 2 frames) | 828 |
| Maximum absolute partition residual | 2.61 × 10⁻¹⁵ |
| Maximum absolute difference from R5b | 9.09 × 10⁻⁸ |
| Synthetic CPU tests | 5 passed |
| PDF/PNG/script sets regenerated from only the two derived CSVs | 8 of 8, byte-identical |
| Repeat of smoke command | Authenticated reuse, no replay |

The smoke replay verified the original payload hashes and used sealed R6
metrics and the sealed R5b history curve. The smoke outputs are under
`data/analysis/dynamics/connectivity_conditioned_scattering_v1_smoke/`.
The per-history CSV SHA256s are:

| Output | SHA256 |
|---|---|
| curves.csv | `64ab28e333a0b6e214592a0684258d9922d15f666f636817d5a04c21a54ccc68` |
| populations.csv | `29bc4f1977ed9bb6a42bf56d59b64964667ef0145112a5ddfa0bc73d36c24130` |
| reconstruction.csv | `9effbad82037df2c046d5ffcb73e998c16e3b47f6ebeae2321f932bd126304b6` |

For this history at q = 1.0 in the COM-subtracted frame, the
neighbor-retaining fraction fell from 0.979 at 1,000 τ to 0.232 at
100,000 τ. Its conditional scattering fell from 0.432 to 0.112.
Detachment-experiencing intervals represented roughly 0.2% and 0.8%
at those two lags, respectively. These observations refer to one
history. Replica comparisons for the shoulder await the manual run.

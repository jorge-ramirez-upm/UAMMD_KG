# R6c validation on titan

Starting revision `cce29dab2f64c9811c800e0904b329ef31844a2a`.
The CPU smoke processed only F04_N010_RP080_EE08_EA10/r001 in 39.1 seconds
with four threads. The 45-history preflight passed. The full campaign
remained unstarted.

- Matched the ordered event totals, 10,000 saved topology frames, final
  associations, all R6b category counts and all local eligibility counts.
- Checked 414 frame–lag MSD reconstructions. The largest absolute
  residual was 1.87 × 10⁻¹¹.
- Checked 78 overlapping lab/global MSD values from R4. The largest
  absolute difference was 6.42 × 10⁻¹².
- Passed the synthetic geometric, residence and signed-quadrature checks
  in `tests/TEST.txt`. Rigid translation gave zero local displacement.
- Regenerated eight figure sets byte-identically from the CSVs. A repeat
  smoke invocation authenticated and reused the completed history.

The single-history report is in
`data/analysis/dynamics/local_network_relaxation_v1_smoke/results/report.md`.
At q = 1 and 10,000 τ, class A scattering was 0.195 after global COM
subtraction and 0.280 after local subtraction. In the global frame,
category C was 0.782% of intervals and 7.42% of MSD at 100,000 τ.
The three-history comparisons will test reproducibility.

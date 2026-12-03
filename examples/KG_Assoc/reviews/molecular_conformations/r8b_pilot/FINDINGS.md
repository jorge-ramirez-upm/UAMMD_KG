# R8b titan pilot findings

The four authorized cases completed with one independently generated and
thermalized star per box. Starting native source revision
`911fdda355d9e58a621502032bfe2307240184b8`. The binaries were built on
titan with CUDA 12.8.93, GCC 11.2.0 and sm_61, and run on the NVIDIA
TITAN Xp. Native build, configuration, executable and output hashes are
recorded in the pilot attempt directories.

| N | Target Ω | Total / solvent beads | Box side (σ) | E1 wall (s) | Measurement wall (s) | RMS Rg (σ) | Mean arm² (σ²) | Sampled image contacts |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 10 | 0.05 | 1323 / 1282 | 11.58902 | 27.0 | 20.9 | 2.893 | 18.314 | 6 / 481 |
| 10 | 0.02 | 3308 / 3267 | 15.72952 | 35.3 | 26.3 | 2.989 | 19.952 | 0 / 481 |
| 40 | 0.05 | 11312 / 11151 | 23.69780 | 97.1 | 75.8 | 6.605 | 103.451 | 0 / 501 |
| 40 | 0.02 | 28279 / 28118 | 32.16240 | 149.4 | 139.5 | 5.899 | 82.476 | 0 / 501 |

The smaller N=10 box had direct self-image encounters within the WCA
cutoff and should be excluded as an image-free reference. The sampled
larger box had no contact. At N=40 the smaller box reached 97.5% of
the side in its maximum polymer span even though the recorded
coordinates had no direct self-image contact. The two N=40 box means
differ substantially. The largest box also has a 20.7 σ² shift in
mean Rg² between its first and final full-WCA equilibration blocks.
Thermal and bond stability are good, but the differences cannot be
separated from incomplete conformational sampling with one box per
condition. Use the larger level as the starting candidate and check
a larger one-star box for N=40. Neither volume is a qualified
dilute-limit reference yet.

| N | Target Ω | Lag step (τ) | Window (τ) | Arm-vector 1/e (τ) | Extension 1/e (τ) | Bend 1/e (τ) |
|---:|---:|---:|---:|---:|---:|---:|
| 10 | 0.05 | 5 | 2400 | 306 | 31.9 | 22.8 |
| 10 | 0.02 | 5 | 2400 | 264 | 29.8 | 18.3 |
| 40 | 0.05 | 10 | 5000 | 2198 | 154 | 140 |
| 40 | 0.02 | 10 | 5000 | 1563 | 308 | 224 |

These are measured brackets and interpolated point estimates for
single records. The N=40 windows are only about 2.3–3.2 times the
estimated arm-vector crossings. They do not establish the vector
tail or integrated time. Use longer stationary windows, compare
window subsets, and add independent boxes before reporting intrinsic
times. These vector measurements include whole-star rotation.
The extension and bend measurements test internal conformational
fluctuations.

## Cadence check, cost and production recommendation

A separate 600 τ N=10 segment at 1 τ output spacing gave an initial
bend correlation of 0.905 and a bend 1/e estimate of 16.8 τ. Aligned
downsampling to 2, 4 and 8 τ gave 17.0, 16.5 and 16.6 τ. The first
bend point was only 0.579 at 8 τ. Use approximately 1–2 τ bursts to
resolve the N=10 onset. Do not select cadence from the crossing
alone. The 600 τ record is too short to qualify the slow vector
tail. At N=40, 10 τ gave 14–22 measured spacings before the bend
crossing and is a reasonable working internal-mode cadence,
subject to finer onset validation. The smaller N=40 vector was
unresolved in the second half of its record. In the larger box,
both half-record estimates were close to 2,085 τ while the combined
estimate was 1,563 τ. Window sensitivity reinforces the need for
longer, demonstrably stationary segments even when the coarse
crossing is easy to interpolate.

The main compressed dumps occupied about 16, 40, 143 and 358 MiB
in the order of the results table. On the largest box, 20,000
steps with periodic dumps off required 2.49 s in the native loop
and 9.50 s wall. The same length at the 10 τ stride took 5.44 s
in the loop and 12.44 s wall, adding 0.710 MiB per frame. This is
a single timing pair with the same initial configuration and
distinct native stochastic streams. At that byte rate, 10,000
stored frames would take about 6.9 GiB per history. Existing
compressed dumps suffice for bounded validation bursts. Use a
compact, independently validated molecular-observable writer
before sustained high-frequency production. Keep periodic full
configuration validation frames and record a reproducible
measurement seed in a future separately reviewed output/seed
interface. The unmodified KG pilot exposes no seed override or
logged effective seed.

For the full five-architecture study, start with the larger box
candidate, test image contact and size dependence from independent
starts, and add larger volumes where residual effects persist.
Use at least three independent boxes per accepted condition and
the design's prespecified precision and stationarity gates.
Select longer full-strength equilibration or continuous WCA
extensions for the visible slow shifts, particularly N=40.
Finalize architecture-specific sampling from short dense internal
mode bursts and longer continuous orientational records. The
pilot provides working cadence and cost estimates. It leaves the
five-architecture production runs, final equilibration lengths and
dilute-reference times open.

The full pilot is in
`data/analysis/dynamics/dilute_star_reference/pilots/`,
including native logs, validation hashes, configurations, diagnostics
and arm vectors. `summaries/report.md` and `summaries/pilot_review.zip`
contain the derived tables and portable editable figures. No other
architecture/dilution combinations or additional replicas ran.

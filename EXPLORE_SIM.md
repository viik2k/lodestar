# EXPLORATORY: a scan-law simulator for stage 3 (ROADMAP.md §4.2)

Not pre-registered (no FREEZE entry). This is the forward model the ML screener will be trained on, and it has to
earn that: before it injects anything invented, it must reproduce three systems that Gaia really measured.
Code: `src/gaia_dark/sim.py`. Run: `uv run python -m gaia_dark.sim`.

## Model

- **When and at what angle Gaia looked:** DR4's `commanded_scan_law` (17.3 M rows, one per 10 s), cut to a box round
  the star. A transit is counted when the star crosses either field of view (along-scan zero crossing) within
  0.35° across-scan of its centre. No gaps, dead time or rejected transits are modelled.
- **What it measures:** one along-scan position per transit: 5-parameter motion plus the photocentre orbit.
- **What Gaia publishes for an unfitted star:** a least-squares 5-parameter fit, once over the DR3 window (to
  2017-05-28) and once over DR4's (to 2020-01-20). The fit is linear, so the *change* in proper motion between the
  two does not depend on the true position, parallax or proper motion: it is a clean prediction from the orbit.

## Known-answer test (written and committed before the first run)

Input: the DR4 orbits of Gaia BH1, BH2 and BH3 (`results/dr4_nss_raw.csv`). Predict, compare to the published:

1. **Proper-motion change** DR4 − DR3, a 2-vector. Pass for a star: |predicted − observed| < 30 % of |observed|.
   **BH3 must pass** (observed ΔPM = −8.50, +6.35 mas/yr); otherwise the simulator is wrong and stage 3 stops here.
2. **DR4 excess noise** (`astrometric_excess_noise`: BH1 1.126, BH2 1.947, BH3 6.583 mas) against the rms residual
   of the noise-free fit. Pass: within 30 %.
3. **Control:** the same comparison for BH3 with 1,000 random periastron times and node angles. The share that
   passes line 1 by luck is the test's false-pass rate; it should be a few per cent at most.

Known beforehand (the transit counter was tried while writing this): 71 / 160 / 76 transits predicted for
BH1 / BH2 / BH3, 67 / 151 / 77 matched in DR4.

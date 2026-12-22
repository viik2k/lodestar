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

## Results: known-answer test (run 2026-12-22): PASS

| | transits DR3 (pred / obs) | DR4 | ΔPM predicted (mas/yr) | ΔPM observed | miss | DR4 excess noise pred / obs (mas) |
|---|---|---|---|---|---|---|
| Gaia BH1 | 47 / 48 | 71 / 67 | −0.75, +0.01 | −0.92, −0.10 | 23 % | 1.114 / 1.126 |
| Gaia BH2 | 91 / 89 | 160 / 151 | −2.27, +0.54 | −1.84, +0.92 | 28 % | 1.999 / 1.947 |
| Gaia BH3 | 46 / 41 | 76 / 77 | −8.15, +6.66 | −8.50, +6.35 | **4.5 %** | 6.931 / 6.583 |

Control: 25 of 1,000 random phase + node orbits (2.5 %) pass BH3's line by luck. Nothing was tuned. The weak spot is
the parallax change: BH3's is predicted +0.75 mas and observed +0.32 (DR4 error 0.52), BH2's +0.37 against +0.84.

## Injection into the cheap screen: plan (written before the run)

BH3 passed periastron in 2018.2, inside DR4's window, when its star moves fastest. So "the screen ranks BH3 high" may
be luck of phase. The simulator can say how often a BH3-like system scores as BH3 did.

- **Systems:** M1 = 0.8 M☉, dark companion M2 = 0.6 (white-dwarf control), 1.4, 3, 5, 10, 20, 33, 60 M☉; P = 1,000 to
  30,000 d, 8 log steps; e uniform in 0–0.9; isotropic orientation; random phase; 400 systems per cell.
  Plus **BH3 twins**: BH3's own P, e, M2, a, with random phase and orientation (4,000).
- **Sky:** 24 positions, drawn from the screen's own 5 % sample (so weighted like the population), real scan law.
- **Errors:** σ_pm from the fit's covariance, scaled by √(rms² + 0.15²) mas per CCD and 9 CCDs a transit. Checked
  against the BHs' published σ_pm first. Distances 0.6 and 2 kpc.
- **Recovered** = z_pm ≥ 5 and Δv_t > 30.6 km/s ("ranks above BH3"); also Δv_t > 10 (the sweep's floor).
  Δv_t itself does not depend on distance (the wobble and the parallax both scale as 1/d).
- **Also asked:** the share of recovered systems with DR4 RUWE > 30, i.e. thrown away by the sweep's "clean" flag.
  RUWE ≈ √(1 + rms²/0.15²). BH1 and BH2 imply 0.175 and 0.114 mas for that 0.15; BH3 implies 0.53, so for stars
  as bright as BH3 (G = 11.2) this overstates RUWE.
- **Reading, fixed now:** if fewer than half of BH3 twins beat Δv_t 30.6, the BH3 rank flatters the screen and the
  sensitivity claim in EXPLORE_SCREEN.md needs that caveat.

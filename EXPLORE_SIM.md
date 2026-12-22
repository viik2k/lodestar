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

## Results: injection (run 2026-12-22)

Quoted DR4 σ_pm check first: predicted / Gaia, mas/yr: BH1 0.051, 0.045 / 0.061, 0.054; BH2 0.050, 0.055 / 0.054,
0.063; BH3 0.255, 0.227 / 0.290, 0.225. Good to about 20 %.

- **BH3's rank flatters the screen.** Of 4,008 BH3 twins, **19 %** score above BH3's 30.6 km/s (17–19 % across seeds
  and an across-scan limit of 0.30–0.40°). The median twin scores 14 km/s; 75 % clear the sweep's 10 km/s floor. That is
  under the "half" line fixed above, so EXPLORE_SCREEN.md's sensitivity claim carries this caveat.
- **Why: phase.** Twins beat BH3 only if periastron falls in about 2015–2018 (37 %, 75 %, 72 %, 19 % for 2015, 16, 17,
  18; 0 % in every other year). BH3's own was 2018.2.
- **What the screen can see** (share with Δv_t > 10 km/s, 0.6 kpc):

| M2 (M☉) | 1,000 d | 1,626 | 2,643 | 4,296 | 6,983 | 11,352 | 18,455 | 30,000 |
|---|---|---|---|---|---|---|---|---|
| 0.6 (white dwarf) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1.4 | 0 | 0.18 | 0.20 | 0.04 | 0.01 | 0 | 0 | 0 |
| 5 | 0.02 | 0.75 | 0.72 | 0.40 | 0.11 | 0.03 | 0.01 | 0.01 |
| 10 | 0.20 | 0.87 | 0.87 | 0.58 | 0.19 | 0.08 | 0.04 | 0 |
| 33 | 0.61 | 0.95 | 0.94 | 0.80 | 0.47 | 0.17 | 0.05 | 0.04 |

  Against the higher bar of outranking BH3, 33 M☉ manages 10 % at 4,296 d, and nothing under 10 M☉ gets there. Full
  table: `results/explore_sim_screen.csv`; plot: `plots/explore_sim_screen.png`.
- **A RUWE > 30 cut throws away the real ones nearby:** at 0.6 kpc 95–100 % of the injected systems that outrank BH3
  have DR4 RUWE > 30; at 2 kpc none do. (Assumes 0.15 mas per CCD. BH3, at G = 11.2, implies 0.53, so for the
  brightest stars this overstates RUWE.)
- **A better separator (found after the run):** residual rms / |ΔPM| is 0.36–0.83 yr (1–99 %) at every distance from
  0.3 to 4 kpc, and DR3 RUWE is already ≥ 1.4 in ≥ 99 % within 2 kpc. Broken DR4 fits mostly have a quiet DR3.

**For stage 3:** past ~7,000 d two mean proper motions say little even about a 33 M☉ companion. That gap is what the
epoch-data screener has to fill, and "BH3-like" must mean random phase, not BH3's own.

**Limits:** no transit gaps or rejected transits, no quoted-error scatter, no contaminants (resolved binaries,
hierarchical triples, crowding), dark companions only, uniform eccentricities to 0.9.


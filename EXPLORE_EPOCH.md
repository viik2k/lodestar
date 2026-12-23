# EXPLORATORY: reading DR4's raw transits, and the first screener on them (ROADMAP.md §4.2)

Not pre-registered (no FREEZE entry). This is the development ground for stage 3: the plan that gets frozen will be
written from what is learned here. **No star from the full-sky screen's list is read here.** (Amended the same day: 68
stars of the 5 % sample's list were read later as a development field, see `EXPLORE_SCREENER.md` § Attack.) The only epoch data used
are the three known black holes (known answers) and a random set of quiet stars (noise calibration), which are
excluded from any later search. Code: `src/gaia_dark/epoch.py` (reader), `src/gaia_dark/epoch_test.py` (this test).

## Known-answer tests (written and committed before the first fit)

Seen beforehand: the column list and the first row of Gaia BH3's table, nothing fitted. Data: DR4 `EPOCH_ASTROMETRY` through
DataLink, one along-scan position per CCD (mas, relative to `ra0`, `dec0`), up to 10 per transit.

Reader: CCDs with `used_by_agis_al`, inverse-variance mean per transit (weights from `centroid_pos_error_al`), transit
error floored by the scatter of its CCDs. Times are TCB since 2010.0 plus the barycentric correction.

1. **Scan law.** Match each real transit to the simulator's predicted ones (within 2 minutes). Pass per star: ≥ 90 % of real
   transits matched, median |Δψ| < 0.5°, median |Δ parallax factor| < 0.01. This tests `sim.py` transit by transit.
2. **Published single-star solution.** A 5-parameter fit to the real transits, equal weights (excess noise dominates),
   gives DR4's `parallax`, `pmra`, `pmdec`. Pass per star: all three within 1 published σ (same data, same model, so
   agreement should be much better than 1σ; the slack is for weighting).
3. **Published orbit.** Subtract the published DR4 orbit, refit the 5 parameters. Pass per star: residual rms falls by ≥ 5× and
   ends < 0.3 mas.
4. **Blind orbit.** From BH3's transits alone, with no use of the published elements: a grid over P (100–20,000 d),
   e and periastron, linear in the other nine parameters, then refined. Pass: P within 20 % of the published period
   and photocentre a0 within 20 %. BH3's period is 2.2× DR4's span, so this may fail honestly; BH1 and BH2 must pass at 5 %.

## Results: known-answer tests (run 2026-12-23)

| | transits | T1 matched | T2 worst pull (σ) | rms: 5-par → published orbit (mas) | T4 blind P (d) / published | blind a0 (mas) / published |
|---|---|---|---|---|---|---|
| Gaia BH1 | 64 | 86 % (fail) | 0.30 | 1.18 → 0.075 | 185.29 / 185.33 | 2.73 / 2.70 |
| Gaia BH2 | 144 | 89 % (fail) | 0.32 | 1.99 → 0.034 | 1,277.7 / 1,276.9 | 3.68 / 3.69 |
| Gaia BH3 | 63 | 89 % (fail) | 0.25 | 6.87 → 0.045 | **4,198 / 4,143** | 27.2 / 26.9 |

- **T2, T3, T4 pass for all three.** BH3's orbit comes out of its raw transits alone to 1.3 % in period, although DR4 covers
  less than half of it.
- **T1 fails its ≥ 90 % line.** Angles and parallax factors agree (median 0.003–0.17°, 0.0006). The missed transits are all at the
  edge of the field: at an across-scan limit of 0.45° (the simulator used 0.35°) 100 % of real transits are predicted, but then
  27–36 % of predicted ones have no real counterpart. So `sim.py` swaps some transits; its DR3/DR4 fits were already
  shown insensitive to 0.30–0.40°. For the screener this is moot: injections go into **real stars' own transits**.

## Calibration stars (chosen before any was read)

From the 5 % sample, Δv_t < 10 km/s (so none is on the sweep's list), 75 per G bin (9–12, 12–14, 14–16, 16–18) and kind:
**quiet** (DR3 and DR4 RUWE < 1.2, z_pm < 4: hosts for injections), **disturbed** (DR4 RUWE > 1.4: real contaminants, mostly
ordinary binaries) and **random** (no RUWE cut). Source ids: `results/explore_epoch_cal.csv`. All are out of any later search.

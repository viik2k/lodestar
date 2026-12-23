# EXPLORATORY: reading DR4's raw transits, and the first screener on them (ROADMAP.md §4.2)

Not pre-registered (no FREEZE entry). This is the development ground for stage 3: the plan that gets frozen will be
written from what is learned here. **No star from the full-sky screen's list is read here.** The only epoch data used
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

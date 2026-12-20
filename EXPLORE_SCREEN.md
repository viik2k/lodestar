# EXPLORATORY: cheap screen for systems DR4 never fitted (ROADMAP.md §4.1)

**Not pre-registered in the AGENTS.md sense** (no FREEZE entry, so all of it is exploratory). The score and the
known-answer test below were written and committed *before* the sample run, so the commit history shows them
coming first. One honest caveat: while checking the archive schema the agent had already queried Gaia BH1, BH2
and BH3's DR3 and DR4 proper motions (BH3: ΔPM ≈ 10.6 mas/yr). The score was not tuned on those numbers, but
it was not written blind to them either.

Run: `uv run python -m gaia_dark.screen`. Code: `src/gaia_dark/screen.py` (imports `dr4.py`/`m1.py`, changes
nothing frozen).

## The idea

A binary with a period longer than DR4's 66 months (BH3: 11.6 yr) gets no DR4 orbit, but its photocentre's
mean motion over 34 months (DR3) and 66 months (DR4) differ, because the two windows average different arcs
of the orbit. The heavier and dimmer the companion, the bigger that change in tangential velocity. So:

- **ΔPM:** DR4 proper motion minus DR3 proper motion, both from the single-star (5/6-parameter) solutions.
- **z_pm** = sqrt(Δμα*² / (σ3² + σ4²) + Δμδ² / (σ3² + σ4²)), errors per component. Adding the variances is
  conservative: DR3's data are a subset of DR4's, so the true error of the difference is smaller, and DR4's
  errors on a perturbed star are inflated anyway (BH3's DR4 σ is 5× DR3's).
- **Δv_t** = 4.74047 · |Δμ| / ϖ_DR3 (km/s): the change in tangential velocity, the physical size of the kick.
- **Score (primary):** Δv_t, counted only where z_pm ≥ 5 (else the score is 0: no significant change).
- **Secondary, reported, not ranked on:** z_pm alone, DR3 and DR4 RUWE.

## Population

DR3 `gaia_source` rows with ϖ/σ_ϖ > 10 (so Δv_t is a velocity, not noise), matched to DR4 through
`gaiadr4.dr3_neighbourhood` with `probable_match = true` (ESA's own match, not the frozen `pick_match`; this
is a whole-sky screen, not an orbit comparison), and with a DR4 proper motion.

## The run, step one: a sky sample

A full-sky join is about 75 M rows (one 1/2000 chunk of source_id held 38 k) and ESA caps anonymous jobs at
60 s, so step one is a **systematic sky sample**: 100 chunks, each 1/2000 of the source_id range, evenly
spaced over it (source_id's high bits are the HEALPix level-12 index, so this samples ~5 % of the sky,
weighted by star density like the population itself). BH3, BH1 and BH2 are scored by the same code and
placed against the sample's distribution.

Outputs: `results/explore_screen_sample_summary.csv` (score quantiles, tail counts),
`results/explore_screen_bh.csv` (the three BHs' numbers and percentiles), `plots/explore_screen.png`.

## Known-answer test (written before the run)

- **Pass:** Gaia BH3's primary score is in the top **1 %** of the population (estimated from the sample).
- **Strong pass:** top **0.1 %**.
- **Fail:** below the top 1 %. Then the screen, as defined, is not worth running full-sky; say so.
- Also reported: how many stars of the full population would outrank BH3 (sample count × 2000/100, with a
  Poisson interval). That number decides whether a full-sky run is a short list or a haystack.
- BH1 (P = 186 d) and BH2 (P = 1277 d) are reported, no pass line: BH1's orbit is short enough to average out
  over both windows, so it should *not* stand out; BH2's might.

## Results

(filled in after the run)

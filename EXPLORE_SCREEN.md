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

## Results (run 2026-12-20, code as committed with this section)

> **Corrected 2026-12-22.** This sample was truncated by a silent row cap. BH3 is still a strong pass, but at the top
> **0.0014 %**, with **~1,360** stars above it full-sky, not 0.0012 % and ~780. See § Corrected sample at the end. The
> text below is kept as it was written.

**Known-answer test: STRONG PASS.** Gaia BH3 scores Δv_t = 30.6 km/s (z_pm = 39.6, |ΔPM| ≈ 10.6 mas/yr at
ϖ = 1.64 mas). In the sample, 39 of 3,209,792 stars score higher: top **0.0012 %**, against a strong-pass line
of 0.1 %. Scaled to the whole population (~64 M stars), **~780 stars outrank BH3 (95 %: 555–1,066)**.

| | Δv_t (km/s) | z_pm | DR3 / DR4 RUWE | stars above it in the sample | top fraction | by z_pm alone |
|---|---|---|---|---|---|---|
| Gaia BH3 | 30.6 | 39.6 | 3.41 / 12.4 | 39 | 0.0012 % | 0.16 % |
| Gaia BH1 | 2.1 | 6.8 | 7.64 / 6.42 | 119,867 | 3.7 % | 7.9 % |
| Gaia BH2 | outside the population: its DR3 single-star ϖ/σ is 6.4 (≤ 10) | | | | | |

- The physical score earns its place: ranked on significance (z_pm) alone, BH3 sits at 0.16 %, about 130×
  further down the list than on Δv_t.
- BH1 does not stand out, as predicted (186 d averages out over both windows).
- **BH2 falls out of the population**, and that is a finding, not a footnote: the orbit spoils DR3's
  5-parameter fit, so its single-star parallax is only 6.4σ (its NSS parallax is far better). A ϖ/σ cut on the
  single-star solution throws away exactly the perturbed stars a screen like this hunts for. A full-sky run
  should take the parallax from the NSS solution where one exists, or cut on G instead.
- Sample: 11.5 % of stars have z_pm ≥ 5, and the median z_pm is 1.49 (≈ 1.18 expected for two unit-normal
  components). So either the quoted errors are too small or DR3 and DR4 differ systematically (frame,
  colour terms) by more than the errors. It does not touch the tail BH3 lives in (z ≈ 40), but a full run
  should model it.
- Quantiles of Δv_t (km/s) over the sample: median 0.31, 99 % 4.1, 99.9 % 7.3, 99.99 % 12.6.
  Plot: `plots/explore_screen.png`.

### What outranks BH3: mostly broken DR4 solutions (checked after the run, so exploratory twice over)

The 39 sample stars above BH3 are in `results/explore_screen_tail.csv`. Looked at after the fact:

- **30 of 39 have DR4 RUWE > 30** (BH3: 12.4), while DR3 RUWE is ~1.1 for most of them. Only 0.0057 % of the
  sample has DR4 RUWE > 30. Their DR4 proper motions are often wildly off (e.g. −3.5 → −69 mas/yr). These look
  like DR4 single-star solutions that failed, not orbital motion.
- **`probable_match` is not unique:** 3 DR3 stars have two "probable" DR4 matches. In all three, one of the
  pair is a high-RUWE DR4 source with a nonsense proper motion, so a DR3 source that DR4 split into two
  components scores high on the wrong component. The frozen `pick_match` (nearest, |ΔG| ≤ 0.3) would choose
  one; this screen did not.
- **None of the 39 has a DR4 NSS solution** (orbit or acceleration). Control: the same query returns BH3's
  DR4 AstroSpectroSB1 and BH1's DR4 Orbital solutions, so the lookup works. Note that BH3 *was* fitted in DR4
  (AstroSpectroSB1, with RVs), so it tests the screen's sensitivity to a BH3-sized signal, not its ability
  to find an unfitted one.
- If the DR4 RUWE > 30 stars were dropped (a cut chosen after looking, so it does not count), 9 of the 39 stay
  ahead of BH3, which scales to **~180 stars full-sky**.

### Verdict

The cheap screen sees a BH3-like signal clearly: it lands in the top few hundred of ~64 M stars, so a
full-sky list is a short list, not a haystack. Its contaminants are DR4 solution failures and split sources,
and both are easy to name. Before a full-sky run: parallax from NSS where available, one match per DR3
star, and a stated cleaning rule for broken DR4 solutions (e.g. DR4 RUWE, or the DR4 pm error against the
DR3 one). All of it is written down before that run, the way this file was.

## Full-sky run: plan (written and committed 2026-12-21, before the run)

Still exploratory: no FREEZE entry, and two of the changes below (the RUWE flag, the match rule) were chosen
after looking at the sample's tail. Code: `src/gaia_dark/screen_full.py` (imports `screen.py`, `dr4.py`;
changes nothing in either). Run: `uv run python -m gaia_dark.screen_full`.

**Changes from the sample run, as the sample's verdict asked:**

1. **Population** = A ∪ B, one row per DR3 star.
   - A: DR3 `gaia_source` single-star ϖ/σ > 10, as before.
   - B: DR3 stars with an astrometric NSS solution (`gaiadr3.nss_two_body_orbit` or
     `gaiadr3.nss_acceleration_astro`) whose NSS ϖ/σ > 10. For these, **the NSS parallax replaces the
     single-star one** (highest NSS ϖ/σ if a star has more than one). This brings Gaia BH2 into the population.
   - Proper motions stay the single-star ones in both releases (DR3 `gaia_source`, DR4 `all_source_astrometry`),
     so the score measures the same thing for every star.
2. **One DR4 match per DR3 star:** for each pre-filtered DR3 star, fetch *all* its `gaiadr4.dr3_neighbourhood`
   rows and apply the frozen `dr4.pick_match` (nearest, |ΔG| ≤ 0.3). The star is scored with that pair only.
   If the picked DR4 source is not one that passed the pre-filter (or `pick_match` rejects it), the star is
   out of the list. The count of stars lost this way is reported.
3. **Broken DR4 solutions are flagged, not dropped:** `dr4_broken` = DR4 RUWE > 30 (BH3: 12.4). Two rankings
   are reported: **raw** (everything) and **clean** (`dr4_broken` removed). The 30 comes from the sample's
   tail, so the clean ranking is exploratory twice over.
4. **Server-side pre-filter:** ESA returns only pairs with z_pm ≥ 5 and Δv_t > 10 km/s (BH3: 30.6, so this
   cannot move anything above it). Chunks are 1/500 of the source_id range (≈ 16 s each, timed today), halved
   on failure, cached in `data/explore_screen_full_chunks/`.

**Known answers (pass lines written now):**

- **Consistency with the sample:** the sample predicted ~780 stars above BH3 raw (95 %: 555–1,066) and ~180
  clean (from 9 sample stars: 95 % ≈ 80–340). The full raw count lands in 555–1,066 → **consistent**. Outside
  it → find out why (population change, match rule, sample luck) **before** reading the list.
- **BH3 still on the list:** its own row must survive the match rule and score 30.6 km/s. If it does not,
  the run is broken.
- **BH2** (now in population B) gets a rank, no pass line: at P = 1277 d its orbit is about one DR3 window,
  so the two windows may or may not average different arcs.
- **The question the screen exists for:** of the clean stars that outrank BH3, how many have **no DR4
  orbit or acceleration solution** (`gaiadr4.nss_two_body_orbit`, `nss_acceleration_astro`,
  `bh_two_body_orbit`, `nss_multiple_orbits`)? Those are the "Gaia never fitted it" list, for follow-up only.

Outputs: `results/explore_screen_full.csv` (every pre-filtered star after the match rule, with flags and both
ranks), `results/explore_screen_full_bh.csv`, `plots/explore_screen_full.png`.

**Amendment, 2026-12-22, written after the sweep started but before any ranking was computed or read:** DR4 also
publishes supplementary NSS tables (`nss_two_body_orbit_supp`, 37,603 rows; `nss_acceleration_astro_supp`, 6,888;
`nss_multiple_orbits_supp`). A star listed there *was* fitted, so the "no DR4 solution" lookup now checks them too.

**Correction, 2026-12-22: the 5 % sample above was truncated.** ESA cuts anonymous jobs off at 50,000 rows without
an error, and 33 of the sample's 100 chunks sat exactly on it (all in dense fields). So the 2026-12-20 sample size,
BH3's top fraction, "~780 full-sky" and "~180 clean" are too low or biased, and so is the consistency line (555–1,066)
derived from them. The fetchers now refuse a capped result and split the range. The NSS id list for population B had
the same fault. The rerun's numbers replace them below; the old ones stay above as the record.

**Second amendment, 2026-12-22, before any full-sky ranking:** the simulator (`EXPLORE_SIM.md`) shows the "clean" cut
is wrong for this job. Within ~0.6 kpc nearly every injected black hole that outranks BH3 has DR4 RUWE > 30, so that
cut discards the real thing. It stays as a reported column. The ranking to read is a third one, **orbit-like**:

- DR3 RUWE ≥ 1.4 (a real orbit already spoils DR3's fit: ≥ 99 % of injected systems above BH3 within 2 kpc, 94 % at
  4 kpc), and
- 0.3 ≤ N4 / |ΔPM| ≤ 0.9 yr, with N4 the DR4 `astrometric_excess_noise` (mas) and ΔPM in mas/yr. The orbit sets both,
  so the ratio does not depend on distance; injected systems span 0.36–0.83 (1–99 %). BH3 itself: 6.58 / 10.6 = 0.62.

Caveat: the sample's tail had been seen (39 stars, from the truncated run) when this was written. By eye about three
of them would pass, with N4 estimated from RUWE.

## Corrected sample (run 2026-12-22, `screen_fix.py`)

Written before any full-sky ranking was computed. For each chunk still held at the cap, the rerun asks ESA for a
`COUNT(*)` and for every star with z_pm ≥ 5 and Δv_t > 10 km/s, which is all BH3's rank needs.

| | 2026-12-20 (truncated) | corrected |
|---|---|---|
| sample size | 3,209,792 | 4,723,467 |
| sample stars above BH3 | 39 | 68 |
| BH3's top fraction | 0.0012 % | **0.0014 %** (strong pass, line 0.1 %) |
| full-sky estimate above BH3 (95 %) | ~780 (555–1,066) | **~1,360 (1,056–1,724)** |
| of those, DR4 RUWE ≤ 30 | 9 → ~180 | 16 → ~320 |

- The 28 chunks fixed here held 1,400,000 rows and really have 2,846,065. Control: every star the truncated chunks had
  in the tail is in the new one, and all 39 old stars are among the 68 (`results/explore_screen_tail_fixed.csv`).
- **The full-sky consistency line is now 1,056–1,724 raw**, replacing 555–1,066.
- Not redone: BH1's rank, the z_pm-only rank and the Δv_t quantiles above. They need the whole distribution, not the
  tail, so they still describe the truncated sample.

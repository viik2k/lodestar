# DR4 test of the M2 v2.2 shortlist

Status: **frozen on 2026-11-29, before Gaia DR4** (release 2 December 2026, about 12:00 CET). No DR4
data had been looked at. The sha256 is in `comms/log.md` (FREEZE DR4_PLAN). Later changes must be
logged there as deviations, with their reason, before the affected step is run.

## What is tested

- The frozen M2 v2.2 shortlist (`results/m2_candidates.csv` at 69554e8; sha256 in comms/log.md,
  FREEZE v2.2): Tier B = rank 19, Gaia BH1, Gaia BH2. Tier A is empty.
- Gaia BH3 (4318465066420528000), as an out-of-sample known answer. It has no DR3 orbit, so the
  search could not have found it.
- Not part of this test: re-running the whole v2.2 triage on the DR4 catalogue. That would be a
  separate, exploratory step.

## DR4 inputs

DR4 covers 66 months of data, against 34 for DR3. Table names are from ESA's DR4 content page as of
2026-11-29; if they change at release, the same content under its new name is used.

- **Match:** `dr3_neighbourhood`. ESA says not to assume a DR3 source_id stays the same.
  - Take the DR4 source with the smallest angular distance from the DR3 source.
  - No listed match, or a best match differing by more than 0.3 mag in G, means UNMATCHED.
  - BH3 has no DR3 orbit, but it does have a DR3 source, so it is matched the same way.
- **Orbit:** `nss_two_body_orbit` rows for the matched source that carry astrometric orbital elements
  (Thiele–Innes, or a0 with Campbell angles).
  - If there are several, prefer a combined astrometric + spectroscopic solution, as in DR3.
- **Also:** parallax, RUWE and G from `gaia_source`; RV amplitude and transit count from the DR4 RV
  products (the DR3 columns rv_amplitude_robust and rv_nb_transits, or their DR4 equivalents).
- **Reported but not used:** `nss_masses` (Gaia's own mass estimates).

## Method

The frozen M2 v2.2 code, applied to the DR4 values:

- **Mass:** f = (a0/ϖ)³/P² and its lower bound f_lo (v2.1: draws over ϖ, a0 and P, with a0's
  linearised error).
  - Correlations are used only if DR4 documents the corr_vec layout and the e_amaj check passes
    (median |σ/e_amaj − 1| < 1e-3). Otherwise none are used.
  - If DR4 gives Campbell elements, a0 and its quoted error are used directly, with no correlations.
- **M1_lo = 0, so M2_min = f_lo.** All three shortlisted stars already had M1_lo = 0 in v2.2, and BH3's
  visible star is a giant. This is the most cautious choice, and it needs no DR4 photometry.
- **RV test:** C1 as in v2.2 (p_low < 0.01 fails), with the predicted 2K taken from the DR4 orbit.
  Untestable without an amplitude, or with fewer than 2 transits.

The analysis code is written after release, reusing `gaia_dark.m2` (`f_lower`, `p_low`,
`photocentre_a0`). The criteria below are the commitment.

## Verdict for each star

P3 is the DR3 period and P4 the DR4 period. DR3 covered T = 1038 d.

- **CONFIRMED:** all four hold.
  1. A DR4 astrometric orbit exists.
  2. The period agrees: |P4 − P3|/P3 < 0.10 if P3 < T, and < 0.25 if P3 ≥ T. DR3 periods longer than
     its own time span are poorly pinned. This criterion does not apply to BH3.
  3. M2_min > 3 M☉.
  4. The RV test passes or is untestable.
- **REFUTED:** either of these.
  - A DR4 astrometric orbit exists and criterion 2, 3 or 4 fails.
  - No DR4 orbit exists and DR4 RUWE < 1.4. A real photocentre wobble of about 3 mas or more, as DR3 claimed
    for all three, would push RUWE well above 1.4.
- **UNTESTABLE:** UNMATCHED, or no DR4 orbit with RUWE ≥ 1.4.

## Predictions (fixed before DR4)

| Star | DR3 values | Prediction | Reason |
|---|---|---|---|
| Gaia BH1 (4373465352415301632) | P 185.8 d, f 11.1, f_lo 6.9 M☉ | CONFIRMED | Known black hole: M2 = 9.62 ± 0.18 M☉ and P = 185.6 d from RVs (El-Badry+2023a, arXiv:2209.06833). |
| Gaia BH2 (5870569352746779008) | P 1352 d, f 6.7, f_lo 5.4 M☉ | CONFIRMED, and P4 closer to the spectroscopic 1277 d than to DR3's 1352 d | Known black hole: M2 ≈ 8.9 M☉, P ≈ 1277 d (El-Badry+2023b, arXiv:2302.07880). DR4's 66 months cover about 1.6 orbits; DR3 covered about 0.8. |
| Rank 19 (4467000291193143808) | P 1648 d, e 0.88, f 112, f_lo 24 M☉ | REFUTED | A mass function of 112 M☉ is not plausible. The orbit is not pinned down: P is 1.6× DR3's span, a0 significance is 6.4 (cut 5), the first-order error on f is 81% and goodness is 4.9. El-Badry+2023a App. E calls it not credible (NOTES.md, M1). |
| Gaia BH3 (4318465066420528000) | no DR3 orbit | M2_min > 3 M☉ if DR4 has an astrometric orbit; otherwise UNTESTABLE | Known black hole: M2 = 32.7 M☉, P = 11.6 yr (Gaia Collaboration, Panuzzo+2024). Its period is longer than DR4's span. |

## How to read the outcome

- **BH1 or BH2 not CONFIRMED:** the method, or DR4's orbit, fails on a known black hole. Find out why
  before trusting anything else.
- **Rank 19 CONFIRMED:** it becomes a massive dark-companion candidate that needs follow-up. It is not
  called a black hole.
- **Rank 19 UNTESTABLE:** the DR4 epoch astrometry (`epoch_astrometry`) could be fitted directly. That
  is a separate, exploratory step, not this test.

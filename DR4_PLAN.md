# DR4 test of the M2 v2.2 shortlist

Status: **frozen** 2026-12-02, before Gaia DR4 (release 2 December 2026, about 12:00 CET), at the
user's request. The sha256 of this file and of `src/gaia_dark/dr4.py`, `m2.py` and `m1.py` is in
`comms/log.md` (FREEZE DR4). No DR4 data or DR4-based results were looked at before the freeze commit; any
later change is a logged deviation. It was unfrozen on 2026-11-29 (UNFREEZE DR4_PLAN). The earlier freeze (sha256 e7acba31…, at 75d0bff) and its two logged sets of
clarifications stay in git history; this text absorbs them, and where they differ this text wins.

## What is tested

- **Arm A, four known answers.** The frozen M2 v2.2 shortlist (`results/m2_candidates.csv` at 69554e8;
  sha256 in comms/log.md, FREEZE v2.2): Tier B = rank 19, Gaia BH1, Gaia BH2 (Tier A is empty). Plus
  Gaia BH3 (4318465066420528000), which has no DR3 orbit, so the DR3 search could not have found it.
- **Arm B, a blind search.** The frozen v2.2 triage run over every DR4 astrometric orbit. Success
  criterion S1: BH1, BH2 and BH3 each end in Tier A or B. Every Tier A/B row is listed; there is no
  target count of new candidates.
- **What this can and cannot show.** DR4's 66 months contain DR3's 34, so DR4 is not independent of DR3:
  a spurious DR3 orbit can come back. CONFIRMED therefore means "DR4 reproduces the orbit and
  M2_min > 3 M☉", not an independent confirmation. Arm A's answers are all published, so it checks DR4
  and the pipeline on known answers. Arm B with BH3 is the stronger test: BH3 was never used to tune
  anything. It is still not an independent detection: BH3 was found (Panuzzo+2024) in Gaia's own
  DR4 pre-release astrometry, so recovering it tests this pipeline on data Gaia has already analysed.

## Code

`src/gaia_dark/dr4.py` at the re-freeze commit is the pre-release code, reusing `gaia_dark.m2`
(`f_lower`, `p_low`, `triage`) unchanged in method. Release day: `uv run python -m gaia_dark.dr4`.
Rehearsal on DR3 (DR3 rows reshaped into DR4's layout): `uv run python -m gaia_dark.dr4 dr3`. Any
release-day edit, such as a renamed table or column, is logged in comms/log.md as a deviation before the
run. A missing column stops the run. The steps, in order, are in RELEASE_DAY.md: first
`uv run python -m gaia_dark.dr4 preflight`, which checks every table and column against the released
schema and that `correlations` parses to the documented size. If ESA is overloaded, the `DR4_TAP`
environment variable may point to a mirror that serves `gaiadr4`; the run prints which TAP it used, and
that is logged as a deviation.

## DR4 inputs

Names are from ESA's DR4 draft data model (dated 20 May 2026). If a table or column is renamed at
release, the same content under its new name is used (a logged deviation).

- **Match** (Arm A, and for S1): `dr3_neighbourhood`. Take the DR4 source with the smallest
  `angular_distance` from the DR3 source. No listed match, or `|magnitude_difference|` > 0.3 mag, means
  UNMATCHED. `probable_match` is reported, not used. BH3 has a DR3 source and is matched the same way.
- **Orbit:** `nss_two_body_orbit` rows with `solution_type` Orbital or AstroSpectroSB1, DR4's astrometric
  types fitted in Campbell elements. Any other type counts as no orbit; in particular
  OrbitalPoorlyConstrained (significance < 5, the A2 floor). DR3's OrbitalAlternativeValidated and
  OrbitalTargetedSearchValidated do not exist in DR4. If a star has both types, AstroSpectroSB1 is used.
- **From the orbit row:** parallax and its error (fitted with the orbit, and the parallax the
  correlations refer to), period, eccentricity, semi_major_axis (photocentre a0, mas) and their errors,
  inclination, arg_periastron, t_periastron, semi_amplitude_primary (AstroSpectroSB1), significance,
  gof, and `correlations` (positions of ϖ, a0, P: 2, 5, 10 for Orbital; 2, 5, 12 for AstroSpectroSB1).
- **Per source:** RUWE, the 5-parameter parallax, ipd_frac_multi_peak and duplicated_source from
  `all_source_astrometry` (the single-star fit; `gaia_source.ruwe` is null for stars with NSS astrometry);
  ref_epoch from `gaia_source`; G and BP−RP from `all_source_photometry`; logg_gspphot and ag_gspphot
  from `ap_xp`; from `all_source_rvs`, the RV amplitude `rv_amplitude_robust` with its transit count
  `rv_nb_stat_transits_robust` (both filled only for G_RVS ≤ 14) and `external_apparent_grvs`.
- **Epoch RVs** (criterion 5): `rvs_epoch_parameters_single` through DataLink, for Orbital rows with
  G_RVS ≤ 14. Only transits with `rv_validity_flag` true and `outlier_status` not in {1, 4, 5, 6, 9, 11,
  13, 15} (the transits `rv_amplitude_robust` also excludes). Those are the statuses with an RV outlier
  (draft data model §17.2); transits that are outliers only in vbroad, grvs_mag or CCFmax are kept. The
  draft defines `outlier_status`; if the released table lacks it, only `rv_validity_flag` is applied, since
  DR4 already invalidates outlier transits (`rv_invalid_reason` bit 9), and that is logged as a deviation. A failed fetch makes the check untestable
  and is logged as a deviation; it is never silent.
- **Reported, not used:** `nss_masses`. FLAME masses are not used.
- **Fallback:** if DR4 ships Thiele–Innes elements for Orbital or AstroSpectroSB1 after all, a0, i and
  the angles come from the rehearsal's Thiele–Innes → Campbell adapter (`dr3_as_dr4`), with diagonal
  errors and no correlations. Logged as a deviation.

## Method (both arms)

- **Mass function:** f = (a0/ϖ)³/P², in M☉ with a0/ϖ in AU and P in years.
- **Lower bound f_lo:** the 2.275th percentile (2σ below) of f over 20,000 multivariate-normal draws of
  (ϖ, a0, P), seed 2, with DR4's errors and the (ϖ, a0, P) correlations from `correlations`. Not-fitted
  entries (NaN) count as uncorrelated. Also reported: `f_lo_diag`, the same draws with all correlations
  set to 0, and in Arm A the DR3 correlated f_lo from v2.2.
- **C1, the RV-scatter test** (v2.2): the predicted peak-to-peak RV is 2K_pred, with
  K_pred = 2π · 4.7405 · a0[AU] · sin i / (P[yr] · √(1 − e²)) km/s, the primary's semi-amplitude if
  the companion is dark. p_low is the chance that a real orbit sampled at `rv_nb_stat_transits_robust`
  random times over DR4's span (T = 2005 d) shows an amplitude as small as observed. **Fails only if
  p_low < 0.01 and** the observed amplitude / 2K_pred **< 0.5** (the same guard as criterion 5).
  Untestable without an amplitude or with fewer than 2 transits.
  - Why the guard (a change from v2.2, user's choice, 2026-11-29): C1 uses 2K_pred with no error
    allowance. BH1's DR3 orbit gives 2K_pred ≈ 163 km/s against a true ≈ 133 (ratio 0.82); for a
    BH1-like orbit over 2005 d, p_low at ratio 0.82 is 0.009 with 40 transits, so v2.2's C1 would
    refute a known black hole once DR4 makes it testable. A spurious orbit gives a ratio near 0.
- **Criterion 5, the RV-curve check** (new). Does the star move at least as much as a dark companion's
  orbit requires? A luminous companion only shrinks a0, so a measured K well below K_pred contradicts
  the orbit; K above K_pred suggests a luminous companion (f is still a lower bound).
  - AstroSpectroSB1: K = `semi_amplitude_primary`, fitted jointly with the orbit.
  - Orbital: K from a weighted least-squares fit of γ + K · (cos(ν + ω) + e cos ω) to the epoch RVs, with
    P, e, ω and the periastron time fixed at DR4's values. The sign of K is free (the astrometric node is
    ambiguous by 180°), and σ_K is scaled up by √(reduced χ²) when that exceeds 1. Needs ≥ 6 epochs.
  - z = (K − K_pred)/σ, where σ combines σ_K with K_pred's linearised error over (ϖ, a0, i, e, P),
    using the correlation block (and K's correlations for AstroSpectroSB1).
  - **FAIL** only if z < −3 **and** K/K_pred < 0.5. **Pass** otherwise. **Untestable** with no K
    (Orbital without ≥ 6 usable epochs), or when an Orbital fit that would FAIL has reduced χ² > 3
    ("model fits RVs badly"): a mis-phased model also gives K ≈ 0, but fits badly, while a star that
    really does not move fits a constant well.
  - Why two conditions: BH1's DR3 orbit predicts K = 81.5 km/s against the published 66.7 (ratio 0.82).
    With DR4's small errors, z alone could refute a real black hole over a modest systematic. A spurious
    orbit, where the star does not really move, gives a ratio near 0.
  - z > 3 adds the note "companion may be luminous"; the verdict is unchanged.

## Arm A: verdict for each star

P3 is the DR3 period, P4 the DR4 period. DR3 covered T = 1038 d. M1_lo = 0, so M2_min = f_lo: all three
shortlisted stars already had M1_lo = 0 in v2.2, and BH3's visible star is a giant. This is the most
cautious choice and needs no DR4 photometry.

- **CONFIRMED:** all five hold.
  1. A DR4 astrometric orbit exists (Inputs, Orbit).
  2. The period agrees: |P4 − P3|/P3 < 0.10 if P3 < 1038 d, < 0.25 if P3 ≥ 1038 d (DR3 periods longer
     than DR3's span are poorly pinned). Not applied to BH3.
  3. M2_min = f_lo > 3 M☉.
  4. C1 passes or is untestable.
  5. The RV-curve check passes or is untestable.
- **REFUTED:** a DR4 orbit exists and criterion 2, 4 or 5 fails; or criterion 3 fails and the central
  f ≤ 3 M☉ too; or no DR4 orbit exists and DR4 RUWE (`all_source_astrometry`) < 1.4.
- **UNTESTABLE:** UNMATCHED; or no DR4 orbit and RUWE ≥ 1.4; or criteria 2, 4 and 5 hold but
  f > 3 ≥ f_lo (noted "orbit too uncertain"): a wide error bar is not evidence against a massive
  companion. For a P > T orbit, a0 and P are degenerate; the referee estimates f_lo/f ≈ 0.3–0.7 at a0
  significance 5–20. BH3 with no DR4 orbit is UNTESTABLE whatever its RUWE: the RUWE rule assumes a
  period within the span, and BH3's 11.6 yr is not.

## Arm A predictions (fixed before DR4)

| Star | DR3 values | Prediction | Reason |
|---|---|---|---|
| Gaia BH1 (4373465352415301632) | P 185.8 d, f 11.1, f_lo 6.9 M☉ | CONFIRMED | Known black hole: M2 = 9.62 ± 0.18 M☉ and P = 185.6 d from RVs (El-Badry+2023a, arXiv:2209.06833). |
| Gaia BH2 (5870569352746779008) | P 1352 d, f 6.7, f_lo 5.4 M☉ | CONFIRMED, and P4 closer to the spectroscopic 1277 d than to DR3's 1352 d | Known black hole: M2 ≈ 8.9 M☉, P ≈ 1277 d (El-Badry+2023b, arXiv:2302.07880). DR4's 66 months cover about 1.6 orbits; DR3 covered about 0.8. |
| Rank 19 (4467000291193143808) | P 1648 d, e 0.88, f 112, f_lo 24 M☉ | REFUTED | A mass function of 112 M☉ is not plausible. The orbit is not pinned down: P is 1.6× DR3's span, a0 significance is 6.4 (cut 5), the first-order error on f is 81% and goodness is 4.9. El-Badry+2023a App. E calls it not credible (NOTES.md, M1). |
| Gaia BH3 (4318465066420528000) | no DR3 orbit | M2_min > 3 M☉ if DR4 has an astrometric orbit; otherwise UNTESTABLE | Known black hole: M2 = 32.7 M☉, P = 11.6 yr (Gaia Collaboration, Panuzzo+2024). Its period is longer than DR4's span. |

## Arm B: the frozen v2.2 triage on all of DR4

- **Input:** every `nss_two_body_orbit` row of type Orbital or AstroSpectroSB1 with ϖ > 5σ_ϖ and
  f > 0.5 M☉ (the v2.2 fetch cut; only these can reach B1), joined to the per-source inputs above.
- **Method:** `gaia_dark.m2.triage` as frozen in v2.2 (A1 solution type; A2 quality cuts on
  significance, gof, ϖ/σ and σ_e; B1 M2_min > 3 M☉ with M1_lo from the 50-pc main-sequence ridge; C1;
  flags F1–F8), with three settings changed for DR4: T = 2005 d (C1 and the F1 and F2 flags), the A1
  set = {Orbital, AstroSpectroSB1}, and C1's 0.5 guard (Method; user's choice, so a known BH1 weakness
  of v2.2's C1 cannot fail S1). f_lo uses the correlation block as in Method. The A2 thresholds
  (Halbwachs+2023, for DR3) are applied unchanged to DR4's columns of the same meaning; they are not
  re-tuned.
- **Reported, not cuts:** `f_lo_diag` and the RV-curve check for every Tier A/B row.
- **Output:** `results/dr4_armB_candidates.csv`, every Tier A/B row, ranked by f.
- **S1:** PASS if BH1, BH2 and BH3 (matched as in Arm A) each have a row in Tier A or B; otherwise FAIL,
  with the stage each missing star failed at (A1 for no orbit, A2, B1 or C1).
- **How to read:** any other Tier A/B row is a candidate for follow-up, not a discovery. v2.2 on DR3 kept
  rank 19, a known false positive, so false positives are expected. With about twice DR3's epochs, the
  unchanged A2 cuts are looser in effect, so expect more false positives per true one than in DR3.

## How to read the outcome

- **BH1 or BH2 not CONFIRMED, or S1 FAIL on BH1 or BH2:** the method, or DR4's orbit, fails on a known
  black hole. Find out why before trusting anything else.
- **S1 FAIL on BH3 only:** report it with its stage. BH3's period is twice DR4's span, so a partial
  orbit may be fitted poorly or not at all. This is a real miss of the method on DR4, not explained away.
- **Rank 19 CONFIRMED:** "orbit reproduced, mass implausible" if its central f > 33 M☉ (above BH3's
  32.7 M☉, the heaviest known black hole in a Milky Way binary; M2 ≥ f always). The verdict stays
  CONFIRMED; it is not called a candidate.
- **REFUTED by the no-orbit RUWE rule:** the rule is weaker than it looks. Rank 19 claimed a0 = 7.3 mas
  in DR3 but had RUWE 1.85, possibly because with P > T and e = 0.88 most of the motion is absorbed into
  proper motion. The report notes this.
- **Rank 19 UNTESTABLE:** fitting DR4's epoch astrometry directly would be a separate, exploratory step.

## Rehearsal on DR3 (results/dr4_rehearsal_dr3.csv)

DR3 rows reshaped into DR4's layout (Thiele–Innes → Campbell, σ(a0), σ(i) and ρ(ϖ, a0) linearised from
the DR3 correlation block, BH2's K1 from DR3's C and H). Because DR3 is compared with itself, the match,
period window, T = 2005 d path and Orbital RV-curve fit are exercised only by dr4.py's selfcheck.

- Arm A: BH1, BH2 and rank 19 CONFIRMED (rank 19 noted "orbit reproduced, mass implausible"), BH3
  UNTESTABLE. f_lo 6.87 / 5.41 / 24.0 against v2.2's 6.87 / 5.38 / 24.1. BH2's RV-curve check passes:
  K1 = 27.0 km/s against K_pred 24.7 (ratio 1.09, z = 1.3).
- Arm B: the same three Tier B rows as v2.2, with the same f_lo. S1 FAIL, on BH3 only, which has no DR3
  orbit.

## Changes from the earlier freeze (e7acba31)

- Clarifications 1 and 2 folded in (C1 over T = 2005 d; BH3 no-orbit rule; the meaning of CONFIRMED and
  the f > 33 M☉ note; RUWE caveat; pre-release code = the re-freeze commit).
- Inputs named from ESA's draft data model: RUWE from `all_source_astrometry`, parallax from the orbit
  row, the RV pair named, OrbitalPoorlyConstrained = no orbit, Thiele–Innes fallback.
- Which types count as an orbit: Orbital and AstroSpectroSB1. Clarification 2.4's other two A1 types do
  not exist in DR4.
- f_lo uses DR4's documented correlations (clarification 2.2 used none); both values reported.
- New: criterion 5 (RV-curve check) and Arm B with S1. The Arm A predictions are unchanged.
- From the referee's offers 7 and 8 (user's choices): C1 fails only with ratio < 0.5, in both arms;
  in Arm A, f > 3 ≥ f_lo is UNTESTABLE, not REFUTED. From the offer 4 review: the χ² > 3 guard on
  criterion 5's FAIL, and the false-positive note for Arm B.
- Release-day readiness (no method change): `correlations` read through TAP comes padded with NaN
  to 231 values (seen on real DR3 rows at ARI). It is trimmed to the documented size, where before it
  would have been dropped silently as the wrong size. Also new: the schema preflight, the `DR4_TAP` mirror
  override, and an unknown command-line argument now stops the run instead of running the rehearsal.
  From the referee's readiness review: the preflight samples each type on its own and fails if
  `a_thiele_innes` is filled, since a Thiele–Innes Orbital vector also has 66 entries. A row whose vector
  still falls back to no correlations is counted in a DEVIATION line.
- Gaps found against the draft data model (§10.8) before the release. None of them changes a DR3 result;
  the rehearsal outputs are byte-identical. A null `eccentricity` means a circular orbit (Circular
  subtype) and is read as e = 0. Before, it made the predicted RV swing NaN, which skipped C1 and could
  turn REFUTED into CONFIRMED. A null inclination (Faceon subtype) makes the RV checks untestable instead
  of giving a misleading p_low. As a guard, the epoch-RV filter falls back to `rv_validity_flag` alone
  if the released table lacks `outlier_status` (above). The Arm B fetch logs its row count and flags a round count as
  possibly truncated by a server row cap.

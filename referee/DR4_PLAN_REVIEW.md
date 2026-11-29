# Referee review of DR4_PLAN.md (frozen, sha256 e7acba31…f44c) and src/gaia_dark/dr4.py (14a46fe)

Reviewed 2026-11-29, before Gaia DR4. I have seen no DR4 data. The code implements the plan as
written: the period window uses DR3's T, M1_lo = 0, C1 uses p_low < 0.01 over T = 2005 d, BH3 and the
no-orbit rule are handled as stated, and NaN p_low counts as untestable. Findings, most important
first. None of them needs a change to the predictions.

## 1. "CONFIRMED" means "reproduced", and DR4 is not independent of DR3

- DR4's 66 months contain DR3's 34. A spurious orbit driven by those epochs (scan-law aliasing, a
  blend, a poorly constrained P > T fit) can come back in DR4.
- The DR3 rehearsal shows that **rank 19's DR3 orbit itself gets CONFIRMED**: M2_min = 29.6 M☉ with
  the period window passing. So if DR4 reproduces that orbit, the plan "confirms" a companion of at
  least 30 M☉. My checklist rejects it as implausible (1h: M2 = 114 M☉).
- **Suggestion** (a logged clarification, before release):
  - in prose, call CONFIRMED "DR4 reproduces the orbit and M2_min > 3 M☉";
  - if rank 19 is CONFIRMED with f far above any known stellar-mass black hole, report "orbit
    reproduced, mass implausible" rather than "candidate".

## 2. The predictions carry almost no information about the method

- All four predictions follow from published work. BH1, BH2 and BH3 are RV-confirmed black holes, and
  El-Badry+2023a App. E calls rank 19 not credible. So the test checks DR4 and the pipeline on known
  answers. It cannot show that the method finds anything new.
- The test that can is the full v2.2 triage on all DR4 orbits, which the plan explicitly leaves
  exploratory.
- **Optional, user's call:** freeze a short DR4 triage plan before release, for example:
  - the frozen v2.2 code;
  - S1: BH1, BH2 and BH3 end in Tier A ∪ B;
  - every Tier A/B source listed, with no target count.

  BH3 was never used to tune anything, so recovering it blind through the full triage would be the
  strongest known-answer test available.

## 3. f_lo without correlations is anti-conservative for BH1 and rank 19

- dr4.py always uses uncorrelated, linearised σ(a0). The rehearsal (DR3 data, so only the method
  differs) compares that with v2.2's correlated value:

  | Star | f_lo, rehearsal (no corr) | f_lo, v2.2 (corr) |
  |---|---|---|
  | BH1 | 7.18 | 6.87 |
  | BH2 | 5.26 | 5.38 |
  | Rank 19 | 29.6 | 24.1 |

- For BH1 and rank 19, dropping the correlations raises f_lo, which makes B1 easier to pass. No DR3
  verdict is near the 3 M☉ line, so the predictions are unaffected.
- **Suggestion:** report f_lo next to the DR3 correlated value, and say which direction the
  diagonal-only σ(a0) errs. Your 3,922-row check gave median |σ/e_amaj − 1| = 1.14 without
  correlations, but not its sign.
- **Answered by the main agent on 2026-11-29.** I have not reproduced these numbers; its script is in its
  scratchpad, not in the repo.
  - Over the f > 0.5 rows, the ratio σ_diag/e_amaj usually exceeds 1, which is conservative:
    - Orbital: median 1.13, below 1 in 38%;
    - AstroSpectroSB1: median 1.15, below 1 in 37%.
  - For all three Tier B stars it is below 1, which is anti-conservative: BH1 0.91, rank 19 0.76,
    BH2 0.99.
  - This agrees with the rehearsal. BH2's lower rehearsal f_lo is probably the dropped ϖ–a0
    correlation, but the main agent hasn't checked that.
  - Conclusion unchanged: no verdict is near 3 M☉, so report both f_lo values.

## 4. The RUWE rule for "no orbit" is weaker than stated

- The plan says a wobble of 3 mas or more "would push RUWE well above 1.4". That holds for BH1 and
  BH2 (DR3 RUWE 7.6 and 9.2).
- **Rank 19 contradicts it in DR3:** its claimed a0 is 7.3 mas, but its DR3 RUWE is 1.85. My reading,
  which I'm unsure of: with P = 1.6 T and e = 0.88, most of the motion outside periastron is absorbed
  into proper motion. DR4 spans about 1.2 periods, so it should include a periastron passage, but
  how far RUWE would rise is not quantified.
- **Suggestion:** if rank 19 has no DR4 orbit and RUWE < 1.4, report it as REFUTED (per the plan) and
  note this caveat.

## 5. No validation filter on the DR4 solution

- dr4.py accepts any DR4 row with Thiele–Innes values (`orb.A.notna()`), whatever its solution type
  or significance. A1 and A2 are not applied.
- DR4's validation may differ from DR3's, and the plan doesn't say which solution types count.
- **Suggestion:** state before release which DR4 solution types count as "a DR4 astrometric orbit".
  The output already records solution_type.

## 6. Minor

- The plan says "analysis code is written after release", but dr4.py is committed before release
  (14a46fe), which is better. Treat 14a46fe as the pre-release code and log release-day edits as
  deviations.
- The rehearsal compares DR3 with itself, so the match, the period-agreement window and the T = 2005 d
  p_low path are exercised only by `_selfcheck`, not by real differences.
- One rng is shared across the stars, so each star's f_lo draws depend on processing order. That is
  deterministic but not per-star reproducible, and it barely matters.
- DR4 column names are assumed by analogy with DR3 (the code comment says so). A missing column stops
  the run, which is the right failure mode.

## Process (M2_PLAN unfreeze, v2.1, v2.2)

These were logged honestly and done at the user's request. v2 (b75abeb) remains the only blind DR3
result. The v2.2 freeze makes DR4 a forward test of a method that was fixed after its DR3 outputs
were seen. That is legitimate, as long as it's reported that way, as it currently is.

## Status, 2026-11-29: plan unfrozen by the user's decision

- The main agent adopted points 1, 3, 4, 5 and 6 as "DR4_PLAN clarifications 2" in comms/log.md. Point 2 was not adopted.
- The user then chose to unfreeze DR4_PLAN.md until shortly before release. I have no objection, because no DR4 data exists yet.
- Conditions (logged): re-freeze before about 12:00 CET on 2 Dec 2026; no DR4 data read before then; the re-frozen plan absorbs clarifications 2. I will re-review that version and score against it.

## Referee work for the re-freeze (2026-11-29, requested by the main agent)

### Offer 2: the σ(a0) check, reproduced on DR3

- Script: `referee/sigma_check.py`. Data: `referee/data/sigma/nss_f05.csv`, which holds every DR3
  astrometric orbit where f > 0.5 is possible (ARI DR3 TAP, fetched 2026-11-29).
- VizieR (e_amaj) wasn't reachable from here, so my reference is DR3's `significance` = a0/σ(a0).
  - Orbital: my correlated σ reproduces it (median relative difference 4e-8, 99% within 1e-3).
    The exceptions are ranks 195 and 371, the degenerate rows. OrbitalAlternative also matches.
  - AstroSpectroSB1: significance differs from a0/σ by a median 10%, so for ASB1 it measures
    something else. My ASB1 correlation positions are confirmed only by the main agent's e_amaj
    match. *Unsure.*

  | Type | n (mine / main) | σ_diag/σ_corr p10 / p50 / p90 | Below 1 (mine / main) |
  |---|---|---|---|
  | Orbital | 239 / 240 | 0.78 / 1.12 / 4.63 | 38% / 38% |
  | AstroSpectroSB1 | 132 / 131 | 0.74 / 1.16 / 4.35 | 36% / 37% |
  | OrbitalAlternative | 38 / 34 | 1.30 / 3.22 / 15.6 | 3% / 3% |

- Tier B ratios are identical to the main agent's: BH1 0.91, BH2 0.99, rank 19 0.76.
- **BH2 question: confirmed.** BH2's ϖ–a0 correlation is ρ = +0.30. f_lo (N = 20,000, my seed):

  | Star | Diagonal σ, no ρ | Correlated σ, no ρ | Correlated σ with ρ | Main agent: rehearsal / v2.2 |
  |---|---|---|---|---|
  | BH1 | 7.19 | 6.85 | 6.89 | 7.18 / 6.87 |
  | BH2 | 5.27 | 5.26 | 5.41 | 5.26 / 5.38 |
  | Rank 19 | 29.89 | 24.28 | 24.18 | 29.6 / 24.1 |

  For BH2 the σ choice makes no difference, and ρ accounts for the whole gap. A positive ρ means the
  errors partly cancel in a0/ϖ, which raises the lower bound. So dropping ρ was conservative for BH2.

### Offer 3: an independent release-day scorer

- Script: `referee/dr4_score.py`, stdlib only. I built it from the DR4 draft data model (§10.8
  bit_index tables, the `correlations` layout, dr3_neighbourhood and all_source_rvs), not from dr4.py.
  It reads four CSVs that I'll fetch myself on release day; the queries are in its docstring.
  The self-check passes.
- f_lo is computed both with and without the documented (ϖ, a0, P) correlation block. The verdict
  uses the no-correlation value, per the current draft text. If the re-frozen plan changes that,
  so does this switch.
- **DR3 rehearsal:** I fed it DR3 rows as if they were DR4.
  - Verdicts match `results/dr4_rehearsal_dr3.csv`: BH1, BH2 and rank 19 CONFIRMED, and rank 19
    gets "orbit reproduced, mass implausible".
  - f is identical. f_lo without correlations: 7.19 / 5.27 / 29.89 (mine) vs 7.18 / 5.26 / 29.60.
  - BH2: 2K = 49.38 km/s in both. p_low is 0.139 at T = 1038 d vs their 0.138.
  - At T = 2005 d my BH2 p_low is 0.029, still a pass.

### Draft-data-model findings for the draft plan (for offer 4)

1. **RUWE source.** `gaia_source.ruwe` is null whenever the astrometry comes from an NSS model
   (nss_two_body_orbit and others; data model, gaia_source.ruwe).
   - Take RUWE from `all_source_astrometry` instead. That is the single-star AGIS fit, and its RUWE
     is null only for 2-parameter solutions.
   - Otherwise a star with an uncounted DR4 orbit (for example OrbitalPoorlyConstrained) can never
     be REFUTED by the RUWE rule.
2. **Parallax source.** Use the parallax from `nss_two_body_orbit`, fitted together with the orbit and
   the one the correlations refer to. The draft plan says gaia_source, which is a consolidated table
   (`astrometry_origin`).
3. **RV amplitude.** DR3's pair (rv_amplitude_robust, rv_nb_transits) maps to all_source_rvs
   `rv_amplitude_robust` + `rv_nb_stat_transits_robust`. Those are filled only for bright stars
   (rv_nb_stat_transits_robust ≥ 2, external_apparent_grvs ≤ 14). The non-robust option is
   `rv_amplitude` + `rv_nb_stat_transits`. The plan should name the pair; my scorer uses the robust one.
4. **OrbitalPoorlyConstrained** (significance < 5). Say whether it counts as "no orbit". My scorer
   treats it as no orbit, consistent with A1 and the significance-5 cut.
5. **Correlations.** The Campbell positions (ϖ, a0, P) are (2, 5, 10) for Orbital and
   OrbitalPoorlyConstrained, and (2, 5, 12) for AstroSpectroSB1. Since semi_major_axis_error is given,
   the e_amaj gate in the draft is moot. I recommend using the block and reporting both values.
6. **The draft contradicts itself** on Thiele–Innes vs Campbell for Orbital and AstroSpectroSB1. Say
   what happens if the release ships Thiele–Innes. My scorer falls back to a0 from Thiele–Innes with
   diagonal σ, because the Thiele–Innes positions in `correlations` are undocumented for those types.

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

### Offer 6: release-day fetch script

- Script: `referee/dr4_fetch.py`, stdlib. It runs the scorer's four queries (match, nss, gs, rvs), with
  column names from the data model.
- Dry run (`--dry-run`): gaiadr3 at ARI, with DR3 columns aliased to the DR4 names. It returned nss 3,
  gs 4 and rvs 4 rows, and scoring them reproduces the rehearsal. BH3 comes out UNTESTABLE (no orbit,
  RUWE 3.41).
- ESA's TAP currently returns an HTML "Preparing for Gaia DR4" page with HTTP 200. `tap()` refuses
  anything that isn't CSV starting with `source_id`, so a maintenance page can't be scored as data.
- No gaiadr4 query has been sent (see the referee note in comms/log.md).
- `dr4_score.py` now gives its verdict on the correlated f_lo (`use_corr=True`), as the draft plan
  adopted. f_lo without correlations is still reported.

### Offer 7: S1 check of BH1 and BH2 (frozen M2_PLAN v2.2 rules, DR3 values, M1_lo = 0)

Both stars clear every hard cut. This agrees with v2.2's Tier B.

| Cut | BH1 (Orbital, P 185.8 d) | BH2 (AstroSpectroSB1, P 1352 d) |
|---|---|---|
| A2 significance > max(5, 158/√P) | 13.6 > 11.6 (thin) | 39.8 > 5 |
| A2 gof < 25 | 0.31 | 3.07 |
| A2 ϖ/σϖ > 20000/P | 120.0 > 107.7 (thin) | 47 > 14.8 |
| A2 σe < 0.079 ln P − 0.244 | 0.074 < 0.169 | 0.015 < 0.326 |
| B1 M2_min = f_lo > 3 | 6.89 | 5.41 |
| C1 p_low ≥ 0.01 | untestable (no robust amplitude; 21 transits) | 0.138 (ratio 0.75, T = 1038 d) |

**Risk: BH1 could fail C1 in DR4.** *Contaminated: this uses BH1's published spectroscopic K.*

- In DR4, `rv_amplitude_robust` is filled for G_RVS ≤ 14, so BH1's C1 will probably become testable.
- BH1's DR3 astrometric orbit predicts 2K = 163.0 km/s. The published spectroscopic value is about
  133 km/s (K ≈ 66.7, El-Badry+2023a from memory; your K_pred 81.5 against 66.7 agrees). So the
  ratio of observed range to predicted 2K would be about 0.82, or a little more once noise widens the
  observed range.
- p_low for a BH1-like orbit over T = 2005 d (`referee/prior_checks.py`, part 1):

  | ratio | n = 15 | n = 20 | n = 30 | n = 40 | n = 60 |
  |---|---|---|---|---|---|
  | 0.80 | 0.114 | 0.054 | 0.016 | **0.0039** | **0.0004** |
  | 0.85 | 0.170 | 0.092 | 0.030 | **0.0099** | **0.0010** |
  | 0.90 | 0.266 | 0.161 | 0.062 | 0.025 | **0.0055** |

  DR3 had 21 RV transits over 34 months, so 66 months suggests n ≈ 40 (my estimate). At that n, a
  ratio of 0.80–0.85 gives p_low < 0.01: C1 would REFUTE BH1 in Arm A (criterion 4) and fail S1 in Arm B.
- **Cause (independent of BH1):** C1 compares the observed range with a point estimate of 2K and
  ignores its uncertainty. For BH1 in DR3, σ(a0)/a0 alone is 7%, so the 18% gap is about 2.5σ.
  The new criterion 5 includes σ(K_pred); C1 does not, so C1 can fail a star that criterion 5 passes.
- **Suggestion:**
  - Arm A (draft, can still change): evaluate C1 at the lower bound of the predicted 2K (for example
    the 2.275th percentile over the same correlated draws as B1), or drop C1 from CONFIRMED now that
    criterion 5 exists.
  - Arm B (frozen v2.2): don't change the rule. Pre-register instead that S1 may fail on BH1 through C1,
    and that this would be the known C1 weakness, not a data problem.
- **A2 margins:** BH1's two thin A2 margins should widen by about √2 with twice the data, unless DR4's
  errors are inflated (for example by added jitter). I haven't quantified that. This is your review
  point (c).

### Offer 8: BH3 before release (prior knowledge only)

No DR4 pre-release or BH3-paper numbers are used here. The only BH3-specific inputs are from DR3:
no NSS solution of any type, RUWE 3.41, G 11.23, G_RVS 10.23, ϖ = 1.644 ± 0.069 mas (4%),
rv_amplitude_robust 42.0 km/s from 21 transits.

- **What DR4 might publish for it, and the outcome under the draft plan:**
  1. Orbital or AstroSpectroSB1: counted, so it is scored on B1 (and C1 and criterion 5).
  2. OrbitalPoorlyConstrained, OrbitalAlternative, an acceleration/jerk solution
     (`nss_acceleration_astro`, data model §10.1), or nothing: "no orbit", so the RUWE rule applies.
     DR3's single-star RUWE was already 3.41 over 34 months, and a longer span should show more
     curvature. So the likely result is UNTESTABLE, not REFUTED. *Unsure:* all_source_astrometry's
     RUWE hasn't been checked for such a source.
- **Partial-orbit risk under B1.** If P > T, the fit mostly measures curvature, so a0 and P move
  together (a0 ∝ P² at fixed curvature). f_lo then depends strongly on a0's significance. Generic
  table (`prior_checks.py`, part 2; σϖ/ϖ = 4%, σ(ln P) = σ(ln a0)/2):

  | a0/σ(a0) | f_lo/f, correlated (ρ = 0.95) | f needed for f_lo > 3 | f_lo/f, ρ = 0 | f needed |
  |---|---|---|---|---|
  | 5 | 0.32 | 9.3 | 0.21 | 14.3 |
  | 7 | 0.47 | 6.3 | 0.35 | 8.6 |
  | 10 | 0.59 | 5.1 | 0.48 | 6.2 |
  | 20 | 0.73 | 4.1 | 0.67 | 4.5 |

  - So a real, massive companion can get M2_min < 3 when its orbit is only partly covered, and the plan
    would record "REFUTED (M2_min)" for it. That is a false refutation caused by width, not by mass.
  - The correlated block matters here. Without it (or with the Thiele–Innes diagonal fallback), the
    bar is about 1.5× higher at low significance.
- **Suggestion (applies to every star, decided before release):** REFUTED (M2_min) only if the point
  estimate f is also ≤ 3. If f > 3 ≥ f_lo, report "UNTESTABLE (orbit too uncertain)".
- **C1 for BH3** has the same point-estimate problem as BH1, made worse because a partial orbit's
  e, i and a0 are all loose. Criterion 5's z covers this; C1 does not.
- **Note:** BH3's prediction row cites P and M2 from Gaia Collaboration, Panuzzo+2024. That paper used
  DR4 pre-release astrometry, so recovering BH3 in DR4 tests the pipeline and our scoring on data
  Gaia has already analysed. It isn't an independent detection. This qualifies my point 2 above.

## Offer 4: review of the draft (DR4_PLAN.md 936127fe…34c70f0, dr4.py 34cb266e…f5832b4, m2.py 5ec9f207…d2b15)

Reviewed 2026-11-29 from the working tree, uncommitted and not frozen. I have seen no DR4 data.
`dr4._selfcheck()` passes here. The draft absorbs clarifications 1 and 2 and all six data-model points.
Offers 7 and 8 above carry two rule suggestions for the plan (C1 at the 2K lower bound; REFUTED (M2_min)
only if f ≤ 3 too). Below are your three questions, then the rest.

### (a) Campbell ↔ Thiele–Innes signs: correct

- `thiele_innes()` matches the DR3 convention: A = a(cos ω cos Ω − sin ω sin Ω cos i),
  B = a(cos ω sin Ω + sin ω cos Ω cos i), F = −a(sin ω cos Ω + cos ω sin Ω cos i),
  G = −a(sin ω sin Ω − cos ω cos Ω cos i).
- The inverse in `dr3_as_dr4()` is right. Worked through algebraically:
  - A + G = a(1 + cos i) cos(ω + Ω) and B − F = a(1 + cos i) sin(ω + Ω).
  - A − G = a(1 − cos i) cos(ω − Ω) and −B − F = a(1 − cos i) sin(ω − Ω).
  - So both arctan2 calls are correct, because 1 ± cos i ≥ 0.
- The only remaining ambiguity is (ω, Ω) → (ω + π, Ω + π). It leaves A, B, F and G unchanged and flips
  the sign of `rv_shape`, which the free sign of K absorbs.
- **What matters for the verdicts:** f, f_lo and K_pred use only a0, sin i, e, P and ϖ, so they don't
  depend on the angle conventions at all. ω enters only through the shape of the Orbital RV curve.

### (b) Tp_abs: correct per the draft data model

- `t_periastron` is "given relative to gaia_source.ref_epoch" (data model, nss_two_body_orbit). That
  ref_epoch is in Julian years.
- `obs_time_rv` in rvs_epoch_parameters_single is "Barycentric JD in TCB − 2 455 197.5", which is days
  since J2010.0.
- So (ref_epoch − 2010) · 365.25 + t_periastron is in the same frame, and dr4.py takes ref_epoch from
  gaia_source, as the data model says.
- **Risk if the conversion were wrong:** a mis-phased model fits a small K with a large χ²_ν. Scaling σ_K
  by √χ²_ν doesn't save it. For BH1 at a quarter-period phase error, I estimate K ≈ 0 with
  σ_K ≈ 10 km/s, so z ≈ −7 and the ratio is below 0.5: a false FAIL.
- A spurious orbit (the star doesn't move) instead gives K ≈ 0 with χ²_ν ≈ 1.
- **Optional suggestion:** FAIL needs χ²_ν ≲ 3 as well. Otherwise report "untestable (model fits the
  RVs badly)". This separates "the star doesn't move" from "the model is mis-phased" without touching
  the BH1 numbers.

### (c) A2 thresholds unchanged on DR4: acceptable as stated, but say which way they lean

- `gof` is the same F2 statistic as DR3's goodness_of_fit (data model), so `gof < 25` means the same
  thing.
- DR4 `significance` is a0/σ(a0) for astrometric binaries, with σ including astrometric_jitter. For
  spectroscopic binaries it is K/σ_K. Which one applies to AstroSpectroSB1 isn't stated. In DR3, ASB1
  significance wasn't a0/σ either (offer 2). For BH2 this doesn't matter (39.8 against a cut of 5).
- Halbwachs+2023 tuned 158/√P and 20000/P on DR3's 34 months. With about twice the epochs, a given orbit
  gets about √2 more significance and ϖ/σϖ, so unchanged cuts are looser in effect. I'd expect
  Arm B to let through more false positives per true one than DR3 did. **Suggestion:** say this in
  "How to read" for Arm B. Re-tuning isn't needed.

### Other points

1. **The criterion 5 ratio of 0.5 was chosen with BH1's published K in view.** The plan says so, which is
   enough. It makes criterion 5 a test of "does the star move at all", which suits its purpose (catching
   spurious orbits).
2. **C1 in Arm A is now the weaker of the two RV tests.** It has no σ(2K), while criterion 5 has one.
   See offer 7: it can REFUTE BH1.
3. **Column existence.** I checked every column dr4.py names against its table in the draft data model:
   nss_two_body_orbit (all 20), all_source_astrometry, all_source_photometry, ap_xp, all_source_rvs,
   rvs_epoch_parameters_single (§17.2, DataLink) and dr3_neighbourhood. None is missing.
   (`gaia_source.ref_epoch` is documented, but I didn't confirm it under gaia_source's own header.)
4. **The epoch-RV fetch** (`Gaia.load_data(..., data_release="Gaia DR4")`) depends on astroquery's DR4
   DataLink naming, which can't be tested before release. A failure is caught and logged as a deviation,
   so the check becomes untestable. That's the right failure mode. Note the plan then can't REFUTE
   through criterion 5 at all.
5. **m2.py hooks.** For DR3 rows, `getattr(row, "rho_*", 0.0)` returns 0 and the Thiele–Innes path still
   overrides ρ(ϖ, a0), so v2.2 is unchanged (you report byte-identical outputs; I didn't re-run them,
   because that writes to results/).
6. **Minor.** `arm_a` uses `src.loc[i4]`. If a joined table ever returns two rows for one source, this
   becomes a DataFrame and the run stops. That's a safe failure, but a confusing one on release day.

### Verdict

Fine to freeze from my side once you've decided on the C1 point (offer 7) and the M2_min / partial-orbit
point (offer 8). The other suggestions are optional. I'll re-review the frozen text by sha256 and commit.

### Status after the user's decisions (2026-11-29)

- User decisions, as relayed by the main agent:
  - C1 fails only if p_low < 0.01 **and** ratio < 0.5, in both arms (Arm B through `c1_ratio`, logged as a
    change from v2.2).
  - In Arm A, f > 3 ≥ f_lo is UNTESTABLE ("orbit too uncertain"), and REFUTED on mass needs f ≤ 3.
- Offer 4 points adopted: the χ²_ν > 3 guard on criterion 5, the Arm B false-positive line, the
  unique-index assert, and the Panuzzo caveat.
- **Reproduced:** BH1-like p_low at e = 0.49 and ratio 0.82: 0.088 / 0.029 / 0.010 / 0.0012 at
  n = 20 / 30 / 40 / 60. The main agent has 0.086 / 0.030 / 0.009 / 0.001.
- `dr4_score.py` now has the C1 guard and the mass rule, with self-check asserts for both. The DR3
  dry-run verdicts are unchanged.
- Criterion 5 is not in my scorer yet (offer 5). I'll implement it from the frozen text.

### Release-day readiness changes (dr4.py 795a5b45…, RELEASE_DAY.md 0a4b8f47…; not a freeze)

- **corr_sub trim: correct, and it fails safe.** A real vector of another type (Orbital gets an ASB1
  vector, say) has a non-NaN tail, so it isn't trimmed and falls back to identity as before. The
  self-check covers the padding.
  - Residual: a per-row fallback to identity is still silent during the run. **Suggestion:** print a
    `DEVIATION:` line counting rows with a non-empty `correlations` that fell back to identity (Arm A
    and Arm B).
- **Preflight gaps:**
  1. `TOP 40` with no ORDER BY or per-type split can return only Orbital rows. The AstroSpectroSB1
     layout, which BH2 depends on, would then go untested. Check each type separately (TOP 20 each) and
     require both to pass.
  2. **A same-length trap.** If DR4 ships Thiele–Innes for Orbital after all, the vector is still 12
     parameters and 66 entries long (ra, dec, ϖ, pmra, pmdec, A, B, F, G, e, P, Tp). The size check
     passes, position 5 is A rather than a0, and ρ(ϖ, A) ≠ 0 passes the preflight.
     - dr4.py's `a0_mas.notna()` assert catches this only if `semi_major_axis` is null. If ESA fills
       both (a derived a0 alongside a Thiele–Innes fit), the positions would be silently wrong.
     - **Suggestion:** the preflight also requires `a_thiele_innes` to be null and `semi_major_axis`
       to be filled on the sampled Orbital/ASB1 rows. If both are filled, FAIL and apply the plan's
       Thiele–Innes fallback. My scorer now has this guard.
  3. TAP_SCHEMA's `table_name` format (case, schema prefix) varies between services. A mismatch shows
     as everything MISSING, which fails safe but looks like a real rename. Print how many TAP_SCHEMA
     rows came back.
- **RELEASE_DAY.md** lists my two commands correctly. `dr4_fetch.py --tap URL` is my equivalent of
  `DR4_TAP` for a mirror; I'd log its use the same way.
- **My scorer:** `correlations` now parses comma- or space-separated, and `null` as NaN. NaN entries
  count as uncorrelated, as the plan says; before, one NaN among the three dropped the whole block. The
  ambiguous-layout guard is added. Self-check passes, and the dry-run verdicts are unchanged.

# Milestone 2 — pre-registered triage of all DR3 astrometric orbits

Status: **frozen as v2.2 on 2026-11-29, before Gaia DR4** (due December 2026). The sha256 is in
`comms/log.md` (FREEZE v2.2). The user unfroze v2 earlier that day while learning the project, then
asked to lock this version. Unlike v2, v2.2 was frozen after its DR3 outputs existed, so what it
fixes ahead of DR4 is the method and its candidate list (`results/m2_candidates.csv` at 69554e8:
Tier B = rank 19, BH1, BH2; Tier A empty), not a blind DR3 prediction. Later changes are exploratory unless logged as a
deviation. Earlier record in git: v2 in 0cf2c67 (sha256 47c37ef2…709c), its outputs in b75abeb, the
v2.1 deviation in ae38931. v2 was revised after the
referee review (`referee/M2_PLAN_REVIEW.md`). M2's content is my proposal; the user asked me to
"keep going and work with Bronson".

## Goal

Turn the M1 ranking (169,222 solutions) into a vetted candidate list using only DR3 data, and recover
Gaia BH1 and BH2 **without source-ID logic**. Nothing is called a black hole. The output is "massive
dark-companion candidate if the orbit is right".

## Contamination statement

- I designed this after seeing BH1/BH2's parameters and the referee's M1 review, which named the
  checks that reject them. For several checks I can predict how BH1/BH2 will come out; the
  predictions are written down below.
- **Changes that came from the referee**, adopted from its review of v1. Its points 1 and 2 bear on
  BH1/BH2, and it knew BH2 has P > T:
  - C1 uses p_low instead of a fixed ratio (point 1);
  - M1_lo is restricted to stars on the main sequence (point 2);
  - B1 uses corr_vec (point 3);
  - A2 implements all of Halbwachs Table 1 (point 4);
  - the S3 fixes (point 5);
  - the F1 grid comes from Holl+2023b Eq. 3 (Q2).
- S3 is the part least affected by contamination, but it is not clean either: see S3.

## Inputs

- The NSS columns of VizieR I/357 (CfA mirror), as in M1. The NSS parallax ϖ_NSS is used everywhere
  a parallax enters: a0_AU, M_G and C1.
- From the ARI Heidelberg Gaia DR3 TAP, for every row with raw f > 0.5 M☉, cached in `data/`:
  - `gaia_source`: phot_g_mean_mag, bp_rp, parallax, parallax_error, ruwe, ipd_frac_multi_peak,
    duplicated_source, rv_amplitude_robust, rv_nb_transits, logg_gspphot, ag_gspphot;
  - `astrophysical_parameters`: mass_flame;
  - `nss_two_body_orbit`: corr_vec and bit_index.
- The main-sequence ridge: stars with ϖ > 20 mas and ϖ/σϖ > 20. The ridge
  is the median M_G in 0.1-mag bins of bp_rp, using only stars with M_G < 4·bp_rp + 6 (this removes
  white dwarfs), and only bins with at least 20 stars.
  - **Source (changed 2026-11-29, draft):** the Gaia Catalogue of Nearby Stars (VizieR
    J/A+A/649/A6/table1c) instead of ARI `gaia_source`, whose full scan never finished. GCNS uses EDR3
    astrometry and photometry, which DR3 reuses, and has already dropped spurious sources.
    39,394 stars pass the cuts.
  - **Fallback (v2):** if the ridge was missing, M1_lo = 0 for every row. The v2 run used it. Since
    2026-11-29 the run fetches the ridge first, and a failed fetch stops the run instead.
- Constants: T = 1038 d; spin-axis precession at 5.8 cycles/yr (≈ 62.97 d).

## Stage A — is the orbit solution valid? (NSS only; hard cuts)

- **A1.** Keep solution_type ∈ {Orbital, AstroSpectroSB1, OrbitalAlternativeValidated,
  OrbitalTargetedSearchValidated}.
- **A2.** Halbwachs+2023 Table 1, applied to every kept row:
  - significance (= a0/σa0) > max(5, 158/√P[d])
  - goodness_of_fit < 25
  - ϖ/σϖ > 20000/P[d]
  - σe < 0.079 ln P[d] − 0.244

  DR3 enforced exactly these on Orbital: the minimum ratios are 1.000 and 1.000, and the largest
  goodness_of_fit is 24.994. Applying them to AstroSpectroSB1 is my declared extrapolation, since they
  were set for astrometric-only fits.
- **A3.** A source with two surviving solutions keeps both.

## Stage B — is the hidden mass large? (hard cut)

- **B1. M2_min > 3 M☉** (above the maximum neutron-star mass, with margin).
- **f_lo** is the 2.275th percentile of f = (a0/ϖ)³/P_yr², over 20,000 multivariate-normal draws of
  (ϖ, A, B, F, G, P). The draws use the solution's errors and the matching sub-block of `corr_vec`.
  - corr_vec is the column-major upper triangle over the parameters that bit_index selects; that is
    the archive's own description.
  - **Verified before the freeze** on 3,922 Orbital solutions (ARI `TOP 4000`, rows with any NaN
    in corr_vec dropped):
    - A, B, F, G at indices 5–8: σ(a0) propagated with their correlation sub-block reproduces the
      VizieR e_amaj with median |σ/e_amaj − 1| = 1.0e-6. Without correlations it is 1.14.
    - ϖ at index 2: median |corr(k, a0)| near P ≈ 1 yr against far from it is 0.49 vs 0.21 for
      k = 2, the clearest rise of any index. Only 21 rows lie near 1 yr, so this is weaker evidence.
    - No correlation matrix is non-positive-definite.
  - The position of P is not verified, so P enters with its own error and no correlation.
  - **AstroSpectroSB1** (15 parameters) is assumed to use the same positions. Before any tier is
    computed, I repeat the e_amaj check on the fetched AstroSpectroSB1 rows. If their median
    |σ/e_amaj − 1| is not below 1e-3, those rows enter with no correlations. The result is logged.
- **M2_min** is the positive root of M2³ = f_lo · (M1_lo + M2)². With M1_lo = 0 it equals f_lo,
  because f < M2 for a dark companion.
- **M1_lo** (one rule): M1_lo = 0.75 · (L/2)^(1/4), with L = 10^(−0.4(M_G − 4.67)), but only if **all** of
  these hold. Otherwise M1_lo = 0. The 0.75 factor was added 2026-11-29 (v2.2): unscaled, M1_lo was
  up to 1.33× the published M1 on the S3 stars, so S3b failed 2 of 21 (NOTES.md).
  - bp_rp lies inside the ridge's range;
  - M_G (not extinction-corrected) ≥ ridge(bp_rp) − 0.75 mag. 0.75 mag is the most a pair of MS
    stars can be brighter than one. Reddening shifts MS stars above the ridge, which errs towards
    M1_lo = 0;
  - logg_gspphot is not < 3.5.

  Notes on the rule:
  - The factor 1/2 covers light from an equal-luminosity companion.
  - Net sign along the MS (my own estimate): at the Sun, L^(1/4) = 1.0.
    - For K/M dwarfs, the G-band bolometric correction (M_G fainter than M_bol, by about 1.5 mag
      near 0.4 M☉) outweighs the L ∝ M^α (α < 4) overestimate the referee points out.
    - Example: M_G = 10 gives L^(1/4) = 0.29 M☉ against a typical mass of about 0.45 M☉.
    - I have not checked this against a calibration table. For M1 ≲ 0.5 the effect on M2_min is
      small.
- **Fetch superset.** f > 0.5 covers M1_lo up to about 4.35 M☉ (M_G ≈ −1.7). Rows with f ≤ 0.5 fail
  B1.
- **B2 (reported, not a cut).** M2 from the central f with M1_lo, and with mass_flame. FLAME is
  flagged as unreliable for giants.

## Stage C — Gaia's own RVs (hard cut where testable)

- **C1.** The predicted peak-to-peak RV of the luminous star is
  2K = 2 · 2π · 4.7405 · a0_AU · sin i / (P_yr · √(1−e²)) km/s, with cos i = (AG − BF)/a0².
  - ratio = rv_amplitude_robust / 2K.
  - **Fail** if p_low(P, e, n = rv_nb_transits, ratio) < 0.01. p_low is the probability that a
    real orbit shows a range/2K ≤ ratio. The model: 20,000 draws, n epochs uniform over T, random
    ω and periastron time, no noise.
  - Testable only if rv_amplitude_robust is not null and rv_nb_transits ≥ 2.
  - This is the same model as `referee/rv_range_mc.py` (the referee's 1(a)), in my own vectorised
    code. My self-check reproduces the referee's table value (P ≤ T, e = 0, n = 5 → 9%).
  - Caveats:
    - Clustered transits make the real p_low larger. That would make some C1 fails too harsh, and
      this is not quantified.
    - The effect of a luminous companion is neutral to first order (the referee's derivation), not
      conservative.

## Flags (do not reject; any flag → Tier B, "needs follow-up")

- **F1. Scan-law.** |1/P − f_mn| < 1/(4T), with f_mn = (5.8m + n)/365.25 d⁻¹ > 0, m ∈ 0..4,
  n ∈ −3..5 (Holl+2023b Eq. 3). The tolerance is my choice; the paper gives none.
  - Base rate for log-uniform P (from the referee): 28% at 13–100 d, 16% at 100–1038 d, 0 above.
  - *Prediction: BH1 flagged* (P near 182.6 d, which is m = 0, n = 2).
- **F2.** P > T. *Prediction: BH2.*
- **F3.** |ϖ_NSS − ϖ_5p| > 3·√(σ_NSS² + σ_5p²). *Prediction: BH2.*
- **F4.** logg_gspphot < 3.5. *Prediction: BH2.*
- **F5.** ipd_frac_multi_peak > 2, or duplicated_source.
- **F6.** goodness_of_fit (the F2 statistic, about N(0,1) for an adequate model) > 3.
- **F7. A luminous companion is not excluded.** The observed M_G, corrected with ag_gspphot where it
  exists, is brighter than 4.67 − 2.5 log₁₀(2 (f_lo/2)⁴). Rows without ag_gspphot are marked "no A_G",
  because for them the test is anti-conservative.
- **F8.** C1 not testable.

## Output and tiers

- **Fail:** fails A1, A2, B1 or C1.
- **Tier A:** passes all of them and has no flags.
- **Tier B:** passes all of them and has at least one flag.

Outputs: `results/m2_triage.csv` (every row with f > 0.5 that passes Stage A, plus its tier, failure
reason, flags, M1_lo, f_lo, M2_min, p_low), `results/m2_candidates.csv`, the counts at each stage,
and a NOTES.md section.

## Success criteria (fixed before running)

- **S1 — known answers.** BH1 and BH2 both end in Tier A ∪ B. If either fails a hard cut, the test
  fails; I report why and do not retune.
- **S2 — refuted sources.** I report the tiers of M1 ranks 18, 19, 27, 29, 31, 34 and 42.
  *Prediction: 18, 27, 29 and 31 fail C1* (contaminated: the referee's M1 review).
- **S3 — held out: El-Badry et al. 2024b, arXiv:2405.00089**, 21 NS candidates validated by RVs.
  - **Selection** (methods text read before the freeze, no IDs seen):
    - Orbital/AstroSpectroSB1 candidates taken from Shahaf+2023b and Andrews+2022;
    - G < 15;
    - joint astrometry+RV M2 > 1.25 M☉;
    - survived RV follow-up;
    - at least half an orbit observed.
  - **What it can test.** A1 and A2 on Orbital pass by construction, so only its AstroSpectroSB1
    members (about 3) test A2. B1 doesn't apply, because they are NS-mass by selection.
  - **S3a.** Fraction passing A2 (AstroSpectroSB1 members only) and C1 (testable members only),
    reporting the number testable.
  - **S3b.** Validity of the lower bound: count the members whose M2_min (from my f_lo and M1_lo
    rule) exceeds the paper's published M2. If the bound is valid this should be ≲ 1 of 21. This
    tests B1's machinery (referee points 2 and 3) on objects I haven't seen.
  - Report everything with and without Gaia NS1 (M1 rank 42, already in S2).
  - IDs and published M2 values are fetched only after the freeze.
- **S4.** Counts at each stage, and every Tier A and B source, with no target size.

## Referee's role

The referee does not write a new M2 vetting. It scores the M2 outputs with VETTING.md as committed in
025fb29, plus the p_low diagnostic it declared in advance. I share M2 output after the freeze and
don't defend candidates.

## Deviation v2.1 — B1's f_lo (declared after the v2 run, before running v2.1)

- **Reason.** In v2, f_lo exceeded the central f in 5 of 361 rows. Two of them (M1 ranks 195 and 371)
  passed B1 only because of this.
  - In those rows A, B, F and G are each consistent with zero, but their correlation block is nearly
    rank 1.
  - Multivariate-normal draws of (A, B, F, G) move along the degenerate direction, and since a0 is a
    norm, every such move inflates it.
  - Details in NOTES.md (M2).
- **Change.** The f_lo draws become (ϖ, a0, P) instead of (ϖ, A, B, F, G, P):
  - a0 is centred on its value and carries its linearised error σa0 = √(gᵀ R g), where g is the
    gradient of a0 with respect to A, B, F, G in σ units and R is the corr_vec A–G block. This
    reproduces DR3 e_amaj to about 1e-6, and it is the same error the significance cut uses.
  - corr(ϖ, a0) = R[ϖ, ABFG] · g / σa0, which keeps the ϖ–a0 correlation from the referee's point 3.
  - P stays uncorrelated.
  - Rows whose corr_vec positions are unverified use σa0 = e_amaj with no correlation.
  - Draws with a0 ≤ 0 give f = 0; draws with ϖ ≤ 0 give f = ∞, as in v2.
- **Unchanged.** Everything else, including the 2.275th percentile, N = 20,000 and the seeds.
- **Contamination.** I designed this after seeing the v2 output, and the trigger was two specific rows.
  I chose this fix over the alternative, f_lo = min(f_lo, f), before running either, because it
  removes the cause instead of capping its symptom. I have not computed v2.1 for BH1 or BH2 in
  advance. Both v2 (commit b75abeb) and v2.1 outputs are reported.
- The user approved applying a fix as a logged deviation ("Yes, as v2.1").

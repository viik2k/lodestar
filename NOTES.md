# Milestone 1 — known-answer test on Gaia DR3 astrometric orbits

Run: `uv run python -m gaia_dark.m1` (code: `src/gaia_dark/m1.py`). Downloads are cached in
`data/` and never re-fetched; delete a file to force a refresh.

## Result

| | source_id | rank / 169,222 | f (M☉) | a0 (mas) | P (d) | ϖ (mas) | DR3 solution |
|---|---|---|---|---|---|---|---|
| Gaia BH1 | 4373465352415301632 | **26** | 11.1 ± 2.5 | 2.98 | 185.8 | 2.10 | Orbital |
| Gaia BH2 | 5870569352746779008 | **28** | 6.7 ± 0.8 | 3.88 | 1352.3 | 0.86 | AstroSpectroSB1 |

Both are in the top 0.02%. Everything above them looks like a bad fit (see below).
The ± values are first-order errors that ignore correlations (column `f_frac_err`).

Consistency check against the published dynamical masses (f = M2³/(M1+M2)² for a dark companion):
- BH1: M2 = 9.62, M1 = 0.93 (El-Badry et al. 2023a, arXiv:2209.06833 abstract) → f = 8.0. DR3 gives 11.1 ± 2.5,
  1.3σ high.
- BH2: M2 = 8.9, M1 ≈ 1 (arXiv:2302.07880 abstract) → f ≈ 7.2. DR3 gives 6.7 ± 0.8, consistent.

Outputs: `results/ranked.csv` (all 169,222 solutions), `results/top50.csv` (adds G, BP−RP, M_G and
5-parameter RUWE from I/355), `plots/logf_hist.png`.

## Where the BH2 source_id came from

El-Badry et al. 2023, "A red giant orbiting a black hole", arXiv:2302.07880v2, Section 2 "Discovery"
(full text: https://arxiv.org/html/2302.07880v2):

> "...was published in Gaia DR3 (Gaia Collaboration et al., 2022a) with source id 5870569352746779008."

The abstract does not give the ID. The paper contains two other DR3 IDs: 5909513401713377280 (a GALAH
spectral comparison star) and 6328149636482597888 (a candidate they say has convincing RVs but a halo
giant). The last one ranks #42 here (f = 1.18 M☉, Orbital, P = 736 d).

## What I did

1. **Table choice.** VizieR I/357 has no single `nss_two_body_orbit` table. It is split into 12
   sub-tables by `nss_solution_type`. Six of them carry Thiele-Innes A, B, F, G plus parallax, and I took
   all six:
   `tbooc` Orbital (134,598), `tboasb1c` AstroSpectroSB1 (33,467), `tbooac` OrbitalAlternative (619),
   `tbooavc` OrbitalAlternativeValidated (10), `tbootsc` OrbitalTargetedSearch (345),
   `tbootsvc` OrbitalTargetedSearchValidated (188). Total: 169,227 rows.
   The other six (SB1, SB2, eclipsing, and so on) have no Thiele-Innes elements. BH1 sits in `tbooc` and
   BH2 in `tboasb1c`, so no single table would have contained both.
2. **Cuts:** `parallax > 0` and `parallax / parallax_error > 5`. They use the parallax and error from
   the NSS solution itself, not from gaia_source, because a0 and ϖ come out of the same fit.
   169,227 → 169,222.
3. **Computation:** a0 from Thiele-Innes using the formula as given, then a0_AU = a0/ϖ,
   P_yr = P_d/365.25 and f = a0_AU³/P_yr². The formula is checked two ways: a synthetic Campbell orbit
   round-trip (`_selfcheck`), and agreement with VizieR's own Campbell `amaj` column (max relative
   difference 1e-13 over all rows).
4. **Ranking:** sorted by f descending, with no other filtering.

## Assumptions

- **Data source.** CDS Strasbourg served "Page unavailable" (TAP and VizieR), so everything comes from
  the CfA VizieR mirror (`vizier.cfa.harvard.edu`), which hosts the same catalogues.
- **Duplicate sources.** 98 sources have two solutions: AstroSpectroSB1 plus a targeted-search one. I
  kept both rows because they are different fits. None of them falls in the top 30.
- **Physics of f.** f is a lower bound on the companion mass only if the companion is dark. A luminous
  companion shrinks the photocentre orbit and lowers f, so luminous companions cannot produce a high f.
  A high f therefore means either a massive dark companion or a wrong orbit.
- **Absolute magnitudes.** M_G has no extinction correction.

## What ranks above BH1/BH2, and what I think it is

**Ranks 1–17 and 20–25 (23 sources): spurious OrbitalAlternative fits.**
- They give f = 28 to 37,000 M☉ with P = 6–91 d. Thousands of solar masses is not a stellar-mass
  object.
- The luminous stars are faint (G = 13.4–18.3) main-sequence-like dwarfs (M_G ≈ 3–9).
- The periods cluster at about 7.6–7.9, 15.7–15.9 and 31.3–31.6 d, which are close to the 63.1-d Gaia
  scan-axis precession period divided by 8, 4 and 2. That looks like scanning-law aliasing.
  There are further groups near 16.4, 20, 25 and 54 d.
- The 5-parameter RUWE is only 1.4–2.2. That is low for a real photocentre wobble of several mas: BH1 and
  BH2, with similar a0, have RUWE 7.6 and 9.2. They are brighter, so this argument is suggestive, not
  conclusive.
- OrbitalAlternative is the low-S/N model ("mainly for low S/N systems" in the VizieR description). It is
  0.4% of the sample (615 rows) but 23 of the top 25. Only 10 such solutions were "Validated".

**Rank 18 — 3640889032890567040 (Orbital): spurious or misfit orbit.**
- a0 = 98 mas at ϖ = 9.7 mas (104 pc), with P = 1076 d (about the 1038-d DR3 baseline) and e = 0.95.
- goodness_of_fit = 10.3 (poor) and RUWE = 30.
- The star is a bright (G = 9.2) solar-type dwarf (M_G = 4.1), so a ≥121 M☉ dark companion is not
  credible.
- Most likely a wide or visual binary with P ≫ baseline, forced into a period ≈ baseline,
  near-parabolic orbit.
- Referee: already ruled out in El-Badry+2023a App. E (low rv_amplitude_robust, implausible
  mass).

**Rank 19 — 4467000291193143808 (Orbital): unconstrained.**
- P = 1648 d is 1.6× the baseline, e = 0.88, and a0 significance is only 6.4 (the cut is at 5).
- The first-order error on f is 81% and goodness_of_fit is 4.9.
- The orbit is not pinned down, so f is not meaningful.
- Referee: El-Badry+2023a App. E calls it not credible.

**Rank 27 (between BH1 and BH2) — 6281177228434199296 (Orbital): unresolved, with red flags.**
- f = 10.2 ± 1.3 M☉ with P = 154 d, e = 0.18 and a0 = 5.2 mas at 234 pc.
- The star is G = 11.3, M_G = 4.4, BP−RP = 0.91, so a roughly solar-type star.
- Red flags: goodness_of_fit = 8.0 (BH1: 0.3) and NAL = 206, about half the median of 446
  observations.
- The astrometry alone does not settle it. The likeliest reading is a perturbed or spurious fit, and it
  would need RVs to say more. I am not classifying it.
- Referee: refuted by RV follow-up (El-Badry+2023a App. E; Shahaf+2023 Table 2). Gaia's own RV amplitude
  also fails its check 1g.

Purely descriptive, not a cut: among the 168,064 Orbital and AstroSpectroSB1 solutions alone, BH1 is 3rd
and BH2 is 5th.

## Referee review (2026-11-28)

A separate referee session (Bronson, `gaia-dark-72`) committed a blind checklist first
(`referee/VETTING.md`, commit 025fb29) and then scored `results/top50.csv`. Full report:
`referee/REVIEW.md`; script: `referee/score.py`. The published verdicts below are the referee's
citations; I have not checked them against the papers.

- **Reproduction.** It fetched the orbits independently (ARI Heidelberg Gaia TAP). P, ϖ, a0 and f match
  `top50.csv` to better than 1e-6 on all 50 rows.
- **Verdict.** 2 pass (BH1, BH2), 0 unsure, 48 fail. On the checklist alone, without published
  verdicts, all 50 fail.
- **The known-answer test fails for the checklist itself.** It rejects both confirmed black holes:
  - BH1: P = 185.8 d is 1.7% from the 182.6-d scan-law period, and its f does not survive ×3-inflated
    errors.
  - BH2: P > 1000 d, the primary is a giant, and the NSS and gaia_source parallaxes differ by 22%.

  The referee did not retune it. Its reading: a hard FAIL is strong evidence against a source; a fail
  on FLAGs only means "DR3 alone can't clear it". Milestone 2 vetting needs to recover BH1 and BH2 blind.
- **Ranks 1–17 and 20–25.** 22 of the 23 OrbitalAlternative rows are within 0.8% of a scan-law period
  (Holl+2023b Eq. 3). The exception is rank 11, at 6.3 d. All 23 fail the Halbwachs post-processing
  filters.
- **Already refuted in the literature:** ranks 18, 19, 27, 29, 31, 34 and 42. The checklist fails all
  seven without using those verdicts. Ranks 18, 27, 29 and 31 fail on Gaia's RV amplitude
  (`rv_amplitude_robust`).
- **Fail on FLAGs only** (the referee's RV follow-up shortlist, if one is wanted): ranks 33, 37, 39, 40,
  41, 45, 48, 49 and 50.
  - Five of these have giant or subgiant primaries whose M2 rests on FLAME M1. FLAME gives BH2
    2.60 M☉ against 1.07 ± 0.19 M☉ measured, so these M2 values are probably too high.
- **Rank 36** fails the RV-amplitude check only just (ratio 0.48 against a 0.5 cut). The referee calls it
  "fail, borderline".

## What surprised me

- **The parallax cut does almost nothing.** It removed 5 of 169,227 rows (4 OrbitalAlternative,
  1 AstroSpectroSB1). DR3 already applied ϖ/σϖ > 20000/P to Orbital solutions: min(ϖ/σϖ · P/20000) is
  exactly 1.000 over that table. With P ≲ 4000 d, that makes ϖ/σϖ > 5 automatic.
- **The top of the list is almost entirely OrbitalAlternative.** Ranking by f alone is dominated by bad
  low-S/N fits, not by the physics.
- **BH1 and BH2 are the "wrong" way round.** I had expected BH1 to carry the combined astrometric+RV
  solution. In the data BH1 is astrometry-only (Orbital) and BH2 is AstroSpectroSB1.
- **BH1's DR3 f is 1.3σ above the dynamical value.** A single DR3 solution can overshoot by about 40%.
- **The distribution is clean.** It peaks at f ≈ 0.05 M☉, and the main body ends near f ≈ 2 M☉. Above
  that there is a sparse tail of 33 sources, and that tail is where BH1 and BH2 sit.

---

# Milestone 2: pre-registered triage (`M2_PLAN.md` v2, frozen in 0cf2c67)

Run with `uv run python -m gaia_dark.m2`. Seeds: f_lo draws use rng seed 2; p_low uses seed 1 with
N = 20,000. Outputs are `results/m2_triage.csv`, `results/m2_candidates.csv` and `results/m2_s3.csv`.

**Fallback used.** The 50-pc main-sequence ridge fetch never completed. The ARI full scan was stopped
after about 31 minutes, and an earlier attempt died at about 7 minutes. As declared in the plan,
M1_lo = 0 for every row, so M2_min = f_lo. This is conservative for B1, but it makes S3b
uninformative (see below).

## Counts (S4)

| Stage | Fail | Remaining |
|---|---|---|
| start | | 169,222 |
| A1 solution type | 960 | 168,262 |
| A2 Halbwachs Table 1 | 2,719 | 165,543 |
| B1 M2_min > 3 M☉ | 165,536 | 7 |
| C1 Gaia RV range (p_low < 0.01) | 2 | **5** |

That leaves Tier A = 0 and Tier B = 5.

| M1 rank | source_id | Flags | f | f_lo = M2_min | What I think it is |
|---|---|---|---|---|---|
| 19 | 4467000291193143808 | F2 P>T, F6 gof, F8 no RV | 111.8 | 26.6 | Spurious. f ≈ 112 M☉ is not physical for this kind of system, the orbit is longer than the baseline and the fit is poor. No hard cut can test it because Gaia gives no RV amplitude for it. The referee's M1 review already refuted it (S2). |
| 26 | 4373465352415301632 (BH1) | F1 scan-law, F8 no RV | 11.1 | 7.5 | Known answer. |
| 28 | 5870569352746779008 (BH2) | F2 P>T, F4 giant, F6 gof | 6.7 | 5.4 | Known answer. |
| 195 | 6746230029478469632 | F4 giant, F6 gof | 0.63 | 10.2 | **An artefact of my f_lo method** (below). |
| 371 | 3153895060707668608 | F3 plx, F6 gof, F7 lum. | 0.52 | 3.1 | **An artefact of my f_lo method** (below). |

## Method failure: f_lo larger than f

- In 5 of the 361 rows that got an f_lo, f_lo is larger than the central f. Two of them, ranks 195 and
  371, pass B1 only because of this.
- **Why it happens:**
  - In these solutions each Thiele–Innes constant is consistent with zero (|A|/σA ≈ 0), but the four
    are almost perfectly correlated: the eigenvalues of their correlation block are ≈ (0, 0, 0, 4).
  - The linear error on a0 (e_amaj) is therefore small, so they pass the significance cut. But
    multivariate-normal draws move far along the degenerate direction, and because a0 is a norm, every
    such move inflates it.
  - Median drawn a0 is 61 mas against a central 1.1 mas for rank 195, and 56 against 1.6 for rank 371.
    For BH1 the draws behave (3.02 against 2.98).
- Under the frozen plan these two rows stay Tier B. I am reporting them as method artefacts, not as
  candidates.
- **A fix would be a post-hoc deviation.** One option is linear (delta-method) propagation; another is
  f_lo = min(f_lo, f). Either one fails both rows at B1, since f is 0.63 and 0.52, below 3, which would
  leave Tier B = {19, BH1, BH2}. I have not applied either: it is the user's and the referee's call.

## S1: known answers (pass)

- BH1 and BH2 both land in Tier B.
- **Predictions:**
  - BH1 was predicted to get F1. It did.
  - BH2 was predicted to get F2, F3 and F4. It got F2 and F4 (plus F6), but **not F3**, so that
    prediction was wrong.

## S2: refuted sources

| Rank | Result | Predicted |
|---|---|---|
| 18 | fail C1, p_low = 0.0084 | C1 ✓, but **borderline**: within ±0.002 of 0.01, so it could flip with the seed (referee residual 1) |
| 19 | **Tier B** (survives) | not predicted to fail |
| 27 | fail C1, p_low = 0.0000 | C1 ✓ |
| 29 | fail A2 | C1 ✗ (fails earlier, for a different reason) |
| 31 | fail B1, f_lo = 2.45 | C1 ✗ (fails earlier) |
| 34 | fail B1 | n/a |
| 42 (Gaia NS1) | fail B1, f_lo = 1.03 | n/a. Correctly kept out: neutron-star mass |

## S3: El-Badry+2024b neutron-star candidates (held out; 21 objects, 20 without NS1)

- **S3a:**
  - A2 passes 3/3 AstroSpectroSB1 members.
  - C1 passes 3/3 testable members. Only those 3 have a Gaia RV amplitude, and their p_low values are
    0.85, 1.0 and 1.0.
- **S3b:** M2_min is above the published M2 in 0 of 21 (0 of 20 without NS1).
  - With the fallback M1_lo = 0, though, this only checks that f_lo ≤ M2. It does not test the M1_lo
    rule, which is what S3b was for.
  - On the useful side, f_lo did not inflate on any of the 21: every f_lo is below its f.
- **Referee residual 4:** this sample was drawn from Shahaf+2023b and Andrews+2022. Shahaf's method
  assumes a main-sequence luminous star, so even with the ridge S3b would not test the off-MS leak.

## Limitations the referee asked me to state

1. **MC noise in p_low.** The standard error is about 0.0007 near 0.01. Rank 18 is the only C1
   decision inside the ±0.002 band.
2. **C1 treats the predicted 2K as exact.** Errors in a0/ϖ and sin i are not propagated.
3. **B1 leaves P uncorrelated.** The P–a0 correlation is probably strongest at P ≳ T, which is BH2's
   regime, and its sign is unknown.
4. **S3b scope**, as above.

## What surprised me (M2)

- **B1 does almost all the work:** 165,536 of 165,543 rows fail it. Without M1_lo, only 7 rows have a
  2σ lower bound on f above 3 M☉.
- **My error sampling invents mass for degenerate fits.** Near-rank-1 correlation blocks are rare, but
  they are exactly where Monte Carlo sampling of the Thiele–Innes constants misbehaves.
- **Only 3 of the 21 El-Badry objects have a Gaia RV amplitude.** C1 can rarely be applied at G ≈ 13–14.

---

# Milestone 2, v2.1 with the main-sequence ridge (2026-11-29, plan unfrozen)

## Redownload check

All inputs were downloaded again from scratch (the old copies are in `data/old-2026-11-29/`, with
checksums).
- **Inputs:** every file is byte-identical to the old copy: the six VizieR I/357 tables, I/355 top 50,
  and the ARI M2 and S3 inputs.
- **Results:** M1 (`ranked.csv`, `top50.csv`) and the v2 M2 outputs (b75abeb) came out byte-identical.

## What changed

1. **v2.1 f_lo** (declared in M2_PLAN.md before running): draws over (ϖ, a0, P), with a0's
   linearised error. Now f_lo > f in 0 of 361 rows (v2: 5). The median f_lo/f is 0.60 (v2: 0.65).
2. **Ridge:** taken from the Gaia Catalogue of Nearby Stars on VizieR (39,394 stars within 50 pc),
   because the ARI full scan never finished. M1_lo is no longer 0 for main-sequence stars.

## Counts

| Stage | v2 (fallback) | v2.1 (fallback) | v2.1 + ridge |
|---|---|---|---|
| fail A1 | 960 | 960 | 960 |
| fail A2 | 2,719 | 2,719 | 2,719 |
| fail B1 | 165,536 | 165,538 | 165,537 |
| fail C1 | 2 | 2 | 3 |
| **Tier B** | 5 | **3** | **3** |

Tier A = 0 in all three runs. Tier B in both v2.1 runs is rank 19, BH1 and BH2.
- **Ranks 195 and 371**, the v2 sampling artefacts, now fail B1: f_lo is 0.44 and 0.37 against
  M2_cut = 3.
- **Rank 19** is still Tier B: f_lo = 24 M☉ and no Gaia RV amplitude. It is refuted in the literature,
  and DR3 alone can't remove it.
- **BH1 and BH2** get M1_lo = 0 even with the ridge. BH2 is a giant. BH1 misses the main-sequence
  test by 0.01 mag: M_G = 5.378 against the limit of 5.39 (ridge 6.14 at bp_rp = 1.17, minus 0.75).
  Its A_G ≈ 0.56 reddening pushes it that way, as the plan expected. Their M2_min = f_lo: 6.9 and
  5.4 M☉. 65 of the 361 rows with an f_lo get M1_lo > 0.
- **S2:** rank 31 now fails C1 instead of B1. The ridge lifts its M2_min to 3.23, and its RV range then
  rejects it (p_low = 0). That matches the prediction (18, 27, 29 and 31 fail C1) except for 29,
  which fails A2.

## S3b with the ridge: M1_lo is not a safe lower bound for every star

- 17 of the 21 El-Badry+2024b stars are on the main sequence and get M1_lo > 0.
- Compared with the published M1:
  - M1_lo/M1_pub has a median of 0.80 (0.68 to 1.33), so it is usually below the true mass, as intended.
  - It is above the true mass for 3 of 17.
- **2 of 21 violate the bound** (M2_min > published M2), where the plan predicted ≲ 1:
  - J1739+4502: M2_min 1.425 vs 1.38 ± 0.04 (1.1σ). M1_lo = 1.04 vs 0.78 published.
  - J0152−2049: M2_min 1.292 vs 1.291 ± 0.024 (0σ). M1_lo = 0.98 vs 0.78 published.
- Both violations are stars of 0.78 M☉ (published) that M1_lo puts at about 1 M☉. The rule's
  bolometric-correction argument (M2_PLAN.md B1) holds on average but not star by star.
- This doesn't change Tier B, since all three survivors have M1_lo = 0. It matters near the 3 M☉
  cut: M1_lo is what lifted rank 31 over it.
- **Possible fixes (not applied):** scale M1_lo down (×0.75 would clear all 17), or set
  M1_lo = 0 below some mass.

## M1_lo scaled by 0.75 (v2.2, 2026-11-29, user's choice)

- M1_lo = 0.75 · (L/2)^(1/4). The largest unscaled M1_lo/M1_pub on S3 was 1.33, and 0.75 · 1.33 < 1.
- **S3b:** 0 of 21 violations (was 2). The closest is now J0152−2049, at M2_min 1.134 against 1.291.
  This is a fit to the S3 stars, so S3b no longer tests the rule independently.
- **Tier B unchanged:** rank 19, BH1, BH2. None of the 361 rows with an f_lo changes tier or fail
  reason. Rank 31 still fails C1, with M2_min 3.06 (was 3.23), only just above the 3 M☉ cut.
- `results/m2_candidates.csv` is byte-identical. `m2_triage.csv` and `m2_s3.csv` change only in
  m1_lo and M2.

## Ridge cross-check against Mamajek's dwarf sequence (2026-11-29, after the v2.2 freeze)

- The ARI full scan timed out again (50 min, no rows). Instead I compared the GCNS ridge with
  Mamajek's mean dwarf sequence (EEM_dwarf_UBVIJHK_colors_Teff.txt, version 2022.04.16; Bp-Rp, M_G,
  Msun columns). This is a check only. Nothing in the frozen v2.2 changed.
- **Agreement:** ridge − Mamajek M_G over 58 spectral types has a median of −0.03 mag. From F5 to M7 it
  is within ±0.2 mag, well inside the 0.75-mag on-MS margin.
- **Edges disagree:** A stars (bp_rp < 0.3; the ridge is 0.3 to 0.4 mag brighter) and M9 or later
  (bp_rp > 4.7; 1.2 mag brighter). These are sparse bins in a 50-pc sample.
- **Effect on M2:** with Mamajek's locus in place of the ridge, 3 of the 361 rows flip on_ms, and none
  changes tier.
  - BH1 becomes on-MS. M1_lo = 0.54 raises its M2_min, so it still passes B1.
  - Ranks 313 and 386 fail B1 either way, with M2_min ≈ 1.0 or lower.
  - Not checked for S3, because m2_s3.csv has no M_G or bp_rp.
- **M1_lo against Mamajek's masses:** the v2.2 rule applied to the mean sequence gives M1_lo/Msun with a
  median of 0.62 and a maximum of 0.72 (at M6.5V). So it stays below the tabulated mass for every
  type. This supports the 0.75 factor independently of S3, which was used to choose it. The S3
  overshoots came from star-by-star scatter around the mean, not from the mean sequence.

# DR4 script and its DR3 rehearsal (2026-11-29, before DR4)

- `src/gaia_dark/dr4.py` implements DR4_PLAN.md. Release day: `uv run python -m gaia_dark.dr4`.
  Rehearsal: `... dr4 dr3`, with DR3 standing in for DR4.
- **Unverified:** the DR4 schema (`gaiadr4`) and column names are DR3's by analogy. ESA's draft data
  model (a PDF inside a zip) was not read. A missing column stops the run, so check names on release
  day. Renaming columns is not a deviation.
- **Rehearsal result** (`results/dr4_rehearsal_dr3.csv`), all as expected:
  - BH1, BH2 and rank 19 come out CONFIRMED. On DR3 data the period test is trivial, so the rehearsal
    checks the code, not the stars.
  - BH3 is UNTESTABLE: no DR3 orbit, and RUWE 3.4.
  - The archive route reproduces M2's f, P, predicted 2K and p_low exactly.
- **f_lo without correlations** (the plan's rule when no a0 error is available to check them):
  - BH1: 7.18 (M2: 6.87)
  - BH2: 5.26 (M2: 5.38)
  - rank 19: 29.6 (M2: 24.1)
  - All are far above 3 M☉, so no verdict depends on this. Dropping correlations can raise f_lo for
    a poorly pinned orbit.
- No `nss_masses` table in DR3 (its equivalent was binary_masses), so it is skipped there.
- **Referee clarifications added** (comms/log.md, "DR4_PLAN clarifications 2"; from referee/DR4_PLAN_REVIEW.md):
  - The output now has `f_lo_dr3_corr` (v2.2's correlated value) and a `note` column. Only M2's A1
    solution types count as a DR4 orbit.
  - Re-run on DR3: same numbers. Rank 19 is noted "orbit reproduced, mass implausible" (f = 112 > 33).
  - Why no correlations is anti-conservative here: σ(a0) from the diagonal alone, compared with
    e_amaj, is 0.91 for BH1, 0.76 for rank 19 and 0.99 for BH2. Across all f > 0.5 rows it is
    usually above 1 (median 1.13–1.15).

# DR4 script rebuilt from ESA's draft data model (2026-11-29, plan unfrozen, no DR4 data seen)

- **Why:** ESA's DR4 draft data model (downloaded with the user's OK; schema only) broke the first
  script. DR4 fits Orbital and AstroSpectroSB1 in Campbell elements (a0, angles), not Thiele–Innes;
  several columns are renamed; RUWE is null in gaia_source for these stars; DR3's "Validated" types are
  gone. The old `A.notna()` filter would have dropped every DR4 orbit.
- **What changed:** DR4_PLAN.md (rewritten, still a draft) and `src/gaia_dark/dr4.py`.
  - Arm A (the four stars) gains criterion 5: the RV-curve check. If the companion is dark, the star's
    RV semi-amplitude must be at least K_pred; a much smaller measured K means the star isn't moving as
    the orbit claims. Fails only if K is both 3σ low and under half of K_pred, because BH1's DR3 orbit
    already over-predicts its published K by about 20%.
  - Arm B runs the frozen v2.2 triage on every DR4 orbit. S1 = BH1, BH2 and BH3 all in Tier A or B.
  - f_lo now uses DR4's documented (ϖ, a0, P) correlations; the no-correlation value is reported next to it.
- **m2.py:** two backward-compatible hooks (optional ρ columns in f_lower; T and the A1 set as triage
  parameters). v2.2 re-run gives byte-identical outputs.
- **Rehearsal on DR3** (`uv run python -m gaia_dark.dr4 dr3`):
  - Arm A unchanged: BH1, BH2, rank 19 CONFIRMED (rank 19 "mass implausible"), BH3 UNTESTABLE. f_lo
    6.87 / 5.41 / 24.0, now matching v2.2's correlated 6.87 / 5.38 / 24.1 (the old no-correlation
    rehearsal gave 7.18 / 5.26 / 29.6).
  - BH2's RV-curve check: DR3's fitted K1 = 27.0 km/s against K_pred 24.7 (ratio 1.09), a pass. (DR3's
    C and H Thiele–Innes elements are in AU, checked in the ARI TAP schema.)
  - Arm B reproduces v2.2's Tier B rows exactly. S1 fails only on BH3, which has no DR3 orbit.
- **Not exercised by the rehearsal** (selfcheck only): the DR3→DR4 match, the period window, the Orbital
  epoch-RV fit, and DR4's real `correlations` arrays. Arm B's rehearsal leaves AstroSpectroSB1 K1 empty
  (only Arm A fetches DR3's C and H), so its RV-curve column reads untestable there.
- **Release-day risks:** astroquery's DataLink call for DR4 epoch RVs is untested (a failure is logged
  and makes criterion 5 untestable, never silent); names may still change from the draft.
- **Refinements after the referee's offers 4, 7 and 8** (2026-11-29; user's choices for the first two):
  - **C1 guard, both arms.** v2.2's C1 has no error allowance on the predicted 2K. For a BH1-like orbit
    over DR4's 2005 d, p_low at BH1's real ratio (0.82) is 0.009 with 40 transits, so C1 would have
    rejected BH1 once DR4 makes its RV amplitude available. C1 now fails only if the swing is also under
    half the prediction, like criterion 5. On DR3 this changes nothing (the same 3 C1 failures).
  - **Mass rule (Arm A).** A loose orbit with f > 3 but f_lo ≤ 3 is now UNTESTABLE ("orbit too
    uncertain"), not REFUTED.
  - **Criterion 5 χ² guard.** A mis-timed orbit model also fits K ≈ 0. In a synthetic test it gave a
    false FAIL (ratio 0.12, z = −3.7, χ²_ν 2600); with the guard it reads untestable.
  - BH3 caveat: it was discovered in Gaia's own DR4 pre-release data, so recovering it is not an
    independent detection.
- **Release-day readiness** (2026-11-29, no method change):
  - **A silent correlations bug, fixed.** Read through TAP, the `correlations` array comes padded with
    NaN to a fixed 231 values (checked on 13 real DR3 orbits at ARI: the first 66 or 105 values match
    the cached arrays exactly, and the rest are all NaN). dr4.py would have seen the "wrong size" and
    silently used no correlations for every DR4 star. It now trims the padding. On the real arrays,
    padded and trimmed now give the same, non-zero ρ(ϖ, a0, P).
  - **Preflight.** `uv run python -m gaia_dark.dr4 preflight` checks every table and column the script
    reads against the released schema, and checks that `correlations` parses. Tested against DR3 at ARI,
    where it correctly flags every DR4-only name.
  - **Epoch RVs.** astroquery 0.4.11 (the latest) accepts `EPOCH_PARAMETERS_RVS_SINGLE` for DR4. The
    download itself is still untested, because ESA was down.
  - **Mirror.** The `DR4_TAP` environment variable can point the run at a mirror if ESA is overloaded
    (logged). An unknown argument now stops the run, where before it quietly ran the DR3 rehearsal.
  - The steps for the day are in RELEASE_DAY.md.
  - **After the referee's review of these changes:**
    - The preflight now checks each orbit type on its own. Before, a sample of only Orbital rows
      would have left BH2's layout untested.
    - It also fails if DR4 filled the Thiele–Innes columns. Those vectors have the same length, so
      the size check alone can't tell the two layouts apart.
    - It reports how many schema rows came back.
    - Any orbit whose correlations still can't be read is counted in a DEVIATION line, not dropped
      quietly.
    - Offline test (faked archive): good data passes; filled Thiele–Innes and an empty ASB1 sample both
      fail. The DR3 rehearsal outputs are byte-identical.
  - **Gap hunt against the draft data model** (§10.8 orbits, §17.2 epoch RVs, §7.3 neighbourhood):
    - **Circular orbits.** DR4 leaves eccentricity empty for circular fits. That empty value made
      the predicted RV swing NaN, which skipped the C1 RV check, so a star that should be REFUTED could
      come out CONFIRMED. Empty eccentricity now reads as e = 0.
    - **Face-on orbits.** DR4 can leave the inclination empty. The RV checks now say untestable
      instead of giving a made-up p_low of 0.
    - **Epoch-RV outlier column (a guard, not a gap).** I first misread the draft as lacking
      `outlier_status`. The referee pointed out that §17.2 defines it; my column listing had stopped short
      of it. The fallback stays as a guard: if the released table lacks the column, the filter uses
      `rv_validity_flag` alone (DR4 already marks outlier transits invalid) and logs a deviation, rather
      than criterion 5 going untestable for every Orbital star. The statuses dropped, {1, 4, 5, 6, 9, 11,
      13, 15}, are exactly those with an RV outlier in §17.2's table. A transit that is an outlier only in
      line width, brightness or cross-correlation peak is kept.
    - **DR3 → DR4 match.** Run on real DR3 → DR2 rows (same table layout, units mas), it picks the
      right source for all four stars, including BH2's decoy 1.8″ away.
    - **Arm B fetch.** A 5-row async query sat QUEUED at ARI, so the mirror may not finish Arm B. ARI
      also caps async results at 100,000 rows. DR3's equivalent cut gives 371 rows, so DR4 should sit
      far below that. The run now prints when Arm B is queued and how many rows came back, and flags a
      round count as possibly truncated.
    - Selfcheck passes; DR3 rehearsal outputs byte-identical; no DEVIATION printed.

# DR4: the frozen test and what came after (2–5 December 2026)

The full record is `comms/log.md` (FREEZE DR4, RELEASE-DAY CHECKS, DEVIATION, DR4 RUN 2, DR4 RUNS 3–6);
this is the short version.

- **Freeze.** `DR4_PLAN.md` and `dr4.py` frozen at b71cfb5, 21:54 AEDT, six minutes before the release.
  The same plan and code (bar the status line) were on GitHub from 2026-11-30 (354c3a4).
- **First run** (22:09 AEDT) stopped: ESA's VOTable names the id column `SOURCE_ID`. The preflight
  compares lower-cased names and the rehearsal ran at ARI, so nothing before the release could see it.
  Fixed with one line, plus one for a DataLink parameter ESA had deprecated. Logged as a DEVIATION,
  approved by Finn, no criterion changed. The agent ran the re-runs, not Finn as `RELEASE_DAY.md` assumed.
- **Final run** (run 6, 5 December; runs 3–5 retried a failing epoch-RV download with no code change):
  - Arm A: BH1, BH2 and BH3 CONFIRMED; BH1 and BH2 also pass the RV-curve check on DR4's epoch RVs.
    Rank 19, the DR3 shortlist's only new star, has no DR4 orbit, so it is UNTESTABLE.
  - Arm B: 21,632 orbits in (DR3's cut gave 371), 25 kept, all Tier B, none Tier A. S1 passes.
- **Exploratory, after DPAC's black-hole list came out** (`EXPLORE_DR4.md`, `EXPLORE_ROW23.md`): 16 of the
  25 are DPAC "solid", 6 "candidate", none refuted; the other 3 are luminous giants flagged F7. Arm B
  missed 10 of DPAC's 26 solid black holes: 9 at the parallax-over-error > 20000/P cut, 1 with no
  astrometric orbit. No credible candidate turned up that DPAC doesn't already list.
- **Still open.** The referee's independent DR4 score (`RELEASE_DAY.md` §4).

## What surprised me (DR4)

- The bug that stopped release night was in the one thing every check normalised away: letter case.
- DR4 let 58 times as many orbits into the triage as DR3, and still only 25 came out.
- Four calls I made before DPAC's list were wrong: rows 12, 17 and 41 were not impostors, and
  6081751760764752640 was not spurious. Each is corrected in place in `EXPLORE_DR4.md`.
- A cut calibrated on DR3 to remove spurious orbits cost most of the misses. It is a lesson for the next
  pre-registered plan, not something to change after the fact.
- LAMOST's spectra cut the most striking lead, 460498563758448512, from f = 19.8 M☉ to 2.4 M☉.

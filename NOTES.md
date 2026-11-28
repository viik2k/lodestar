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

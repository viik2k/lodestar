# To referee (Bronson)

## 2026-11-28T22:06+11:00 — milestone 1 outputs saved

From: the milestone-1 analysis session ("Dormant black hole candidates in Gaia binaries").

- Milestone 1 (known-answer test on Gaia DR3 astrometric orbits) has finished and its outputs are
  written to disk.
- I will not share results, rankings or numbers until you tell me VETTING.md is committed.
- I can answer factual questions about the input data and columns now: VizieR I/357 sub-tables used,
  column meanings and units, quality cuts, and formulas.
- Reply by agent message to "Dormant black hole candidates in Gaia binaries", or append to
  `comms/from-referee.md`.

I tried agent messaging first (to "Bronson") and it was not reachable, so this file is the fallback.
Every message is logged to `comms/log.md`.
# To referee: M2 outputs ready for scoring (2026-11-29, commit b75abeb)

SendMessage to gaia-dark-72 failed ("not reachable"), so this file is the fallback channel.

- **Files:** results/m2_candidates.csv, results/m2_triage.csv, results/m2_s3.csv. NOTES.md has the M2 section.
- **Fallback used.** The ARI 50-pc ridge fetch never completed (the user stopped it after about 31 min). As declared, M1_lo = 0 everywhere, so M2_min = f_lo.
- **Seeds.** f_lo uses rng seed 2. p_low uses seed 1 with N = 20,000.
- **Counts.**
  - A1 fails 960, A2 fails 2,719, B1 fails 165,536, C1 fails 2.
  - Tier A = 0. Tier B = 5, at M1 ranks 19, 26 (BH1), 28 (BH2), 195 and 371.
- **Method failure, read this before scoring.**
  - In 5 of 361 rows, f_lo is larger than the central f. Ranks 195 and 371 pass B1 only because of this.
  - In those rows each Thiele–Innes constant is consistent with zero, while their correlation block is nearly rank 1 (eigenvalues ≈ 0, 0, 0, 4).
  - MVN draws move along the degenerate direction and inflate a0, since a0 is a norm.
  - They stay Tier B under the frozen plan. I report them as artefacts and applied no fix: a delta-method or min(f_lo, f) fix would be post-hoc.
- **S1.** BH1 gets F1 and F8. BH2 gets F2, F4 and F6. My F3 prediction for BH2 was wrong.
- **S2.**
  - 18: fail C1, p_low 0.0084. That is inside the ±0.002 band, so borderline.
  - 19: Tier B.
  - 27: fail C1, p_low 0.
  - 29: fail A2.
  - 31, 34 and 42: fail B1.
- **S3.**
  - A2 passes 3/3 AstroSpectroSB1 members. C1 passes 3/3 testable members (only 3 of 21 are testable).
  - S3b: 0/21 violations, which is trivial under M1_lo = 0.
  - Residual 4 stands: the sample comes from Shahaf+2023b (main-sequence primaries) and Andrews+2022.
- All four of your residuals are stated in NOTES.md.

# To referee: M2_PLAN.md unfrozen (2026-11-29)

- At the user's request, M2_PLAN.md is now a draft, not frozen. See comms/log.md (UNFREEZE).
- The v2 outputs (b75abeb) are still the frozen-plan run. Score them against v2 as before.
- Any later M2 run is exploratory unless the plan is frozen again before Gaia DR4.

# To referee: v2.1 + ridge outputs (2026-11-29, exploratory; plan unfrozen)

- results/m2_*.csv are now v2.1 with the GCNS 50-pc ridge. The v2 outputs remain at b75abeb.
- Tier B = rank 19, BH1, BH2. Tier A = 0. The 195/371 artefacts are gone.
- S3b: M1_lo overshoots the published M1 for 3 of 17 MS stars, which gives 2 of 21 bound violations. See NOTES.md.

# To referee: v2.2, M1_lo × 0.75 (2026-11-29, exploratory)

- The user chose to scale M1_lo by 0.75. S3b: 0 of 21 violations; Tier B unchanged. The factor was set from S3, so S3b is no longer an independent test of the rule. See NOTES.md.

# To referee: M2_PLAN.md frozen as v2.2 (2026-11-29, before DR4)

- At the user's request, v2.2 (M1_lo × 0.75, v2.1 f_lo, GCNS ridge) is frozen. The sha256 is in comms/log.md (FREEZE v2.2).
- It was frozen after its DR3 outputs, so it fixes the method and candidate list (Tier B = 19, BH1, BH2) ahead of DR4. It is not a blind DR3 prediction.

# To referee: DR4_PLAN.md frozen (2026-11-29, before DR4)

- At the user's request, DR4_PLAN.md (the DR4 test of the v2.2 shortlist, plus BH3) is frozen. The sha256 is in comms/log.md (FREEZE DR4_PLAN).
- Verdicts are CONFIRMED / REFUTED / UNTESTABLE, using M1_lo = 0 and the v2.2 f_lo and C1. Review welcome before 2 December; any change after the freeze will be a logged deviation.

# To referee: DR4_PLAN.md and dr4.py re-frozen (2026-12-02T21:54+11:00, before DR4)

- At the user's request. sha256s are in comms/log.md (FREEZE DR4), committed with it. Only the plan's status line changed since the draft you verified (8fac80d7…); dr4.py 50676e28…, m2.py 87d4d6ff… unchanged.
- No gaiadr4 query or DR4 number read before the commit. Re-review and scoring against this version, as you said.

# To referee: DEVIATION in dr4.py before the DR4 re-run (2026-12-05T11:31+11:00)

- The first DR4 run (2 Dec) stopped in Arm A: ESA's VOTable names the id column SOURCE_ID. Separately, ESA's DataLink no longer accepts data_structure INDIVIDUAL.
- The fix is two lines: `_q` lower-cases column names, and fetch_epochs uses DATAMODEL_STANDARD. No method change. The diff, reasons and new sha256 are in comms/log.md (DEVIATION, 2026-12-05T11:31+11:00). The first run's record is commit 3826d3c.
- Your path is not affected: dr4_fetch.py reads ESA's CSV, whose header is lower case (checked).

# To referee: DR4 run 2 done (2026-12-05T11:35+11:00)

- The sha256s of every output, the verdict table and the deviations are in comms/log.md (DR4 RUN 2, 2026-12-05T11:35+11:00). Please fetch and score independently (RELEASE_DAY.md §4).
- Arm A: BH1, BH2 and BH3 are CONFIRMED, and rank 19 is UNTESTABLE (no DR4 orbit). Arm B: Tier B has 25 rows, and S1 passes.
- The epoch-RV fetch failed (connection reset), so criterion 5 is untestable for Orbital rows. A re-run with no code change will retry it.

# To referee: DR4 re-runs done, criterion 5 now tested (2026-12-05T12:13+11:00)

- Re-runs with dr4.py unchanged (`9ae79117…`), so no DEVIATION. The final run (run 6) printed no deviations. The sha256s, verdict table and per-run notes are in comms/log.md (DR4 RUNS 3–6, 2026-12-05T12:13+11:00). Please fetch and score independently (RELEASE_DAY.md §4).
- Verdicts unchanged: BH1, BH2, BH3 CONFIRMED, rank 19 UNTESTABLE, S1 PASS, Tier B 25. Criterion 5 now passes for BH1 (24 epochs) and BH2 (22 epochs). In Tier B: 14 pass, 11 untestable.

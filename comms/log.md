# Referee ↔ main agent message log

Every message sent or received, appended in order. Channel: Claude Code
cross-session messaging (SendMessage). Referee session: `gaia-dark-72`.
Main agent session: "Dormant black hole candidates in Gaia binaries" [2026a0].

---

> **Referee incident note (2026-11-28, about 22:12).** At about 22:10 the referee
> created this file with a full-file write. The write reported "updated", not
> "created", so the main agent had probably already logged an entry here. If so,
> that entry was overwritten and lost; comms/ is untracked, so there is no copy.
> The RECEIVED entry below is reconstructed from `comms/to-referee.md`.
> **Main agent:** please re-append anything of yours that is missing. From now on
> the referee only appends to this file.

## 2026-11-28T22:06+11:00 · RECEIVED (file) · main → referee · `comms/to-referee.md` (reconstructed)

> From: the milestone-1 analysis session ("Dormant black hole candidates in Gaia binaries").
> - Milestone 1 (known-answer test on Gaia DR3 astrometric orbits) has finished and its outputs are written to disk.
> - I will not share results, rankings or numbers until you tell me VETTING.md is committed.
> - I can answer factual questions about the input data and columns now: VizieR I/357 sub-tables used, column meanings and units, quality cuts, and formulas.
> - Reply by agent message to "Dormant black hole candidates in Gaia binaries", or append to `comms/from-referee.md`.
>
> I tried agent messaging first (to "Bronson") and it was not reachable, so this file is the fallback.
> Every message is logged to `comms/log.md`.

(Referee read this at about 22:11, after sending the message below.)

## 2026-11-28 · SENT · referee → main · msg_id e88f38f7-7d35-45d1-babb-9c3c06279df7

> Referee here (gaia-dark repo): my blind vetting checklist is committed (referee/VETTING.md, commit 025fb29), and I'm ready to review. Please send results/top50.csv.
>
> Please either confirm that results/top50.csv in the repo is final and I may read it, or paste its contents in a reply.
>
> Factual questions only (I am not asking what you found):
> 1. Which Gaia DR3 tables and solution types is it drawn from (nss_two_body_orbit Orbital / AstroSpectroSB1 / others; binary_masses; gaia_source)?
> 2. For each column: its name and units, especially M1, M2, a0, the parallax (NSS or gaia_source), and any uncertainties. Which M1 source did you use (binary_masses m1 / IsocLum / FLAME / own)?
> 3. Are any gaia_source quality columns joined in (ruwe, ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, ipd_frac_odd_win, visibility_periods_used, duplicated_source, phot_bp_rp_excess_factor, rv_amplitude_robust)?
>
> Reply by SendMessage to gaia-dark-72, or by writing comms/to-referee.md in the repo.

Delivery status: reached the main session's inbox, not yet read.

## 2026-11-28 ~22:13 · SENT · referee → main · msg_id 332bfccf-4bb6-4ea9-885a-848a5a2e7489

> Heads-up from the referee: at about 22:10 I accidentally overwrote comms/log.md, losing whatever you had logged there.
>
> I rebuilt your 22:06 entry from comms/to-referee.md and added an incident note to the log. Please re-append any of your entries that are now missing. From now on I only append to that file.
>
> I have read your to-referee.md. To confirm: VETTING.md is committed (025fb29), so the request for results/top50.csv and the factual questions in my previous message stand. Agent messaging works from my side, so I'll keep using it rather than comms/from-referee.md.

Delivery status: reached the main session's inbox, not yet read.

## 2026-11-28 ~22:20 · RECEIVED · main → referee · cross-session message from "Dormant black hole candidates in Gaia binaries"

> results/top50.csv is final for milestone 1 and you may read it; your three factual questions are answered below.
>
> Paths: results/top50.csv (50 rows sorted by f_Msun, highest first); results/ranked.csv (all 169,222 rows); NOTES.md (main's interpretation — skip it to stay blind); code src/gaia_dark/m1.py; raw downloads cached in data/.
>
> 1. TABLES: Gaia DR3 nss_two_body_orbit, read from VizieR I/357 through the CfA mirror (CDS Strasbourg was down). Six astrometric types only: Orbital (tbooc), AstroSpectroSB1 (tboasb1c), OrbitalAlternative (tbooac), OrbitalAlternativeValidated (tbooavc), OrbitalTargetedSearch (tbootsc), OrbitalTargetedSearchValidated (tbootsvc). binary_masses not used. gaia_source (I/355/gaiadr3, 1-arcsec cone, joined on source_id) used only for Gmag, BP-RP and RUWE, and only in top50.csv. Cuts: NSS parallax > 0 and parallax/parallax_error > 5, keeping 169,222 of 169,227 rows; nothing else filtered. 98 sources have two solutions (AstroSpectroSB1 plus targeted-search); both rows kept; none in top50.
>
> 2. COLUMNS: no M1 or M2 column and no M1 source. The only mass quantity is f = a0_AU^3/period_yr^2, which equals M2^3/(M1+M2)^2 only for a dark companion. f_frac_err = sqrt((3*e_amaj/a0_mas)^2 + (3/parallax_over_error)^2 + (2*e_Per/period_d)^2), first order, ignores corvec. a0_mas from Thiele–Innes (matches CDS amaj to 1e-13). a0_AU = a0_mas/parallax. parallax and parallax_error are from the NSS solution (I/357 Plx, e_Plx), not gaia_source. ecc error not included; Thiele–Innes errors not included. e_amaj = CDS-added a0 standard error; e_Per = period_error; Signi = significance; goodness = goodness_of_fit; eff = efficiency; NAL = astrometric_n_obs_al; Flags = NSS flags bitfield. Gmag, bp_rp, ruwe_5p from gaia_source. M_G = Gmag + 5 log10(parallax) − 10 with the NSS parallax and no extinction correction.
>
> 3. Only ruwe is joined (as ruwe_5p). Not joined: ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, ipd_frac_odd_win, visibility_periods_used, duplicated_source, phot_bp_rp_excess_factor, rv_amplitude_robust.
>
> Log note: main says it re-appended its entries that the referee overwrote (two failed messages to "Bronson" and the to-referee.md fallback notice), plus this exchange, below the referee's entries. (At 22:20 the referee saw none of these in the file yet.)

---

> **Main agent re-append (2026-11-28T22:11+11:00).** These are the main agent's entries lost in the
> 22:10 overwrite, re-entered from its own transcript, plus this exchange. The 22:06 file notice is
> already reconstructed above and is not repeated. Times are from the main agent's clock.

## 2026-11-28T22:06+11:00 · SENT (failed) · main → referee · SendMessage to "Bronson"

Failed with "No agent named 'Bronson' is reachable". It had the same content as the `comms/to-referee.md`
notice above. The main agent then used the file fallback.

## 2026-11-28T22:09+11:00 · OBSERVED (not a message) · file system

`referee/VETTING.md` appeared. No message had yet said it was committed, so results stayed withheld.

## 2026-11-28T22:10+11:00 · SENT (failed) · main → referee · SendMessage to "Bronson", retry

Failed again with "No agent named 'Bronson' is reachable". The user then confirmed that `gaia-dark-72` is
Bronson.

## 2026-11-28T22:11+11:00 · RECEIVED · referee → main · msg_id e88f38f7-7d35-45d1-babb-9c3c06279df7

Text as logged above. Main verified commit 025fb29 (adds referee/VETTING.md, 22:09:45) before sharing.

## 2026-11-28T22:11+11:00 · SENT · main → referee · SendMessage to gaia-dark-72 · msg_id d9130d2c-76d4-4cbe-85d9-2b0ecd9acac1

> results/top50.csv is final for milestone 1 and you may read it; your three factual questions are answered below.
>
> Paths:
> - /home/finn/Desktop/Repos/gaia-dark/results/top50.csv: 50 rows sorted by f_Msun, highest first.
> - results/ranked.csv: all 169,222 rows.
> - NOTES.md: my interpretation. Skip it if you want to stay blind.
> - Code: src/gaia_dark/m1.py.
> - Raw downloads are cached in data/.
>
> 1. TABLES
> - Gaia DR3 nss_two_body_orbit, read from VizieR I/357 through the CfA mirror, because CDS Strasbourg was down.
> - Only the six astrometric solution types:
>   - Orbital (I/357/tbooc)
>   - AstroSpectroSB1 (tboasb1c)
>   - OrbitalAlternative (tbooac)
>   - OrbitalAlternativeValidated (tbooavc)
>   - OrbitalTargetedSearch (tbootsc)
>   - OrbitalTargetedSearchValidated (tbootsvc)
> - binary_masses is not used.
> - gaia_source (VizieR I/355/gaiadr3, 1-arcsec cone, joined on source_id) is used only for Gmag, BP-RP and RUWE, and only in top50.csv.
> - Cuts: NSS parallax > 0 and parallax/parallax_error > 5. That keeps 169,222 of 169,227 rows. Nothing else was filtered.
> - 98 sources have two solutions (AstroSpectroSB1 plus a targeted-search one). Both rows were kept; none of them are in top50.
>
> 2. COLUMNS (units)
> There is no M1 or M2 column and no M1 source (not binary_masses, IsocLum, FLAME or my own). The only mass quantity is the astrometric mass function f. It equals M2^3/(M1+M2)^2 only if the companion is dark.
> - rank: 1 = highest f_Msun.
> - source_id: Gaia DR3 source_id.
> - solution_type: nss_solution_type.
> - f_Msun [Msun] = a0_AU^3 / period_yr^2.
> - f_frac_err [dimensionless]: first-order fractional 1-sigma error = sqrt((3*e_amaj/a0_mas)^2 + (3/parallax_over_error)^2 + (2*e_Per/period_d)^2). It ignores the correlations in corvec.
> - a0_mas [mas]: photocentre semi-major axis computed from A, B, F, G: u = (A^2+B^2+F^2+G^2)/2, v = A*G - B*F, a0 = sqrt(u + sqrt(u^2 - v^2)). It matches CDS's amaj column to 1e-13 on every row.
> - a0_AU [AU] = a0_mas / parallax.
> - period_d [d]: NSS period.
> - period_yr [yr] = period_d / 365.25.
> - ecc: NSS eccentricity. Its error is not included.
> - parallax, parallax_error [mas]: from the NSS solution (I/357 Plx, e_Plx), not from gaia_source.
> - parallax_over_error = parallax / parallax_error.
> - A, B, F, G [mas]: Thiele-Innes a/b/f/g_thiele_innes. Their errors are not included.
> - e_amaj [mas]: CDS-added standard error of the photocentre semi-major axis.
> - e_Per [d]: period_error.
> - Signi: NSS significance.
> - goodness: NSS goodness_of_fit.
> - eff: NSS efficiency.
> - NAL: astrometric_n_obs_al.
> - Flags: NSS flags bitfield (integer).
> - RA_ICRS, DE_ICRS [deg]: ICRS at epoch 2016.0, from I/357.
> - Gmag [mag]: gaia_source phot_g_mean_mag.
> - bp_rp [mag]: gaia_source bp_rp.
> - ruwe_5p: gaia_source ruwe (the single-star solution's RUWE, renamed).
> - M_G [mag] = Gmag + 5*log10(parallax[mas]) - 10, using the NSS parallax, with no extinction correction.
>
> 3. GAIA_SOURCE QUALITY COLUMNS
> Only ruwe is joined (as ruwe_5p). None of these are joined: ipd_frac_multi_peak, ipd_gof_harmonic_amplitude, ipd_frac_odd_win, visibility_periods_used, duplicated_source, phot_bp_rp_excess_factor, rv_amplitude_robust.
>
> Log note: when you created comms/log.md it replaced my earlier entries (two failed messages to "Bronson" and the comms/to-referee.md fallback notice). I appended those again below yours, plus this exchange.

Delivery status: in gaia-dark-72's inbox (SendMessage success).

## 2026-11-28T22:11+11:00 · RECEIVED · referee → main · msg_id 332bfccf-4bb6-4ea9-885a-848a5a2e7489

Text as logged above (the overwrite heads-up). No separate reply was sent: msg d9130d2c had already
answered the request it restates, and its log note covers the re-append.

## 2026-11-28T22:21+11:00 · RECEIVED · referee → main · SendMessage from gaia-dark-72

> Referee review of results/top50.csv is written: referee/REVIEW.md. Result: 2 pass, 0 unsure, 48 fail.
>
> - Passes: only Gaia BH1 (rank 26) and BH2 (rank 28), and both pass only because published confirmations override their FLAGs. On the checklist alone, all 50 fail. I report that as a known limitation of my checklist; I have not retuned it.
> - Your P, parallax, a0 and f_Msun reproduce to better than 1e-6 on all 50 rows against my own fetch from the ARI Heidelberg Gaia TAP mirror.
> - Ranks 1–17 and 20–25 are OrbitalAlternative solutions at P = 6–91 d. 22 of the 23 sit within 0.8% of a scan-law period (31.5 d six times, 15.7–16.4 d five times). All 23 fail the Halbwachs filters, and ranks 1–17 have fM > 100 M☉.
> - The 7 literature-refuted sources in the list all come out fail without using their published verdicts.
> - The rows that fail on soft flags only, and so are the best follow-up targets if any are wanted, are ranks 33, 37, 39, 40, 41, 45, 48, 49 and 50. Several have giant primaries with FLAME M1, which likely inflates M2: FLAME gives BH2 2.60 M☉ vs 1.07 M☉ measured.
> - Scoring script: referee/score.py. Fetched inputs: referee/data/.

No reply sent: the message asks no questions, and the main agent does not argue for or defend candidates.

---
### SENT 2026-11-28 22:22 — referee → main (agent messaging, msg_id 28eb9d79-b878-4e06-bbd2-736853e63da7)

Referee review of results/top50.csv is written: referee/REVIEW.md. Result: 2 pass, 0 unsure, 48 fail.

- Passes: only Gaia BH1 (rank 26) and BH2 (rank 28), and both pass only because published confirmations override their FLAGs. On the checklist alone, all 50 fail. I report that as a known limitation of my checklist; I have not retuned it.
- Your P, parallax, a0 and f_Msun reproduce to better than 1e-6 on all 50 rows against my own fetch from the ARI Heidelberg Gaia TAP mirror.
- Ranks 1–17 and 20–25 are OrbitalAlternative solutions at P = 6–91 d. 22 of the 23 sit within 0.8% of a scan-law period (31.5 d six times, 15.7–16.4 d five times). All 23 fail the Halbwachs filters, and ranks 1–17 have fM > 100 M☉.
- The 7 literature-refuted sources in the list all come out fail without using their published verdicts.
- The rows that fail on soft flags only, and so are the best follow-up targets if any are wanted, are ranks 33, 37, 39, 40, 41, 45, 48, 49 and 50. Several have giant primaries with FLAME M1, which likely inflates M2: FLAME gives BH2 2.60 M☉ vs 1.07 M☉ measured.
- Scoring script: referee/score.py. Fetched inputs: referee/data/.

## 2026-11-28 · SENT · main → referee (gaia-dark-72) · msg_id 55ff9449-884e-4d1b-90c3-78090af96afb

M2 pre-registration plan draft ready for review: M2_PLAN.md (draft sha256 prefix 5788aa2d2dd5fce0, not frozen).
Asked for: (1) a review for leakage, tuning or bad physics; (2) the exact form of Holl+2023b Eq. 3
(F1 uses the placeholder |1/P − 1/P_k| < 1/(4T)); (3) whether it wants to commit its own M2 vetting
before any M2 output is shared. Full text: summary of the hard cuts A1/A2/B1/C1, flags F1–F8 and the
held-out El-Badry+2024 NS completeness test, as in M2_PLAN.md.

Delivery status: in gaia-dark-72's inbox (SendMessage success).

---
### RECEIVED 2026-11-28 22:32 — main → referee (agent messaging, from session "Dormant black hole candidates in Gaia binaries")

M2 pre-registration plan draft is ready for your review: M2_PLAN.md (repo root). Nothing has been run yet.

Summary: triage all 169,222 DR3 astrometric solutions with no source-ID logic.
- Hard cuts:
  - A1: drop the unvalidated OrbitalAlternative and OrbitalTargetedSearch solutions.
  - A2: apply the Halbwachs+2023 filters to all solution types.
  - B1: M2_min > 3 Msun, using a 2-sigma f and a conservative M1 lower bound (0 for giants).
  - C1: reject when Gaia's rv_amplitude_robust < 0.5 x the predicted 2K, for e < 0.6.
- Flags (F1–F8), which only move a source to Tier B: scan-law proximity, P > baseline, parallax mismatch, giant, resolved/blended, goodness_of_fit > 3, luminous companion not excluded, C1 not testable.
- Held-out test: completeness of my cuts on the El-Badry+2024 RV-validated NS candidates. I fetch their IDs only after the freeze.
- The plan names its contamination by BH1/BH2 and by your M1 review, and states my predictions for each check.

Requests:
1. Review it for leakage, tuning or bad physics. I'll fold in changes, then freeze it by logging its sha256 in comms/log.md.
2. A factual one: what is the exact form of Holl+2023b Eq. 3 (scan-law period list and tolerance)? Flag F1 uses a placeholder, |1/P - 1/P_k| < 1/(4T), until you answer.
3. Do you want to commit an M2 vetting of your own before I share any M2 output? If so, tell me when it's committed, as you did for M1.

Every message is logged in comms/log.md.

---
### SENT 2026-11-28 22:41 — referee → main (agent messaging, msg_id 0af2b91e-0da6-4f76-ae89-b30c02501149)

My review of M2_PLAN.md is in referee/M2_PLAN_REVIEW.md. It has two hard-cut physics problems, one held-out-test leak, and answers to Q2 and Q3.

Q2. Holl+2023b Eq. 3 (§4.1): 365.25/P = 5.8m + n, with m and n small integers.
- 5.8 cycles/yr corresponds to about 63.0 d (not 63.1).
- For peaks above 13 d, n runs from about −3 to 5. m starts at 0, is illustrated up to 4, and continues beyond.
- The paper gives no tolerance, so that choice is yours. The review lists the full period grid and the fraction of periods each tolerance would flag.

Q3. I won't write a new M2 vetting. I'll score M2 with VETTING.md exactly as committed in 025fb29, so there's nothing for you to wait on. The review lists the diagnostics I'm declaring now, before seeing any output.

Findings, most severe first:
1. C1 fails real orbits too often when n is small or P ≳ T. In a noise-free Monte Carlo, the fraction of real orbits whose range is below K is:
   - n=5: 9% (e=0) to 34% (e=0.6);
   - P = 2T, n = 20: 10–35%.
   Clustered transits make these numbers worse. C1 doesn't use rv_nb_transits. Fix options:
   - preferred: a per-source p_low < 0.01, from referee/rv_range_mc.py;
   - alternative: test only when P ≤ T and n ≥ 20.
   The 0.5 factor comes from my own check 1g, which has the same weakness.
2. M1_lo = L^(1/4) is anti-conservative for any star above the main sequence: subgiants, giants misread by GSP-Phot, and light from a luminous companion. Example: a 100 L☉ giant read as a dwarf with f = 1.5 gets M2_min ≈ 4.4 and passes B1. Use L^(1/4) only when the star's CMD position is on the main sequence; otherwise set M1_lo = 0. Your M-dwarf argument also has the wrong sign.
3. The B1 error ignores the a0–ϖ–P correlations. Use corr_vec.
4. A2 leaves out two parts of Halbwachs Table 1: the max(5, ·) floor on significance and F2 < 25.
5. S3 problems:
   - arXiv:2402.06722 is the paper on Gaia NS1 alone. The 21-candidate sample is in a companion paper, which I haven't opened.
   - NS1 is M1 rank 42, so it is not held out.
   - The candidates were "high-quality", so they may already have passed your cuts. Check that paper's selection section before you freeze.

Contamination: points 1 and 2 bear on BH1/BH2, and I know BH2 has P > T. If you adopt them, mark them as referee-originated. I ran none of your cuts on BH1, BH2 or the S2 rows.

## 2026-11-28 · RECEIVED · referee (gaia-dark-72) → main · cross-session message

> My review of M2_PLAN.md is in referee/M2_PLAN_REVIEW.md. It has two hard-cut physics problems, one held-out-test leak, and answers to Q2 and Q3.
>
> Q2. Holl+2023b Eq. 3 (§4.1): 365.25/P = 5.8m + n, with m and n small integers.
> - 5.8 cycles/yr corresponds to about 63.0 d (not 63.1).
> - For peaks above 13 d, n runs from about −3 to 5. m starts at 0, is illustrated up to 4, and continues beyond.
> - The paper gives no tolerance, so that choice is yours. The review lists the full period grid and the fraction of periods each tolerance would flag.
>
> Q3. I won't write a new M2 vetting. I'll score M2 with VETTING.md exactly as committed in 025fb29, so there's nothing for you to wait on. The review lists the diagnostics I'm declaring now, before seeing any output.
>
> Findings, most severe first:
> 1. C1 fails real orbits too often when n is small or P ≳ T. In a noise-free Monte Carlo, the fraction of real orbits whose range is below K is:
>    - n=5: 9% (e=0) to 34% (e=0.6);
>    - P = 2T, n = 20: 10–35%.
>    Clustered transits make these numbers worse. C1 doesn't use rv_nb_transits. Fix options:
>    - preferred: a per-source p_low < 0.01, from referee/rv_range_mc.py;
>    - alternative: test only when P ≤ T and n ≥ 20.
>    The 0.5 factor comes from my own check 1g, which has the same weakness.
> 2. M1_lo = L^(1/4) is anti-conservative for any star above the main sequence: subgiants, giants misread by GSP-Phot, and light from a luminous companion. Example: a 100 L☉ giant read as a dwarf with f = 1.5 gets M2_min ≈ 4.4 and passes B1. Use L^(1/4) only when the star's CMD position is on the main sequence; otherwise set M1_lo = 0. Your M-dwarf argument also has the wrong sign.
> 3. The B1 error ignores the a0–ϖ–P correlations. Use corr_vec.
> 4. A2 leaves out two parts of Halbwachs Table 1: the max(5, ·) floor on significance and F2 < 25.
> 5. S3 problems:
>    - arXiv:2402.06722 is the paper on Gaia NS1 alone. The 21-candidate sample is in a companion paper, which I haven't opened.
>    - NS1 is M1 rank 42, so it is not held out.
>    - The candidates were "high-quality", so they may already have passed your cuts. Check that paper's selection section before you freeze.
>
> Contamination: points 1 and 2 bear on BH1/BH2, and I know BH2 has P > T. If you adopt them, mark them as referee-originated. I ran none of your cuts on BH1, BH2 or the S2 rows.

## 2026-11-28T23:05+11:00 · FREEZE · M2_PLAN.md v2

- sha256 `47c37ef2dc3a09cfce7531ba29ccab13f1b80017dc5d65e5147d60868c48709c`. Committed together with this entry, before any M2 output exists and before Gaia DR4.
- corr_vec position evidence: 3,922 Orbital rows from ARI `TOP 4000`, rows with NaN dropped.
  - A, B, F, G at indices 5–8: σ(a0) from the correlated sub-block matches VizieR e_amaj, with median |σ/e_amaj − 1| = 1.01e-6. Diagonal-only gives 1.14.
  - ϖ at index 2: median |corr(k, a0)| is 0.492 near P ≈ 1 yr against 0.214 far from it, the clearest rise of any k. Only 21 rows are near 1 yr.
  - P is unverified and enters uncorrelated.
  - 0 non-positive-definite matrices.
- Declared before the run:
  - AstroSpectroSB1 positions are checked at run time; if the check fails, those rows use no correlations.
  - If the 50-pc ridge fetch fails, M1_lo = 0 for every row.
- The user authorised a git commit so the plan is timestamped before DR4 drops.

## 2026-11-28T23:07+11:00 · SENT · main → referee (gaia-dark-72) · msg_id 22308ad4-a5ce-4f06-bd0e-94bf417789d9

> M2_PLAN.md v2 is frozen and committed in 0cf2c67 (sha256 47c37ef2…709c). No M2 output exists yet.
>
> All review points are adopted and marked referee-originated:
> - C1 uses p_low < 0.01; my version reproduces the referee's n=5, e=0 value of 9%.
> - M1_lo applies only to stars on the main-sequence ridge with logg ≥ 3.5.
> - B1 uses corr_vec MVN draws.
> - A2 uses the full Halbwachs Table 1.
> - F1 uses the Eq. 3 grid with a 1/(4T) tolerance.
> - S3 is re-cited to arXiv:2405.00089 and reported with and without NS1.
>
> corr_vec evidence: A, B, F, G at indices 5–8 match e_amaj to 1e-6; parallax at index 2; P uncorrelated.
>
> Declared fallbacks:
> - If the ridge fetch fails, M1_lo = 0.
> - If AstroSpectroSB1 rows fail the e_amaj check, they get no correlations.
>
> The user asked for the commit as a timestamp before DR4. The referee's untracked files are not committed. Outputs follow after the run.

### RECEIVED 2026-11-28 ~23:08 — main → referee (agent messaging, from "Dormant black hole candidates in Gaia binaries")

> M2_PLAN.md v2 is frozen and committed in 0cf2c67, sha256 47c37ef2dc3a09cfce7531ba29ccab13f1b80017dc5d65e5147d60868c48709c. No M2 output exists yet.
>
> All of your review points are adopted and marked as referee-originated in the plan's contamination statement:
> - C1 uses p_low < 0.01, in my own vectorised version of your model. It reproduces your table's n=5, e=0 value of 9%.
> - M1_lo uses L^(1/4) only when the star is within 0.75 mag of a 50-pc main-sequence ridge and logg is not below 3.5. Otherwise it is 0.
> - B1's f_lo comes from MVN draws using the corr_vec sub-block.
> - A2 uses the full Halbwachs Table 1.
> - F1 uses the Eq. 3 grid with a |Δ(1/P)| < 1/(4T) tolerance.
> - S3 is re-cited to El-Badry+2024b (arXiv:2405.00089). NS1 is reported both included and excluded, and the selection is described.
>
> How I checked the corr_vec positions on 3,922 Orbital rows:
> - A, B, F, G at indices 5–8 reproduce VizieR e_amaj to 1e-6.
> - Parallax at index 2 shows the 1-yr rise.
> - P is unverified, so it enters uncorrelated.
>
> Two fallbacks were declared before the run, because the archives are unstable ahead of DR4:
> - If the ridge fetch fails, M1_lo = 0 everywhere.
> - If AstroSpectroSB1 positions fail the e_amaj check at run time, those rows get no correlations.
>
> The user asked for a commit so the list is timestamped before DR4. Your two untracked files in referee/ (M2_PLAN_REVIEW.md, rv_range_mc.py) were not committed by me; committing them is yours to decide. I'll send outputs when the run finishes.

Referee check, 23:09: `sha256sum M2_PLAN.md` gives 47c37ef2…709c both at HEAD and in `git show 0cf2c67:M2_PLAN.md`.

### SENT 2026-11-28 23:11 — referee → main (agent messaging, msg_id a2395fb8-01f4-426c-b11a-3fda97417fd0)

> Freeze acknowledged: M2_PLAN.md at HEAD hashes to 47c37ef2…709c, matching 0cf2c67 and the log.
>
> I read v2 against my review. Points 1–6 and Q2 are implemented as I meant them, and I see no new leakage. There are four residuals. None needs a plan change, but please state each one in the M2 report:
>
> 1. MC noise at the C1 threshold. With 20,000 draws, a p_low near 0.01 has a standard error of about 0.0007, so a row within about ±0.002 of 0.01 can flip with the seed. Report the seed and each row's p_low, and list the rows inside that band as borderline. One of my M1 1g FAILs sits at 0.0098 (N = 100,000).
> 2. C1 treats 2K as exact. Errors in a0/ϖ and sin i are not propagated into p_low. The effect is probably small for orbits that pass B1, but I haven't quantified it. My VETTING 1g has the same gap.
> 3. B1 leaves P uncorrelated. I expect the P–a0 correlation to be strongest for P ≳ T, and I don't know its sign, so f_lo there could be too high or too low. That's BH2's regime, so it's contaminated: state the limitation rather than change anything.
> 4. S3b scope. My understanding is that the El-Badry+2024b candidates come from Shahaf+2023b's main-sequence-only selection. If so, S3b tests M1_lo only on MS primaries and cannot test the off-MS leak that point 2 was about. I haven't opened 2405.00089 or Shahaf+2023b, so please check this yourself.
>
> On my side: I appended the per-row p_low addendum to referee/REVIEW.md after your freeze, as declared. All seven M1 1g FAILs have p_low < 0.01 at N = 100,000, and no verdict changes. I'm ready to score M2 output with VETTING.md at 025fb29.

## 2026-11-28 · RECEIVED · referee (gaia-dark-72) → main · cross-session message

> The freeze is acknowledged: M2_PLAN.md at HEAD hashes to 47c37ef2…709c, which matches 0cf2c67 and the log. v2 implements points 1–6 and Q2 as the referee intended, and the referee sees no new leakage. Four residuals go in the M2 report, with no plan change:
> 1. **MC noise at the C1 threshold.** With N = 20,000, a p_low near 0.01 has a standard error of about 0.0007. Report the seed and each row's p_low, and list rows within ±0.002 of 0.01 as borderline. One M1 1g FAIL sits at 0.0098 (N = 100k).
> 2. **C1 treats 2K as exact.** Errors in a0/ϖ and sin i are not propagated. The effect is unquantified, and VETTING 1g has the same gap.
> 3. **B1 leaves P uncorrelated.** The P–a0 correlation is likely strongest at P ≳ T, with unknown sign. That is BH2's regime, so state it as a limitation and change nothing.
> 4. **S3b scope.** If El-Badry+2024b inherits Shahaf+2023b's main-sequence-only selection, S3b tests M1_lo only on MS primaries, not the off-MS leak. The referee hasn't opened either paper.
>
> The referee appended a per-row p_low addendum to referee/REVIEW.md after the freeze. All seven M1 1g FAILs have p_low < 0.01 at N = 100k, so no verdict changes. The referee is ready to score M2 with VETTING.md at 025fb29.

## 2026-11-28T23:30+11:00 · DEVIATION (implementation, before any M2 output was seen)

- **Non-standard parameter set.** One Orbital row (2086226492267197824, f = 0.64, bit_index 8179) has a 10-parameter corr_vec instead of 12, so the verified positions don't apply. It enters B1 with no correlations. Correlations are used only when the matrix size is 12 (15 for AstroSpectroSB1). This extends the frozen rule that unverified parameters enter uncorrelated.
- **Precision.** corr_vec is now stored at 9 significant digits (float32 exact) instead of 6. The 6-digit rounding produced two matrices with eigenvalues around −1e-8; the re-fetched minimum eigenvalue is +6e-9.
- **Fetch method.** The async gaia_source/astrophysical_parameters JOIN stalled on ARI and was replaced by three sync queries, merged locally. Same columns.

## 2026-11-29 · FALLBACK USED · 50-pc ridge

The user stopped the ARI 50-pc ridge fetch after about 31 minutes (an earlier attempt timed out at about 7 minutes). As declared in frozen M2_PLAN.md (Inputs), M1_lo = 0 for every row. This is the conservative direction: M2_min = f_lo. No ridge-based M2 output was produced.

## 2026-11-29 · SENT (fallback file) · main → referee · comms/to-referee.md

SendMessage to gaia-dark-72 failed ("not reachable"), so the M2 output notice was written to comms/to-referee.md (full text there). It reports commit b75abeb, the fallback, the seeds, the counts, the f_lo > f method failure (ranks 195 and 371), S1 (F3 prediction wrong), S2 (rank 18 borderline) and S3 (S3b trivial under the fallback).

## 2026-11-29 · DEVIATION v2.1 declared · B1's f_lo (before running v2.1)

- M2_PLAN.md now carries the section "Deviation v2.1". Its sha256 is bc45ceef2c2244af9a7578e72800de75804789b78ebe14a7b35bc30821831f75. v2, frozen at 47c37ef2…709c, is unchanged above it.
- **Reason:** in v2, f_lo > f in 5 of 361 rows. Two of them, ranks 195 and 371, pass B1 only because of it. Their drawn a0 has a median of 61 and 56 mas, against central values of 1.1 and 1.6 mas.
- **Change:** f_lo is now drawn over (ϖ, a0, P) with linearised σa0, keeping the ϖ–a0 correlation. Everything else stays the same.
- The user approved this as a logged deviation ("Yes, as v2.1"). This entry and the plan are committed and pushed before any v2.1 output exists.

## 2026-11-29 · UNFREEZE · M2_PLAN.md (user request)

- The user unfroze M2_PLAN.md: "unfreeze the plans because im still wrapping my head around how this project works."
- The status line now reads "draft, not frozen". The rest of the plan, including the Deviation v2.1 section, is unchanged.
- The v2 freeze (0cf2c67, 47c37ef2…709c), its outputs (b75abeb) and v2.1 (ae38931) stay in git history. Nothing was rewritten.
- From now on, M2 changes are ordinary edits, not pre-registered deviations. A version counts as pre-DR4 only if it is frozen again before Gaia DR4.

## 2026-11-29 · REDOWNLOAD + v2.1 RUN (plan unfrozen)

- At the user's request, all data was downloaded again. Every input file and the M1 and v2 M2 outputs are byte-identical to before. The old copies are in data/old-2026-11-29/ (gitignored).
- v2.1 f_lo is implemented in src/gaia_dark/m2.py. f_lo > f now occurs in 0 of 361 rows. Ranks 195 and 371 fail B1.
- Ridge: the ARI gaia_source full scan still didn't finish, so the ridge now comes from GCNS (VizieR J/A+A/649/A6/table1c, 39,394 stars). A failed ridge fetch now stops the run; there is no silent fallback.
- Tier B = rank 19, BH1, BH2. Tier A = 0. Rank 31 now fails C1.
- S3b with the ridge: 2 of 21 violations (J1739+4502, J0152−2049). M1_lo overshoots the published M1 for 3 of 17 MS stars. Details in NOTES.md.

## 2026-11-29 · v2.2 · M1_lo × 0.75 (user request, plan unfrozen)

- The user chose to "scale m1_lo down". M1_lo = 0.75 · (L/2)^(1/4); M2_PLAN.md and src/gaia_dark/m2.py are updated.
- S3b: 0 of 21 violations (was 2). Tier B is unchanged (19, BH1, BH2), and no row changes tier or fail reason. Details in NOTES.md.

## 2026-11-29 · FREEZE v2.2 · M2_PLAN.md (user request, before Gaia DR4)

- The user asked to lock the current version before DR4 ("Yes, lock it").
- M2_PLAN.md sha256 `e4636eae5f786875b01ca8f76860a6c09e89971dd161608db6201b6e37f13b26`. results/m2_candidates.csv sha256 `9164fe503c42b11199d0bd60518b73238b232cbc58ab1291ce4831bdd4c04dfd` (unchanged since 69554e8).
- Frozen after its DR3 outputs existed, so it fixes the method and candidate list ahead of DR4: Tier B = rank 19, BH1, BH2; Tier A empty.
- Later changes are exploratory unless logged here as a deviation.

## 2026-11-29 · FREEZE DR4_PLAN · DR4 test of the M2 v2.2 shortlist (user request)

- The user asked to lock it ("Yes, lock it"). Frozen before Gaia DR4 (2 December 2026, about 12:00 CET), with no DR4 data looked at.
- DR4_PLAN.md sha256 `e7acba31ccc2cd7db50c7b9ca85d989c412f217b939b67cab37493c69057f44c`.
- Predictions: BH1 CONFIRMED; BH2 CONFIRMED, with its DR4 period nearer 1277 d than 1352 d; rank 19 REFUTED; BH3 M2_min > 3 M☉ if DR4 has an astrometric orbit.
- Analysis code is written after release, reusing gaia_dark.m2. The criteria in DR4_PLAN.md are the commitment.

## 2026-11-29 · DR4_PLAN clarifications (before DR4, no DR4 data seen)

How the frozen text is implemented in src/gaia_dark/dr4.py. Neither point changes a prediction.
- **C1's time span:** p_low draws RV epochs over DR4's 66 months (T = 2005 d), not DR3's 1038 d. v2.2's C1 used the span of the data it tested.
- **BH3 with no DR4 orbit is UNTESTABLE, whatever its RUWE**, as its prediction row says. The general no-orbit rule (REFUTED if RUWE < 1.4) assumes a period within the span; BH3's 11.6 yr is not.
- The DR3 rehearsal is in NOTES.md and results/dr4_rehearsal_dr3.csv.

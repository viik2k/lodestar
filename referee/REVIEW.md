# Referee review: results/top50.csv (milestone 1)

Referee: session `gaia-dark-72`. Written 2026-11-28, after VETTING.md was committed
(025fb29) and the main agent released `results/top50.csv` as final for milestone 1
(message logged in `comms/log.md`). I did not read the main agent's NOTES.md, code or
data/ directory.

## Verdict

| | pass | unsure | fail |
|---|---|---|---|
| Final, after the published verdicts in VETTING.md §8 | **2** | 0 | **48** |
| The checklist alone, with no published verdicts | 0 | 0 | 50 |

- **The two passes are Gaia BH1 (rank 26) and Gaia BH2 (rank 28).** Both pass only
  because published dynamical confirmations override their FLAGs (VETTING.md §1).
  Neither has a hard FAIL.
- **No other row in the top 50 survives.** None of them is worth reporting as a new
  black-hole candidate from DR3 data alone.

## Main findings

1. **The main agent's numbers check out.** I fetched the NSS orbits myself
   (ARI Heidelberg mirror) and recomputed a0 from Thiele–Innes, the mass function fM,
   P and ϖ. All four match `top50.csv` to better than 1 part in 10⁶ on all 50 rows.
   The problems below come from **what is ranked**, not from arithmetic.

2. **Ranks 1–25 are the spurious-solution tail the literature predicts.**
   - All 25 except ranks 18 and 19 are `OrbitalAlternative` solutions with
     P = 6–91 d. They make up ranks 1–17 and 20–25, with fM from 28 to 36,760 M☉.
   - 22 of those 23 sit within 0.8 % of a Gaia scan-law period (Holl+2023b Eq. 3).
     The period is 31.5 d six times, 15.7–16.4 d five times, and 25.0 d, 19.9 d and
     53.7 d twice each. The exception is rank 11 (P = 6.3 d).
   - All 23 fail the Halbwachs post-processing filters (1b).
   - 17 of them (ranks 1–17) have fM > 100 M☉ (1h).
   - El-Badry+2024b §4.5 and Arenou+2023 §2.3 describe exactly this population.
   - **Ranking by fM puts the spurious solutions on top.**

3. **Seven of the top 50 were already refuted in the literature**: ranks 18, 19, 27, 29,
   31, 34 and 42. The checklist reaches fail on all seven without the published
   verdicts.
   - Five get a hard FAIL from the data alone:
     - The Gaia RV-amplitude check (1g) fails ranks 18, 27, 29 and 31.
     - Rank 19 fails the absurd-mass check (1h) and P > 1500 d (2c).
   - The other two (ranks 34 and 42) fail on FLAGs in two or more failure modes.
   - The predicted RV amplitudes in check 1g match El-Badry+2023a Table E1:
     669 vs 674, 168 vs 171 and 51 vs 54 km/s for ranks 18, 27 and 29.

4. **Known-answer test of my own checklist: it is too strict when used on its own.**
   Without the published-verdict override it fails both confirmed black holes:
   - **BH1:** P = 185.8 d is 1.7 % from the 182.6 d scan-law period (1e). Its mass
     function also does not survive ×3-inflated errors (5e).
   - **BH2:** P = 1352 d > 1000 d (2b), it is a giant (4c), and its NSS and single-star
     parallaxes differ by 22 % (5d).

   I am not retuning thresholds after seeing the results. The practical reading:
   - a **fail with a hard FAIL** is strong evidence the candidate is not a black hole;
   - a **fail on FLAGs only** means "DR3 alone cannot clear it", not "it is false".

5. **Nine rows fail on FLAGs only** (no hard FAIL and no published refutation):
   ranks 33, 37, 39, 40, 41, 45, 48, 49 and 50. If anything from this list goes to RV
   follow-up, it should come from these.
   - **Five have giant primaries** (37, 41, 45, 49 by logg_gspphot < 3.5, and 33 a
     possible subgiant at logg 3.99). Their M2 > 2.4 rests on FLAME masses of
     1.3–4.1 M☉. FLAME gives BH2 2.60 M☉, while El-Badry+2023b measure
     1.07 ± 0.19 M☉. So these M2 values are probably overestimated.
   - **Ranks 40, 48 and 50** have M2 = 2.41–2.57 M☉, which drops below 2.4 when M1
     is lowered by 35 % (4e) or fM is lowered by 2σ (6b).
     - Rank 40 is a Shahaf+2023 class-III candidate.
     - Rank 48 is the high-eccentricity source Shahaf+2023 call suspicious.
   - **Rank 39** has no M1 and a 73 % NSS vs single-star parallax mismatch.

6. **Rank 36 (3263804373319076480)**, a Shahaf+2023 class-III candidate, hard-FAILs
   check 1g, but only just. Gaia measured an RV range of 29.6 km/s against a predicted
   61.6 km/s; the ratio is 0.48, against a cut of 0.5. Its NSS and single-star
   parallaxes also differ by 61 %. I would call it **fail, borderline**.

7. **Robustness of the fails.**
   - Dropping the Halbwachs filters (1b/5b), which were designed for the main
     `Orbital` pipeline, would move ranks 22, 24 and 30 from fail to unsure.
   - No row would move to pass.

## How the review was done

**Inputs**
- `results/top50.csv`, from the main agent.
- Extra columns I fetched by source_id from the Gaia DR3 TAP mirror at ARI Heidelberg
  (`https://gaia.ari.uni-heidelberg.de/tap`). The ESA archive was offline for DR4
  preparation. Saved in `referee/data/`:
  - `nss.csv`: `gaiadr3.nss_two_body_orbit`. Period, e, σe, Thiele–Innes values and
    errors, parallax, significance, goodness_of_fit, bit_index, flags.
  - `gs.csv`: `gaiadr3.gaia_source`. Parallax, ruwe, IPD columns,
    visibility_periods_used, duplicated_source, BP/RP excess, rv_amplitude_robust,
    GSP-Phot parameters.
  - `bm.csv`: `gaiadr3.binary_masses`. Only 12 of the 50 sources have a row.
  - `ap.csv`: `gaiadr3.astrophysical_parameters`. FLAME mass, logg.
  - Each query is `SELECT <columns> FROM <table> WHERE source_id IN (<the 50 ids>)`.

**Scoring**
- `referee/score.py` (stdlib only) applies every VETTING.md check and the §1 rules.
- Rerun with:
  `python3 -I referee/score.py results/top50.csv referee/data`.

**Interpretations and choices made while applying VETTING.md**

These are listed so they can be challenged. Items marked † were decided after seeing
the data.

- **§1 "exactly one FLAG"** is read as FLAGs in exactly one failure mode.
- **1g, 2c, 4d count as N/A, not NO-DATA**, when they do not apply (no Gaia RVs,
  P ≤ 1500 d, M1 ≤ 5 M☉). Otherwise every faint star would be "unsure" by default.
- **† M1 source.** `binary_masses` m1 (IsocLum, Orbital+M1 or AstroSpectroSB1+M1) is
  used where available; otherwise FLAME `mass_flame` [REFEREE CHOICE]; otherwise none.
  This was needed because `binary_masses` covers only 12 of the 50 rows.
- **† 4b (AMRF class).** I still do not have the Shahaf+2023 A_tr lookup table.
  - Their Figs. 2–4 plot the A_ms and A_tr curves within axes that end at A = 0.8–0.9.
    I therefore treat A ≥ 0.9 as class III.
  - Below that, the result is NO-DATA.
  - **[UNSURE]** This is a reading of the figure axes, not of tabulated values.
- **† 4c.** Without a `binary_masses` IsocLum row, logg_gspphot < 3.5 counts as a
  giant or subgiant → FLAG [REFEREE CHOICE]. Otherwise NO-DATA.
- **5e, 6b** use the main agent's `f_frac_err`.
  - That error ignores the corr_vec correlations; I checked its formula, but corr_vec
    was not used.
  - fM is lowered linearly, by 2σ (6b) or by 2 × 3σ (5e).
  - Linear propagation is crude when 6σ > 100 %. A log-normal treatment would let
    BH1 pass 5e.
- **1e** uses m = 0–8 and n = −3…5, with a ±2 % window. Below about 30 d the alias comb
  is dense enough that almost any period matches, so 1e carries information only for
  P ≳ 30 d.
- **3e.** `ipd_frac_odd_win` is an integer percentage, so VETTING.md's "> 0.1" was
  applied as > 10 %. All 50 rows are 0, so the reading does not matter.
- **3f (CMD position)** was not applied, because I had no main-sequence locus from a
  paper I opened. It is NO-DATA for every row and can only FLAG, so it changes no
  verdict.
- **5b** repeats the parallax half of 1b. It only ever co-occurs with a 1b FAIL, so it
  changes no verdict.

## Summary table

`M2` is the dark-companion mass for the M1 shown. "—" means no M1 was available
(M2 > fM in every case). "checklist alone" is the verdict before the §8 published
verdicts are applied.

| # | source_id | type | P [d] | fM [M☉] | M1 [M☉] | M2 [M☉] | verdict | checklist alone |
|---|---|---|---|---|---|---|---|---|
| 1 | 4377306079673970816 | OrbitalAlternative | 16.4 | 3.68e+04 | — | — | **fail** | fail |
| 2 | 4228818619184855680 | OrbitalAlternative | 7.6 | 2.21e+04 | 1.53 | 2.22e+04 | **fail** | fail |
| 3 | 6152161045132019712 | OrbitalAlternative | 31.5 | 1.55e+04 | — | — | **fail** | fail |
| 4 | 5991734159714775296 | OrbitalAlternative | 15.7 | 1.15e+04 | 1.42 | 1.15e+04 | **fail** | fail |
| 5 | 5931154500665666816 | OrbitalAlternative | 15.9 | 1.07e+04 | — | — | **fail** | fail |
| 6 | 6194754235805432192 | OrbitalAlternative | 53.4 | 8.39e+03 | 0.70 | 8.39e+03 | **fail** | fail |
| 7 | 5891667915709442688 | OrbitalAlternative | 7.9 | 6.75e+03 | 0.95 | 6.75e+03 | **fail** | fail |
| 8 | 4276147784410778240 | OrbitalAlternative | 16.4 | 4.27e+03 | — | — | **fail** | fail |
| 9 | 390766191993582592 | OrbitalAlternative | 19.8 | 3.6e+03 | — | — | **fail** | fail |
| 10 | 5587198332599812992 | OrbitalAlternative | 25.0 | 3.16e+03 | — | — | **fail** | fail |
| 11 | 3316050687674598656 | OrbitalAlternative | 6.3 | 1.92e+03 | — | — | **fail** | fail |
| 12 | 5928370816455687808 | OrbitalAlternative | 31.6 | 1.2e+03 | 0.95 | 1.2e+03 | **fail** | fail |
| 13 | 632497706010874240 | OrbitalAlternative | 31.4 | 460 | 0.64 | 461 | **fail** | fail |
| 14 | 1533365584518328576 | OrbitalAlternative | 15.7 | 338 | — | — | **fail** | fail |
| 15 | 1538284425878995712 | OrbitalAlternative | 14.5 | 132 | — | — | **fail** | fail |
| 16 | 5959603097090964992 | OrbitalAlternative | 25.2 | 131 | 0.78 | 132 | **fail** | fail |
| 17 | 4491401821468887552 | OrbitalAlternative | 31.3 | 130 | 0.71 | 131 | **fail** | fail |
| 18 | 3640889032890567040 | Orbital | 1076.2 | 121 | 1.01 | 123 | **fail** | fail |
| 19 | 4467000291193143808 | Orbital | 1647.6 | 112 | 0.92 | 114 | **fail** | fail |
| 20 | 824344003814438528 | OrbitalAlternative | 31.5 | 67.7 | 0.80 | 69.3 | **fail** | fail |
| 21 | 5929746958324419200 | OrbitalAlternative | 54.0 | 59.3 | 1.05 | 61.4 | **fail** | fail |
| 22 | 5591318172608607232 | OrbitalAlternative | 24.9 | 38.8 | — | — | **fail** | fail |
| 23 | 2852726284550996352 | OrbitalAlternative | 19.9 | 37.3 | 0.96 | 39.2 | **fail** | fail |
| 24 | 4299244434901041024 | OrbitalAlternative | 31.5 | 34.4 | — | — | **fail** | fail |
| 25 | 2245423750054837888 | OrbitalAlternative | 91.1 | 28.2 | 0.96 | 30.1 | **fail** | fail |
| 26 | 4373465352415301632 | Orbital | 185.8 | 11.1 | 0.95 | 12.8 | **pass** | fail |
| 27 | 6281177228434199296 | Orbital | 153.9 | 10.2 | 0.95 | 11.9 | **fail** | fail |
| 28 | 5870569352746779008 | AstroSpectroSB1 | 1352.3 | 6.72 | 2.60 | 10.5 | **pass** | fail |
| 29 | 3664684869697065984 | AstroSpectroSB1 | 1220.5 | 3.24 | 3.00 | 6.76 | **fail** | fail |
| 30 | 5406907085973524224 | OrbitalAlternative | 25.0 | 2.77 | — | — | **fail** | fail |
| 31 | 3509370326763016704 | Orbital | 109.4 | 2.63 | 0.68 | 3.69 | **fail** | fail |
| 32 | 5865270084642593024 | OrbitalAlternative | 749.4 | 2.33 | — | — | **fail** | fail |
| 33 | 2278534305772981504 | Orbital | 788.8 | 2.09 | 1.26 | 3.74 | **fail** | fail |
| 34 | 6802561484797464832 | Orbital | 574.8 | 1.61 | 1.18 | 3.08 | **fail** | fail |
| 35 | 1748573755634891136 | AstroSpectroSB1 | 927.6 | 1.54 | 3.10 | 4.44 | **fail** | fail |
| 36 | 3263804373319076480 | AstroSpectroSB1 | 510.7 | 1.5 | 0.97 | 2.75 | **fail** | fail |
| 37 | 5296919570584886016 | AstroSpectroSB1 | 1212.7 | 1.46 | 3.30 | 4.44 | **fail** | fail |
| 38 | 4379087597747205120 | AstroSpectroSB1 | 826.5 | 1.39 | 3.20 | 4.26 | **fail** | fail |
| 39 | 6802634430521968000 | Orbital | 584.3 | 1.35 | — | — | **fail** | fail |
| 40 | 6601396177408279040 | Orbital | 533.5 | 1.34 | 0.99 | 2.57 | **fail** | fail |
| 41 | 2018177545831527808 | Orbital | 1032.1 | 1.31 | 3.50 | 4.31 | **fail** | fail |
| 42 | 6328149636482597888 | Orbital | 736.0 | 1.18 | 1.09 | 2.45 | **fail** | fail |
| 43 | 987859623590422784 | Orbital | 2381.0 | 1.17 | 0.26 | 1.59 | **fail** | fail |
| 44 | 431527050848381824 | OrbitalAlternative | 853.6 | 1.16 | 2.80 | 3.63 | **fail** | fail |
| 45 | 277067932245646080 | AstroSpectroSB1 | 3504.1 | 1.15 | 4.08 | 4.34 | **fail** | fail |
| 46 | 530853495319257600 | AstroSpectroSB1 | 1729.0 | 1.15 | — | — | **fail** | fail |
| 47 | 4314242838679237120 | Orbital | 1146.0 | 1.14 | 0.62 | 1.97 | **fail** | fail |
| 48 | 6588211521163024640 | Orbital | 943.3 | 1.14 | 1.09 | 2.41 | **fail** | fail |
| 49 | 5542831389148064640 | Orbital | 772.0 | 1.11 | 2.01 | 3.05 | **fail** | fail |
| 50 | 5593444799901901696 | Orbital | 1038.8 | 1.1 | 1.28 | 2.51 | **fail** | fail |

## Per-row results

Each row lists the hard FAILs, the FLAGs (with the failure modes they fall in) and any NO-DATA on checks that could produce a FAIL. Checks not listed passed or were N/A.

### 1. 4377306079673970816 — **fail**

- M1 source: none.
- FAIL: 1b (s=20.3 ≤ max(5,158/√P)=39.0; ϖ/σϖ=5.4 ≤ 20000/P=1218; σe=0.065 ≥ -0.023); 1h (fM=3.68e+04 M☉); 5b (ϖ/σϖ=5.4 vs 20000/P=1218).
- FLAG: 1a (OrbitalAlternative); 1e (P=16.42 d is 0.2% from scan-law 16.5 d (m=4, n=-1)); 1f (P=16.4 d); 5c (ϖ/σϖ=5.4).
- NO-DATA (fail-capable): 4b (no M1).
- Failure modes flagged: F1, F5.

### 2. 4228818619184855680 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (s=20.4 ≤ max(5,158/√P)=57.3; ϖ/σϖ=8.5 ≤ 20000/P=2629; σe=0.105 ≥ -0.084); 1h (M2=2.22e+04 M☉); 5b (ϖ/σϖ=8.5 vs 20000/P=2629).
- FLAG: 1a (OrbitalAlternative); 1d (Σ(σ/X)²=18184.4); 1e (P=7.61 d is 0.8% from scan-law 7.5 d (m=8, n=2)); 1f (P=7.6 d); 5c (ϖ/σϖ=8.5); 5e (σ×3, fM−2σ: fM=-28764.80, M2=0.00).
- Failure modes flagged: F1, F5.

### 3. 6152161045132019712 — **fail**

- M1 source: none.
- FAIL: 1b (s=22.0 ≤ max(5,158/√P)=28.2; ϖ/σϖ=5.4 ≤ 20000/P=635; σe=0.073 ≥ 0.029); 1h (fM=1.55e+04 M☉); 5b (ϖ/σϖ=5.4 vs 20000/P=635).
- FLAG: 1a (OrbitalAlternative); 1e (P=31.50 d is 0.0% from scan-law 31.5 d (m=2, n=0)); 1f (P=31.5 d); 5c (ϖ/σϖ=5.4).
- NO-DATA (fail-capable): 4b (no M1).
- Failure modes flagged: F1, F5.

### 4. 5991734159714775296 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (s=21.8 ≤ max(5,158/√P)=39.8; ϖ/σϖ=13.7 ≤ 20000/P=1271; σe=0.046 ≥ -0.026); 1h (M2=1.15e+04 M☉); 5b (ϖ/σϖ=13.7 vs 20000/P=1271).
- FLAG: 1a (OrbitalAlternative); 1e (P=15.74 d is 0.0% from scan-law 15.7 d (m=4, n=0)); 1f (P=15.7 d); 5c (ϖ/σϖ=13.7); 5e (σ×3, fM−2σ: fM=-6292.46, M2=0.00).
- Failure modes flagged: F1, F5.

### 5. 5931154500665666816 — **fail**

- M1 source: none.
- FAIL: 1b (s=22.7 ≤ max(5,158/√P)=39.7; ϖ/σϖ=8.7 ≤ 20000/P=1261; σe=0.102 ≥ -0.026); 1h (fM=1.07e+04 M☉); 5b (ϖ/σϖ=8.7 vs 20000/P=1261).
- FLAG: 1a (OrbitalAlternative); 1d (Σ(σ/X)²=67.6); 1e (P=15.86 d is 0.8% from scan-law 15.7 d (m=4, n=0)); 1f (P=15.9 d); 5c (ϖ/σϖ=8.7).
- NO-DATA (fail-capable): 4b (no M1).
- Failure modes flagged: F1, F5.

### 6. 6194754235805432192 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (s=20.2 ≤ max(5,158/√P)=21.6; ϖ/σϖ=8.5 ≤ 20000/P=375; σe=0.236 ≥ 0.070); 1h (M2=8.39e+03 M☉); 5b (ϖ/σϖ=8.5 vs 20000/P=375).
- FLAG: 1a (OrbitalAlternative); 1d (Σ(σ/X)²=102.2); 1e (P=53.38 d is 0.6% from scan-law 53.7 d (m=1, n=1)); 1f (P=53.4 d); 5c (ϖ/σϖ=8.5); 5e (σ×3, fM−2σ: fM=-10834.66, M2=0.00).
- Failure modes flagged: F1, F5.

### 7. 5891667915709442688 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (s=21.8 ≤ max(5,158/√P)=56.2; ϖ/σϖ=7.2 ≤ 20000/P=2534; σe=0.113 ≥ -0.081); 1h (M2=6.75e+03 M☉); 5b (ϖ/σϖ=7.2 vs 20000/P=2534).
- FLAG: 1a (OrbitalAlternative); 1e (P=7.89 d is 0.3% from scan-law 7.9 d (m=8, n=0)); 1f (P=7.9 d); 5c (ϖ/σϖ=7.2); 5e (σ×3, fM−2σ: fM=-11061.49, M2=0.00).
- Failure modes flagged: F1, F5.

### 8. 4276147784410778240 — **fail**

- M1 source: none.
- FAIL: 1b (s=20.3 ≤ max(5,158/√P)=39.0; ϖ/σϖ=7.8 ≤ 20000/P=1221; σe=0.134 ≥ -0.023); 1h (fM=4.27e+03 M☉); 5b (ϖ/σϖ=7.8 vs 20000/P=1221).
- FLAG: 1a (OrbitalAlternative); 1e (P=16.38 d is 0.4% from scan-law 16.3 d (m=3, n=5)); 1f (P=16.4 d); 5c (ϖ/σϖ=7.8).
- NO-DATA (fail-capable): 4b (no M1).
- Failure modes flagged: F1, F5.

### 9. 390766191993582592 — **fail**

- M1 source: none.
- FAIL: 1b (s=20.6 ≤ max(5,158/√P)=35.5; ϖ/σϖ=5.5 ≤ 20000/P=1008; σe=0.115 ≥ -0.008); 1h (fM=3.6e+03 M☉); 5b (ϖ/σϖ=5.5 vs 20000/P=1008).
- FLAG: 1a (OrbitalAlternative); 1e (P=19.85 d is 0.0% from scan-law 19.9 d (m=3, n=1)); 1f (P=19.8 d); 5c (ϖ/σϖ=5.5).
- NO-DATA (fail-capable): 4b (no M1).
- Failure modes flagged: F1, F5.

### 10. 5587198332599812992 — **fail**

- M1 source: none.
- FAIL: 1b (s=21.3 ≤ max(5,158/√P)=31.6; ϖ/σϖ=9.5 ≤ 20000/P=801; σe=0.110 ≥ 0.010); 1h (fM=3.16e+03 M☉); 5b (ϖ/σϖ=9.5 vs 20000/P=801).
- FLAG: 1a (OrbitalAlternative); 1e (P=24.98 d is 0.1% from scan-law 25.0 d (m=2, n=3)); 1f (P=25.0 d); 5c (ϖ/σϖ=9.5).
- NO-DATA (fail-capable): 4b (no M1).
- Failure modes flagged: F1, F5.

### 11. 3316050687674598656 — **fail**

- M1 source: none.
- FAIL: 1b (s=28.4 ≤ max(5,158/√P)=63.0; ϖ/σϖ=26.0 ≤ 20000/P=3181; σe=0.096 ≥ -0.099); 1h (fM=1.92e+03 M☉); 5b (ϖ/σϖ=26.0 vs 20000/P=3181).
- FLAG: 1a (OrbitalAlternative); 1d (Σ(σ/X)²=173.2); 1f (P=6.3 d).
- NO-DATA (fail-capable): 4b (no M1).
- Failure modes flagged: F1.

### 12. 5928370816455687808 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (s=25.1 ≤ max(5,158/√P)=28.1; ϖ/σϖ=11.3 ≤ 20000/P=633; σe=0.064 ≥ 0.029); 1h (M2=1.2e+03 M☉); 5b (ϖ/σϖ=11.3 vs 20000/P=633).
- FLAG: 1a (OrbitalAlternative); 1d (Σ(σ/X)²=78.1); 1e (P=31.59 d is 0.3% from scan-law 31.5 d (m=2, n=0)); 1f (P=31.6 d); 5c (ϖ/σϖ=11.3); 5e (σ×3, fM−2σ: fM=-899.35, M2=0.00).
- Failure modes flagged: F1, F5.

### 13. 632497706010874240 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (s=24.1 ≤ max(5,158/√P)=28.2; ϖ/σϖ=11.5 ≤ 20000/P=637; σe=0.087 ≥ 0.028); 1h (M2=461 M☉); 5b (ϖ/σϖ=11.5 vs 20000/P=637).
- FLAG: 1a (OrbitalAlternative); 1d (Σ(σ/X)²=1172.6); 1e (P=31.39 d is 0.3% from scan-law 31.5 d (m=2, n=0)); 1f (P=31.4 d); 5c (ϖ/σϖ=11.5); 5e (σ×3, fM−2σ: fM=-340.37, M2=0.00).
- Failure modes flagged: F1, F5.

### 14. 1533365584518328576 — **fail**

- M1 source: none.
- FAIL: 1b (s=21.0 ≤ max(5,158/√P)=39.9; ϖ/σϖ=19.4 ≤ 20000/P=1275; σe=0.090 ≥ -0.027); 1h (fM=338 M☉); 5b (ϖ/σϖ=19.4 vs 20000/P=1275).
- FLAG: 1a (OrbitalAlternative); 1e (P=15.69 d is 0.3% from scan-law 15.7 d (m=4, n=0)); 1f (P=15.7 d); 5c (ϖ/σϖ=19.4).
- NO-DATA (fail-capable): 4b (no M1).
- Failure modes flagged: F1, F5.

### 15. 1538284425878995712 — **fail**

- M1 source: none.
- FAIL: 1b (s=20.5 ≤ max(5,158/√P)=41.5; ϖ/σϖ=28.0 ≤ 20000/P=1382; σe=0.121 ≥ -0.033); 1h (fM=132 M☉); 5b (ϖ/σϖ=28.0 vs 20000/P=1382).
- FLAG: 1a (OrbitalAlternative); 1e (P=14.47 d is 0.2% from scan-law 14.5 d (m=4, n=2)); 1f (P=14.5 d).
- NO-DATA (fail-capable): 4b (no M1).
- Failure modes flagged: F1.

### 16. 5959603097090964992 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (s=21.1 ≤ max(5,158/√P)=31.5; ϖ/σϖ=40.8 ≤ 20000/P=793; σe=0.116 ≥ 0.011); 1h (M2=132 M☉); 5b (ϖ/σϖ=40.8 vs 20000/P=793).
- FLAG: 1a (OrbitalAlternative); 1e (P=25.23 d is 0.5% from scan-law 25.4 d (m=3, n=-3)); 1f (P=25.2 d).
- Failure modes flagged: F1.

### 17. 4491401821468887552 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (s=25.0 ≤ max(5,158/√P)=28.2; ϖ/σϖ=16.9 ≤ 20000/P=639; σe=0.081 ≥ 0.028); 1h (M2=131 M☉); 5b (ϖ/σϖ=16.9 vs 20000/P=639).
- FLAG: 1a (OrbitalAlternative); 1d (Σ(σ/X)²=113.0); 1e (P=31.31 d is 0.6% from scan-law 31.5 d (m=2, n=0)); 1f (P=31.3 d); 5c (ϖ/σϖ=16.9); 5e (σ×3, fM−2σ: fM=-36.88, M2=0.00).
- Failure modes flagged: F1, F5.

### 18. 3640889032890567040 — **fail**

- Published verdict: ruled out: low rv_amplitude_robust, implausible mass (El-Badry+2023a App. E).
- M1 source: binary_masses (IsocLum).
- FAIL: 1g (rv_amplitude_robust=12.9 vs predicted 2K1=669.3 km/s (e=0.95)); 1h (M2=123 M☉).
- FLAG: 1c (GoF=10.33 (limit 10 at G=9.2)); 2b (P=1076 d); 5d (NSS ϖ=9.659 vs single-star 12.619 (31%)); 5e (σ×3, fM−2σ: fM=-164.22, M2=0.00).
- Failure modes flagged: F1, F2, F5.

### 19. 4467000291193143808 — **fail**

- Published verdict: P = 1647 d, implausible mass, poor GoF: not credible (El-Badry+2023a App. E).
- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1h (M2=114 M☉); 2c (P=1648 d > 1500, Orbital).
- FLAG: 2b (P=1648 d); 5c (ϖ/σϖ=14.9); 5d (NSS ϖ=0.558 vs single-star 0.613 (10%)); 5e (σ×3, fM−2σ: fM=-433.58, M2=0.00); 6b (fM−2σ: fM=-69.97, M2=0.00).
- Failure modes flagged: F2, F5, F6.

### 20. 824344003814438528 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (ϖ/σϖ=30.4 ≤ 20000/P=635; σe=0.070 ≥ 0.029); 5b (ϖ/σϖ=30.4 vs 20000/P=635).
- FLAG: 1a (OrbitalAlternative); 1e (P=31.50 d is 0.0% from scan-law 31.5 d (m=2, n=0)); 1f (P=31.5 d); 5d (NSS ϖ=1.236 vs single-star 1.298 (5%)).
- Failure modes flagged: F1, F5.

### 21. 5929746958324419200 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (ϖ/σϖ=18.0 ≤ 20000/P=370; σe=0.244 ≥ 0.071); 5b (ϖ/σϖ=18.0 vs 20000/P=370).
- FLAG: 1a (OrbitalAlternative); 1e (P=54.00 d is 0.5% from scan-law 53.7 d (m=1, n=1)); 1f (P=54.0 d); 5c (ϖ/σϖ=18.0); 5e (σ×3, fM−2σ: fM=-17.96, M2=0.00).
- Failure modes flagged: F1, F5.

### 22. 5591318172608607232 — **fail**

- M1 source: none.
- FAIL: 1b (s=20.9 ≤ max(5,158/√P)=31.6; ϖ/σϖ=37.8 ≤ 20000/P=802; σe=0.101 ≥ 0.010); 5b (ϖ/σϖ=37.8 vs 20000/P=802).
- FLAG: 1a (OrbitalAlternative); 1e (P=24.95 d is 0.3% from scan-law 25.0 d (m=2, n=3)); 1f (P=24.9 d).
- NO-DATA (fail-capable): 4b (no M1).
- Failure modes flagged: F1.

### 23. 2852726284550996352 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (s=20.2 ≤ max(5,158/√P)=35.4; ϖ/σϖ=40.1 ≤ 20000/P=1005; σe=0.139 ≥ -0.008); 5b (ϖ/σϖ=40.1 vs 20000/P=1005).
- FLAG: 1a (OrbitalAlternative); 1e (P=19.90 d is 0.2% from scan-law 19.9 d (m=3, n=1)); 1f (P=19.9 d); 5e (σ×3, fM−2σ: fM=0.04, M2=0.42).
- Failure modes flagged: F1, F5.

### 24. 4299244434901041024 — **fail**

- M1 source: none.
- FAIL: 1b (s=23.7 ≤ max(5,158/√P)=28.2; ϖ/σϖ=29.8 ≤ 20000/P=635; σe=0.073 ≥ 0.029); 5b (ϖ/σϖ=29.8 vs 20000/P=635).
- FLAG: 1a (OrbitalAlternative); 1e (P=31.50 d is 0.0% from scan-law 31.5 d (m=2, n=0)); 1f (P=31.5 d).
- NO-DATA (fail-capable): 4b (no M1).
- Failure modes flagged: F1.

### 25. 2245423750054837888 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (ϖ/σϖ=31.6 ≤ 20000/P=220); 5b (ϖ/σϖ=31.6 vs 20000/P=220).
- FLAG: 1a (OrbitalAlternative); 1e (P=91.10 d is 0.2% from scan-law 91.3 d (m=0, n=4)); 1f (P=91.1 d); 5e (σ×3, fM−2σ: fM=-0.71, M2=0.00).
- Failure modes flagged: F1, F5.

### 26. 4373465352415301632 — **pass**

- Published verdict: Gaia BH1, RV-confirmed (El-Badry+2023a).
- M1 source: binary_masses (IsocLum).
- FLAG: 1e (P=185.77 d is 1.7% from scan-law 182.6 d (m=0, n=2)); 5e (σ×3, fM−2σ: fM=-3.72, M2=0.00).
- Failure modes flagged: F1, F5.

### 27. 6281177228434199296 — **fail**

- Published verdict: refuted by RV follow-up (El-Badry+2023a App. E; Shahaf+2023 Table 2).
- M1 source: binary_masses (IsocLum).
- FAIL: 1g (rv_amplitude_robust=20.1 vs predicted 2K1=167.5 km/s (e=0.18)).

### 28. 5870569352746779008 — **pass**

- Published verdict: Gaia BH2, confirmed (El-Badry+2023b).
- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FLAG: 2b (P=1352 d); 4c (logg_gspphot=3.25 < 3.5: giant/subgiant, M1 unreliable); 5d (NSS ϖ=0.859 vs single-star 0.672 (22%)).
- Failure modes flagged: F2, F4, F5.
- Note: AstroSpectroSB1: positive evidence.

### 29. 3664684869697065984 — **fail**

- Published verdict: ruled out by APOGEE RVs (El-Badry+2023a App. E).
- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (ϖ/σϖ=6.0 ≤ 20000/P=16); 1g (rv_amplitude_robust=18.4 vs predicted 2K1=50.7 km/s (e=0.46)); 5b (ϖ/σϖ=6.0 vs 20000/P=16).
- FLAG: 2b (P=1220 d); 4c (logg_gspphot=2.12 < 3.5: giant/subgiant, M1 unreliable); 5c (ϖ/σϖ=6.0); 5d (NSS ϖ=0.324 vs single-star 0.383 (18%)); 5e (σ×3, fM−2σ: fM=-13.49, M2=0.00); 6b (fM−2σ: fM=-2.34, M2=0.00).
- Failure modes flagged: F2, F4, F5, F6.
- Note: AstroSpectroSB1: positive evidence.

### 30. 5406907085973524224 — **fail**

- M1 source: none.
- FAIL: 1b (s=20.7 ≤ max(5,158/√P)=31.6; ϖ/σϖ=70.2 ≤ 20000/P=800; σe=0.098 ≥ 0.010); 5b (ϖ/σϖ=70.2 vs 20000/P=800).
- FLAG: 1a (OrbitalAlternative); 1e (P=24.98 d is 0.1% from scan-law 25.0 d (m=2, n=3)); 1f (P=25.0 d).
- NO-DATA (fail-capable): 4b (no M1).
- Failure modes flagged: F1.

### 31. 3509370326763016704 — **fail**

- Published verdict: refuted by El-Badry RV follow-up (Shahaf+2023 §4.3).
- M1 source: binary_masses (IsocLum).
- FAIL: 1g (rv_amplitude_robust=15.9 vs predicted 2K1=125.6 km/s (e=0.24)).

### 32. 5865270084642593024 — **fail**

- M1 source: none.
- FAIL: 1b (ϖ/σϖ=10.8 ≤ 20000/P=27); 5b (ϖ/σϖ=10.8 vs 20000/P=27).
- FLAG: 1a (OrbitalAlternative); 1d (Σ(σ/X)²=558.5); 5c (ϖ/σϖ=10.8).
- NO-DATA (fail-capable): 4b (no M1); 6a (fM=2.33 < 2.4 and no M1 (needs M1 ≥ 0.04 for M2 ≥ 2.4)).
- Failure modes flagged: F1, F5.

### 33. 2278534305772981504 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FLAG: 5d (NSS ϖ=0.789 vs single-star 0.696 (12%)); 5e (σ×3, fM−2σ: fM=-4.37, M2=0.00); 6b (fM−2σ: fM=-0.07, M2=0.00).
- Failure modes flagged: F5, F6.

### 34. 6802561484797464832 — **fail**

- Published verdict: refuted by El-Badry RV follow-up (Shahaf+2023 §4.3).
- M1 source: binary_masses (IsocLum).
- FLAG: 1c (GoF=11.01 (limit 10 at G=12.9)); 3d (duplicated_source=1); 5d (NSS ϖ=1.455 vs single-star 1.701 (17%)); 5e (σ×3, fM−2σ: fM=-2.68, M2=0.00); 6b (fM−2σ: fM=0.18, M2=0.92).
- Failure modes flagged: F1, F3, F5, F6.

### 35. 1748573755634891136 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (ϖ/σϖ=11.8 ≤ 20000/P=22); 5b (ϖ/σϖ=11.8 vs 20000/P=22).
- FLAG: 4c (logg_gspphot=2.78 < 3.5: giant/subgiant, M1 unreliable); 5c (ϖ/σϖ=11.8); 5d (NSS ϖ=0.256 vs single-star 0.211 (17%)); 5e (σ×3, fM−2σ: fM=-1.71, M2=0.00); 6b (fM−2σ: fM=0.45, M2=2.39).
- NO-DATA (fail-capable): 4b (A=0.79 < 0.9: cannot place vs A_tr without the lookup table).
- Failure modes flagged: F4, F5, F6.
- Note: AstroSpectroSB1: positive evidence.

### 36. 3263804373319076480 — **fail**

- Literature note: Shahaf+2023 Table 2 class-III BH candidate (M2 ≈ 2.75); follow-up outcome unknown to referee.
- M1 source: binary_masses (IsocLum).
- FAIL: 1g (rv_amplitude_robust=29.6 vs predicted 2K1=61.6 km/s (e=0.28)).
- FLAG: 4e (M1×0.65 → M2=2.40); 5d (NSS ϖ=2.160 vs single-star 3.484 (61%)); 5e (σ×3, fM−2σ: fM=-0.56, M2=0.00); 6b (fM−2σ: fM=0.81, M2=1.88).
- Failure modes flagged: F4, F5, F6.
- Note: AstroSpectroSB1: positive evidence.

### 37. 5296919570584886016 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FLAG: 2b (P=1213 d); 4c (logg_gspphot=1.69 < 3.5: giant/subgiant, M1 unreliable); 5d (NSS ϖ=0.423 vs single-star 0.246 (42%)); 5e (σ×3, fM−2σ: fM=-2.78, M2=0.00); 6b (fM−2σ: fM=0.05, M2=0.95).
- NO-DATA (fail-capable): 4b (A=0.76 < 0.9: cannot place vs A_tr without the lookup table).
- Failure modes flagged: F2, F4, F5, F6.
- Note: AstroSpectroSB1: positive evidence.

### 38. 4379087597747205120 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1g (rv_amplitude_robust=12.3 vs predicted 2K1=46.9 km/s (e=0.54)).
- FLAG: 4c (logg_gspphot=2.55 < 3.5: giant/subgiant, M1 unreliable); 5d (NSS ϖ=0.793 vs single-star 0.571 (28%)); 5e (σ×3, fM−2σ: fM=-2.30, M2=0.00); 6b (fM−2σ: fM=0.16, M2=1.53).
- NO-DATA (fail-capable): 4b (A=0.76 < 0.9: cannot place vs A_tr without the lookup table).
- Failure modes flagged: F4, F5, F6.
- Note: AstroSpectroSB1: positive evidence.

### 39. 6802634430521968000 — **fail**

- M1 source: none.
- FLAG: 1c (GoF=7.85 (limit 5 at G=13.4)); 5d (NSS ϖ=1.226 vs single-star 2.116 (73%)).
- NO-DATA (fail-capable): 4b (no M1); 6a (fM=1.35 < 2.4 and no M1 (needs M1 ≥ 0.79 for M2 ≥ 2.4)).
- Failure modes flagged: F1, F5.

### 40. 6601396177408279040 — **fail**

- Literature note: Shahaf+2023 Table 2 class-III BH candidate (M2 ≈ 2.57); follow-up outcome unknown to referee.
- M1 source: binary_masses (IsocLum).
- FLAG: 1c (GoF=13.80 (limit 5 at G=14.1)); 4e (M1×0.65 → M2=2.23); 5e (σ×3, fM−2σ: fM=-0.95, M2=0.00); 6b (fM−2σ: fM=0.58, M2=1.55).
- Failure modes flagged: F1, F4, F5, F6.

### 41. 2018177545831527808 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FLAG: 2b (P=1032 d); 4c (logg_gspphot=1.41 < 3.5: giant/subgiant, M1 unreliable); 5c (ϖ/σϖ=19.9); 5d (NSS ϖ=0.346 vs single-star 0.470 (36%)); 5e (σ×3, fM−2σ: fM=-2.29, M2=0.00); 6b (fM−2σ: fM=0.11, M2=1.38).
- NO-DATA (fail-capable): 4b (A=0.72 < 0.9: cannot place vs A_tr without the lookup table).
- Failure modes flagged: F2, F4, F5, F6.

### 42. 6328149636482597888 — **fail**

- Published verdict: orbit real but metal-poor primary, M2 ≈ 2.2 M☉: "A BH seems unlikely" (El-Badry+2023a §9.3).
- M1 source: binary_masses (IsocLum).
- FLAG: 4e (M1×0.65 → M2=2.10); 5e (σ×3, fM−2σ: fM=0.40, M2=1.34); 5f (ϖ+17 µas: fM=1.13, M2=2.39); 6b (fM−2σ: fM=0.92, M2=2.11).
- Failure modes flagged: F4, F5, F6.

### 43. 987859623590422784 — **fail**

- M1 source: binary_masses (IsocLum).
- FAIL: 2c (P=2381 d > 1500, Orbital); 6a (M2=1.59 (M1=0.26)).
- FLAG: 2b (P=2381 d); 4e (M1×0.65 → M2=1.46); 5d (NSS ϖ=5.122 vs single-star 6.439 (26%)); 5e (σ×3, fM−2σ: fM=-4.98, M2=0.00); 5f (ϖ+17 µas: fM=1.16, M2=1.57); 6b (fM−2σ: fM=-0.88, M2=0.00).
- Failure modes flagged: F2, F4, F5, F6.

### 44. 431527050848381824 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FAIL: 1b (ϖ/σϖ=13.6 ≤ 20000/P=23); 5b (ϖ/σϖ=13.6 vs 20000/P=23).
- FLAG: 1a (OrbitalAlternative); 4c (logg_gspphot=3.06 < 3.5: giant/subgiant, M1 unreliable); 5c (ϖ/σϖ=13.6); 5e (σ×3, fM−2σ: fM=-0.57, M2=0.00).
- NO-DATA (fail-capable): 4b (A=0.75 < 0.9: cannot place vs A_tr without the lookup table).
- Failure modes flagged: F1, F4, F5.

### 45. 277067932245646080 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FLAG: 2b (P=3504 d); 4c (logg_gspphot=2.39 < 3.5: giant/subgiant, M1 unreliable); 5d (NSS ϖ=0.865 vs single-star 0.819 (5%)); 5e (σ×3, fM−2σ: fM=-4.65, M2=0.00); 6b (fM−2σ: fM=-0.78, M2=0.00).
- NO-DATA (fail-capable): 4b (A=0.66 < 0.9: cannot place vs A_tr without the lookup table).
- Failure modes flagged: F2, F4, F5, F6.
- Note: AstroSpectroSB1: positive evidence.

### 46. 530853495319257600 — **fail**

- M1 source: none.
- FAIL: 1g (rv_amplitude_robust=5.8 vs predicted 2K1=42.2 km/s (e=0.57)).
- FLAG: 2b (P=1729 d); 5d (NSS ϖ=0.416 vs single-star 0.281 (32%)).
- NO-DATA (fail-capable): 4b (no M1); 6a (fM=1.15 < 2.4 and no M1 (needs M1 ≥ 1.07 for M2 ≥ 2.4)).
- Failure modes flagged: F2, F5.
- Note: AstroSpectroSB1: positive evidence.

### 47. 4314242838679237120 — **fail**

- M1 source: binary_masses (IsocLum).
- FAIL: 6a (M2=1.97 (M1=0.62)).
- FLAG: 2b (P=1146 d); 4e (M1×0.65 → M2=1.74); 5c (ϖ/σϖ=18.2); 5d (NSS ϖ=2.003 vs single-star 2.787 (39%)); 5e (σ×3, fM−2σ: fM=-2.44, M2=0.00); 5f (ϖ+17 µas: fM=1.12, M2=1.94); 6b (fM−2σ: fM=-0.05, M2=0.00).
- Failure modes flagged: F2, F4, F5, F6.

### 48. 6588211521163024640 — **fail**

- Literature note: Shahaf+2023 §6.1: P ≈ 943 d with exceptionally high e "raises suspicions".
- M1 source: binary_masses (IsocLum).
- FLAG: 4e (M1×0.65 → M2=2.06); 5d (NSS ϖ=0.996 vs single-star 1.248 (25%)); 5e (σ×3, fM−2σ: fM=-1.04, M2=0.00); 5f (ϖ+17 µas: fM=1.08, M2=2.33); 6b (fM−2σ: fM=0.41, M2=1.35).
- Failure modes flagged: F4, F5, F6.

### 49. 5542831389148064640 — **fail**

- M1 source: FLAME mass_flame [REFEREE CHOICE].
- FLAG: 4c (logg_gspphot=2.71 < 3.5: giant/subgiant, M1 unreliable); 5d (NSS ϖ=0.429 vs single-star 0.474 (11%)); 5e (σ×3, fM−2σ: fM=-1.59, M2=0.00); 6b (fM−2σ: fM=0.21, M2=1.33).
- NO-DATA (fail-capable): 4b (A=0.82 < 0.9: cannot place vs A_tr without the lookup table).
- Failure modes flagged: F4, F5, F6.

### 50. 5593444799901901696 — **fail**

- M1 source: binary_masses (IsocLum).
- FLAG: 2b (P=1039 d); 4e (M1×0.65 → M2=2.13); 5d (NSS ϖ=0.603 vs single-star 0.644 (7%)); 5e (σ×3, fM−2σ: fM=-2.58, M2=0.00); 5f (ϖ+17 µas: fM=1.02, M2=2.39); 6b (fM−2σ: fM=-0.12, M2=0.00).
- Failure modes flagged: F2, F4, F5, F6.


## Addendum, 2026-11-28 23:10 +11:00: p_low for every 1g FAIL

This is a post-M1 diagnostic, declared in `referee/M2_PLAN_REVIEW.md` before any M2 output. It is
written only after the M2_PLAN v2 freeze (sha256 `47c37ef2…709c`, commit 0cf2c67), because it covers
S2 rows. **It changes no verdict above.**

- **What p_low is.** The probability that a real Keplerian orbit shows range/2K ≤ the observed ratio.
- **Model.** n epochs uniform over T = 1038 d, random ω and periastron time, no noise.
- **Run.** `referee/rv_range_mc.py`, N = 100,000, seed 1. The MC standard error is √(p/N) ≤ 0.0003.
- **Inputs.** n is rv_nb_transits and the ratio is rv_amplitude_robust / predicted 2K1, both as above.

| Rank | P/T | e | n | ratio | p_low | Other hard FAILs |
|---|---|---|---|---|---|---|
| 18 | 1.04 | 0.95 | 9 | 0.019 | 0.0083 | 1h |
| 27 | 0.15 | 0.18 | 7 | 0.120 | 0.0002 | — |
| 29 | 1.18 | 0.46 | 15 | 0.363 | 0.0055 | 1b, 5b |
| 31 | 0.11 | 0.24 | 12 | 0.127 | <0.0001 | — |
| 36 | 0.49 | 0.28 | 10 | 0.481 | 0.0098 | — |
| 38 | 0.80 | 0.54 | 27 | 0.262 | 0.0001 | — |
| 46 | 1.67 | 0.57 | 26 | 0.137 | 0.0050 | — |

- By the declared rule (weak if p_low > 0.01), none of the seven is weak.
- **Rank 36 is marginal** (0.0098 ± 0.0003). Clustered RVS transits make the real p_low higher, by an
  amount I haven't quantified, so treat its 1g FAIL as weak in practice. Its verdict still stands:
  it has FLAGs in three failure modes (F4, F5, F6).
- Rank 18 (0.0083) is also near the threshold, but it fails 1h and has a published verdict.
- So no verdict rests on a marginal 1g.

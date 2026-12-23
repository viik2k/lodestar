# EXPLORATORY: a closer look at DR4's leads

**Not pre-registered.** Every cut, diagnostic and ranking here was chosen after the release-night run
had seen DR4, so under AGENTS.md all of it is exploratory, however good it looks. Nothing here changes a
verdict in `comms/log.md`. Every object below is a candidate **for follow-up**. Confirming any of them
takes spectra over months (`ROADMAP.md` step 5).

**Update, 2026-12-05: DPAC has published its own black-hole list.** Most of the leads below are on it
(see "DPAC's own list"). Rows 1, 3, 4, 12, 14, 17, 23, 24, 30, 33 and 41 are DPAC "solid" candidates.
So are the sweep's 6081751760764752640 and BH3. Four calls made here before the list came out were
wrong, and each is corrected in place: rows 12, 17 and 41 were not impostors, and 6081751760764752640
was not spurious.

**Update, 2026-12-23: two systems this file's sweep found, and the later screens dropped, have been published by
others as black-hole candidates.** See "Checked against the later DR4 papers".

Code: `src/gaia_dark/dr4_explore.py` imports the frozen `dr4.py` and changes nothing in it. Outputs:
`results/explore_dr4_tierB.csv` (Arm B's Tier B rows plus every diagnostic) and
`results/explore_dr4_sb1_sweep.csv` (beyond Arm B). Query caches go to `data/explore_*`.
Run it with `uv run python -m gaia_dark.dr4_explore`.

## Epoch RVs (criterion 5)

- **Arm B's epochs are in hand.** Run 3 fetched them into `data/dr4_armB_rvs_epochs.csv`: 423 transits
  over the Tier B rows.
- **Arm A's epochs came in on the sixth run** (12:10 AEDT, `dr4.py` unchanged, so no DEVIATION).
  Criterion 5 now passes for BH1 (24 epochs, K 74.2 vs 70.6 predicted) and BH2 (22 epochs, K 24.7 vs
  26.6). See comms/log.md, DR4 RUNS 3–6.
- **BH1 and BH2 are also Arm B rows** (ranks 25 and 26), so the calibration below used Arm B's epochs.

## Methods (all exploratory)

1. **Epoch RVs on their own terms.** Fit K with the astrometric orbit's P, e, ω and T held fixed (the
   frozen `fit_k`). Also run a Lomb–Scargle periodogram to find any other period that dominates.
2. **Proper-motion test.** DR3 fitted each star as single over 34 months. A real orbit of a few years
   leaks into DR3's proper motion. Integrating the DR4 orbit over DR3's window predicts that leak.
   - `dpm_proj` = 1 and a small `dpm_angle` mean DR3 − DR4 proper motion is exactly what the DR4 orbit
     predicts.
   - A noise-fit orbit has no reason to pass this test. It only works for P ≳ 700 d, since shorter
     orbits average out over the window.
3. **DR3's record:** an orbit, RUWE, RV amplitude and mean RV.
4. **DR4 variability tables.**
   - Eclipses mean the companion blocks light, so it is a star.
   - Ellipsoidal variation (light period = half the RV period) means a tidally stretched star in a
     real binary.
   - A light period equal to the RV period means pulsation can mimic an orbit.
   - Also checked: DPAC's own `vari_compact_companion` list.
5. **SB1 sweep.** This covers every DR4 SB1 / AstroSpectroSB1 orbit with the spectroscopic mass function
   f_K = 1.036e-7 (1−e²)^1.5 K³ P ≥ 3 M☉.
   - f_K needs no parallax and no M1. It is a hard floor: M2 ≥ f_K.
   - Further cuts: K/σK ≥ 5, ϖ/σϖ > 5, significance ≥ 20.
   - Wobble-consistent: a companion that heavy must move the star, so the row must be AstroSpectroSB1,
     have RUWE > 1.4, or have a predicted wobble below 0.3 mas.
   - Arm B looks only at astrometric orbits, so it cannot see these.

## The methods pass on the known black holes

| check | Gaia BH1 | Gaia BH2 | Gaia BH3 |
|---|---|---|---|
| epoch-RV K vs K predicted from astrometry | 74.2 ± 12.3 vs 70.6 km/s (χ²ν 2.5) | 24.7 ± 0.8 vs 26.6 (χ²ν 1.2) | fitted K1 56.8 vs 57.9 |
| proper-motion test (proj, angle) | n/a (P = 185 d averages out) | 1.05, 1.6° | 1.04, 3.1° |
| recovered by the SB1 sweep | no (Orbital only) | no (Orbital only) | **yes**, f_K 25.5 |

Every Tier B orbit with P > 700 d passes the proper-motion test (angles 0.6–7.7°), except row 1 (37°),
row 41 (13.5°) and the F7 giants 10, 56, 64, 67 and 92 (13–63°). None looks like a noise-fit artefact.
Rows 1 and 41 are DPAC solids (BH15, BH16). The test samples the orbit uniformly, not at Gaia's scan
times, and that matters most for row 41's e = 0.90.

## DPAC's own list (added after it was published)

With the DR4 black-hole paper (Gaia Collaboration, Mazeh et al., arXiv:2612.04279), DPAC released
`gaiadr4.bh_two_body_orbit`: 126 systems, graded 1 ("solid", 26, BH1–BH26), 2 (candidate, 29) and
3 (refuted, 71). `src/gaia_dark/dr4_dpac.py` compares it with Arm B. It re-runs the frozen triage
offline and asserts that the run reproduces release night's 25 Tier A/B rows, so it can name the cut
each DPAC system failed. Output: `results/explore_dr4_dpac_vs_armB.csv`. Run it with
`uv run python -m gaia_dark.dr4_dpac`. All of this is exploratory and after the fact: it grades the
frozen method, it does not change it.

| | Arm B kept (Tier A/B) | Arm B dropped |
|---|---|---|
| DPAC solid (26) | **16** | 9 at the A2 parallax cut, 1 not in Arm B's input |
| DPAC candidate (29) | 6 | 23 |
| DPAC refuted (71) | **0** | 71 (49 significance, 17 parallax cut, 1 B1, 4 not in input) |
| not on DPAC's list | 3 (ranks 64, 67, 76: F7 giants) | |

- **Precision:** 22 of Arm B's 25 rows are on DPAC's list, and none is refuted.
- **The 16 solids Arm B kept, by rank:**
  - 1 BH15, 2 BH3, 3 BH18, 4 BH7
  - 12 BH10, 14 BH8, 17 BH6, 18 BH24
  - 23 BH12, 24 BH14, 25 BH1, 26 BH2
  - 29 BH23, 30 BH25, 33 BH26, 41 BH16
- **DPAC's candidates (level 2) in Arm B:** ranks 10, 15, 45, 56, 92 and 96. Those are the luminous giants
  and the row 96 flagged below.
- **Recall: 16 of 26 solids.** Nine misses (BH5, 9, 11, 13, 17, 19, 20, 21, 22) fail one A2 sub-cut,
  ϖ/σ > 20000/P. Halbwachs et al. (2023) calibrated that cut on DR3 to weed out spurious astrometric
  orbits, and M2 inherited it. Most of the nine are faint and distant (G 14.7–18.3, ϖ 0.3–1.0 mas).
  The tenth, BH4 (P 1.88 d), has a negligible astrometric orbit, so it never entered Arm B's input.
- **Lesson for later work, not a change to M2:** a DR3-calibrated parallax cut is too strict for DR4's
  longer baseline. Any revision belongs in a new pre-registered plan.
- **The SB1 sweep** overlaps DPAC's list in 8 of its 60 rows:
  - solids: BH3, BH4, BH12, BH26;
  - candidates: three luminous hot stars;
  - refuted: one, 5606657871648966016, which DPAC calls eclipsing and the sweep did not catch.
- **Not on DPAC's list at any grade:** the sweep's 460498563758448512 and 3401898906303342848, and the
  Be star 5546523656584044032.
- **Everything Lodestar flagged, against DPAC's list:** `src/gaia_dark/dr4_new.py` covers Arm B, Arm B
  without the parallax sub-cut, and the sweep, and writes `results/explore_dr4_new_candidates.csv`.
  56 systems are on no DPAC grade, and none survived our checks on 5 December. That was not the last word on
  two of them ("Checked against the later DR4 papers"). `WRITEUP_PLAN.md` §1
  has the screens.

## Leads

Columns:
- f_K is parallax-free.
- f_lo is Arm B's M2 lower bound, which depends on M1 and the parallax.
- K/K_pred ≈ 1 is what a dark companion predicts. A luminous companion drags the light-centre back,
  which gives K/K_pred > 1.

### Strongest: a main-sequence star with a heavy, dark companion

**Both are DPAC solids: row 23 is Gaia BH12 and row 33 is Gaia BH26.** The deep dive, with epoch RVs,
ground RVs and literature, is `EXPLORE_ROW23.md`.

| rank | Gaia DR3/DR4 id | star | P (d), e | K (km/s) | f_K | f_lo | K/K_pred | PM angle | RUWE DR3→DR4 |
|---|---|---|---|---|---|---|---|---|---|
| 23 | 2898663433685425024 | F dwarf, 6285 K, M_G 3.3 | 1790, 0.43 | 37.8 ± 0.6 | **7.44** | 8.9 | 0.94 | 4.4° | 13.1 → 31.6 |
| 33 | 6905816175086865792 | K dwarf, 5070 K, M_G 5.8 | 1984, 0.34 | 27.2 ± 1.1 | **3.42** | 7.3 | 0.96 | 1.0° | 31.5 → 65.5 |

**Several independent lines agree:**
- the astrometric orbit
- the spectroscopic K (K/K_pred ≈ 1)
- DR3's proper motion, which matches the predicted leak to within a few degrees
- DR3's RUWE, already high
- the SB1 sweep, which found exactly these two as its only main-sequence AstroSpectroSB1 rows

**Why a star can't explain it:** M2 ≥ f_K holds whatever the parallax.
- A star of ≥ 7.4 M☉ (row 23) or ≥ 3.4 M☉ (row 33) would outshine the primary by several magnitudes.
- So would a close pair of stars sharing that mass.
- Neutron stars top out near 2.3 M☉.

**Caveats:**
- **Both are F3 (parallax mismatch).** The orbit's parallax and the 5-parameter parallax disagree.
  - Row 33: the 5-parameter value would make the star 1.5 mag too faint for its colour, so the orbit's
    parallax is the self-consistent one.
  - Row 23: at the 5-parameter distance the star becomes a M_G ≈ −0.2 giant, and that is still
    outshone by any 7.4 M☉ star. The f_K argument does not use the parallax.
- **Both periods are 0.9–1.0 × DR4's 66-month baseline,** so P and e are less certain than their
  formal errors say.
- **No DR3 orbit for either.** Row 33 had a DR3 Acceleration9 solution (significance 38.8), so DR3 saw
  the curvature.

### Extraordinary if real

| rank | id | star | P, e | K | f_K | note |
|---|---|---|---|---|---|---|
| 1 | 4144158418573343744 | reddened giant (A_G 3.7, M_G 0.4) | 2644 d, 0.46 | 57.8 ± 4.2 | **37.2** | heavier floor than BH3 |

**Against it:**
- F2: P is longer than the baseline, so P, e and K are poorly pinned.
- F4: it is a giant.
- PM angle 37°.
- The DR4 classifier calls it LPV (0.83).

**For it:**
- DR3 saw RV variation (15 km/s over 7 transits; mean −108 km/s against DR4's −80).
- K/K_pred 0.91.

A claim this large needs the most scrutiny. **DPAC lists it as solid: Gaia BH15, M2 37.4 M☉**, the
heaviest in their sample (M1 0.80). Their notes record the LPV classification, and they keep it solid.

### Astrometric orbit only: the orbit passes, but no RV check is possible

| rank | id | star | P (d) | f_lo | PM angle | proj |
|---|---|---|---|---|---|---|
| 3 | 4631221011454900864 | G dwarf | 1902 | 17.6 | 4.4° | 1.18 |
| 4 | 1107730481491145216 | F star | 1821 | 13.6 | 4.9° | 1.05 |
| 14 | 1857856724589659776 | F subgiant | 1828 | 10.2 | 0.7° | 1.14 |
| 24 | 4103755493819511168 | A star | 1237 | 7.3 | 2.8° | 1.34 |
| 30 | 5842914917272391424 | G dwarf | 1397 | 6.4 | 0.6° | 0.89 |

- These rows have no flags, or only F8.
- Their per-transit RVS velocities are too noisy, or all flagged invalid, to test K. For rows 3 and 14
  every epoch is flagged as an outlier.
- DR3's mean RV differs from DR4's (row 3: −30.5 against −3.4; row 14: −53.1 against −33.5). That is the
  shift orbital motion would give, but the evidence is only qualitative.
- f_lo depends on M1 and the parallax, unlike f_K.
- **All five are DPAC solids:** row 3 BH18, 4 BH7, 14 BH8, 24 BH14, 30 BH25.

### Found by the sweep alone (Arm B cannot see these)

| id | star | P (d), K | f_K | for | against |
|---|---|---|---|---|---|
| 460498563758448512 | cool giant, 5490 K, M_G −2.9, ~4.2 kpc | 98.2, 125 ± 4 | **19.8** | DR3 had the same orbit (98.7 d, K 149); the light curve is ellipsoidal at P/2 = 49.1 d (0.03 mag), as a real binary with a tidally stretched giant should be; a ≥ 20 M☉ star would outshine it and turn its colours hot | no astrometric orbit, though a dark companion implies ≥ 0.27 mas wobble (excess noise 0.05 mas, RUWE 1.17); the spectrum looks composite (GSP-Phot [M/H] −2.4, RVS templates 7000–7500 K, ESP-ELS type B); gof 9.1. ~~DR3 and DR4 K differ~~: DR3's K 149 ± 17 is 1.4σ from DR4. **LAMOST (9 MRS nights, 2019–2023) recovers P alone but gives K 61.9 ± 0.5 at the same γ, so f(M) 2.4 M☉**; NUV and U excess fit a B6–B8 dwarf of 3.5–5 M☉. **Not a black hole: a hot luminous companion** (below; `WRITEUP_PLAN.md` §1) |
| 3401898906303342848 | B-type giant, 11 900 K, M_G −3.1 | 35.7, 99 ± 2 | 3.5 | on DPAC's own compact-companion list (q_min 0.95); its ellipsoidal period equals the RV period; DR3 had the same orbit | a B star with an "unseen" companion is the classic impostor (stripped star + fast-rotating star, as in LB-1 and HR 6819) |
| 6081751760764752640 | F dwarf, M_G 3.6 | 1.88, 318 ± 11 | 6.3 | main-sequence star, high K; **DPAC solid, Gaia BH4** (M2 8.3 M☉) | gof 7.9. ~~no ellipsoidal signal; probably spurious~~: **wrong.** That call read the variability classifier (SOLARLIKE) and had no light curve. DPAC's own period search finds 0.93894 d, half the orbit, which is ellipsoidal (paper §4.1) |

### Likely impostors, or not testable here

- **Row 12** (2047645660063606144): the classifier says hot subdwarf (SDB, 1.00). Arm B's M1 assumes an
  ordinary star, and an sdB is about 0.47 M☉, so f_lo is overstated. **Correction: DPAC solid, Gaia
  BH10.** DPAC agrees the star is an sdB and uses M1 0.45. The companion still comes out at 8.9 M☉,
  and the paper links it to a Swift X-ray source.
- **Row 17**: hot and faint (18 900 K, M_G 5.2), likewise subdwarf-like; flags F2 and F3. **Correction:
  DPAC solid, Gaia BH6** (sdB, M1 0.45, M2 9.8 M☉).
- **Row 41**: e = 0.90, the classic shape of a spurious fit; PM angle 13.5°. **Correction: DPAC solid,
  Gaia BH16.** Their ground RVs confirm e = 0.90 (paper §3).
- **Row 76**: the classifier says Cepheid (CEP, 1.00). Pulsation explains epoch RVs with χ²ν 18.
- **Row 96**: the periodogram's 1.25 d peak beats the 2324 d orbit; χ²ν 713. Probably an inner binary or SB2.
- **Giants 10, 15, 45, 56, 64, 67, 76 and 92**: F7, so a luminous companion is not excluded. DPAC
  grades 10, 15, 45, 56 and 92 as candidates (level 2). 64, 67 and 76 are not on its list. Row 96 is
  also level 2.
- **5546523656584044032** (sweep, f_K 25.4): a Be star (0.99). Disc emission distorts RVs, so this is
  the textbook impostor.
- **The sweep's other rows:**
  - 14 eclipse, so their companions are stars.
  - Most of the rest are hot, massive stars (M_G −3 to −8) in few-day orbits, where f_K ≥ 3 is ordinary.
  - Four more luminous giants (M_G −4 to −8) are ellipsoidal (light period = RV P/2) but bright enough
    to hide a stellar companion.

## Literature

- **arXiv:2612.04279** (Gaia Collaboration, Mazeh et al., "Gaia DR4: Dormant black holes discovered in
  binaries"; A&A accepted). It is the DPAC list above, and it grades 12 of this file's objects solid.
  Read here as data: Table 1, §3–4, Table D.1 (ground-based verification RVs).
- **arXiv:2612.02782** (Bashi et al.). It reanalyses the same RVS spectra with a line-integral method,
  so it is not independent of Gaia. Its orbit for BH12 agrees with DR4 (`EXPLORE_ROW23.md`).
- **SIMBAD** at CDS still returned 404. A peer session used the CfA mirror and found nothing within 30″
  of BH12. The non-DPAC objects are covered in the next section.

## Six non-DPAC objects: SIMBAD, literature, survey data (helper session, 2026-12-05)

Gathered by the helper session (CfA SIMBAD/VizieR mirrors, MAST, arXiv TeX sources of 23 papers grepped
for IDs and coordinates; no ADS token). Read as data. Exploratory.

- **460498563758448512** (SIMBAD ATO J042.8633+56.0290, LP*/SB*; VSX SR, P 50.8 d). No paper discusses
  it; Jayasinghe+23 lists it only in its full CDS table, grade D (DR3 significance 9.0, f(M) 30.5).
  - **LAMOST RVs** (V/156, V/162; 42 MRS, 4 LRS exposures; `results/explore_lamost_460498563758448512.tsv`):
    alone they find P 98.35 d; at DR4's P, K = 61.9 ± 0.5 km/s, γ −35.8 (DR4 γ −35.3), so
    f(M) = 2.4 M☉ (asserted in `note.py`). Gaia's K is twice that. The DR3 orbit misses LAMOST by
    50–100 km/s. Four LAMOST nights (2019-01, 2020-01) fall inside DR4's span; comparing them with DR4's
    epoch RVs is pending (ESA DataLink reset on 2026-12-05).
  - **UV:** GALEX NUV 18.60 (brightest within 3′) and IGAPS U 14.30 are 1–4 and 0.5–1.8 mag above a single
    reddened F5–G8 giant. A B6–B8 dwarf at 3.1 kpc gives both, and its mass matches M2,min (3.8–5.6 M☉).
    A ≥ 20 M☉ luminous star (NUV ≈ 12) is ruled out. LAMOST's pipelines disagree by ~1500 K in Teff.
  - Not in APOGEE DR17 or SDSS-V DR19; no X-ray source (2RXS, CSC 2.1, 4XMM).
- **3401898906303342848** (Arm B sweep, B giant): SIMBAD SB*. Jayasinghe+23 grade C, P 35.67 d,
  f(M) 1.75 (half DR4's 3.5), remarks "ELL, ROT, HI": hydrogen lines near 860 nm, a hot component.
- **2199766353613691392** (relaxed rank 20) and **5865217647344332928** (Arm B): no SIMBAD object, no
  DR3 orbit, no papers.
- **5609675068989104384** (Arm B; CD−28 3858, V 10.0): DPAC follow-up target "4" in 2612.04279 Table D.1,
  one of the Fig. D.1 candidates outside the solid sample, though not in `bh_two_body_orbit`. Its six
  FEROS RVs rise 74 → 123 km/s and level off over ~375 d.
- **5258280842214814336** (Arm B): the classical Cepheid ASAS J100814−5856.6 (DCEPS, 3.77 d). VELOCE II
  (Shetye+24, 2024A&A...690A.284S) gives P_orb 2458.6 ± 1.2 d, e 0.454, f(M) 0.471 ± 0.009 M☉. DR4's
  2003 d disagrees, and no black hole is needed.

So of Arm B's three unlisted giants, one is a known Cepheid binary with a small mass function and one
is on DPAC's own follow-up list.

## Checked against the later DR4 papers (2026-12-23)

Every Gaia id in the text of eight December 2026 papers was matched against every id in `results/`:
arXiv:2612.02630, 2612.09953, 2612.10109, 2612.21534, 2612.23196, 2612.29369, 2612.30798 and 2612.33435. An id that
a paper gives only in an online table would be missed. Two of our 56 dropped systems are published as black-hole
candidates:

| Gaia DR4 id | our sweep row (5 December) | why we dropped it | published |
|---|---|---|---|
| 5880159842877908352 | P 63.30 d, K 78.9 ± 2.6 km/s, f_K 3.22 M☉ | could hide a stellar companion | arXiv:2612.23196 (14 December): P 63.317 d, f 2.97 (2.57–3.40) M☉, companion 4.62 (+0.63/−0.56) M☉ |
| 4266094571682171136 | P 82.81 d, K 73.7 ± 0.8 km/s, f_K 3.43 M☉ | could hide a stellar companion | arXiv:2612.21534: rank 1, grade A; P 82.813 d, companion 10.67 (+0.60/−0.54) M☉ for a 5.81 M☉ star |

- **What this does not show.** We did not discover either. DR4 already lists both as SB1 orbits, our sweep listed them
  among 60 rows, and we made no claim for them. Neither is confirmed: the first paper says a pair of rapidly
  rotating stars with the same total mass is still viable.
- **What it does show.** The luminosity screen says "can't tell", and this file read it as "no". Both papers went on
  to fit the epoch astrometry, which we did not do for these stars.
- **Three more of our ids appear in these papers,** none as a strong black-hole case. 5350828522636862976 (sweep) is one
  OpenOrbit (2612.30798) sets aside as probably a luminous giant. 4156611968305726592 (sweep) is in the second tier
  of 2612.10109. 2909342818326298112 (M2's DR3 triage, failed B1) is a white dwarf with a 1.44 ± 0.03 M☉
  companion in OpenOrbit, a neutron-star candidate, so a 3 M☉ floor was right to drop it.
- **Done the same day:** `EXPLORE_DROPPED.md` fits the raw transits of all 56. None is shown to be dark, 21 have a luminous companion, and
  35 (these two among them) stay open.

## Caveats that apply throughout

- Post-hoc: the cuts (f_K ≥ 3, significance ≥ 20, the 0.3 mas wobble line, "MS-like") were picked
  while looking.
- DR4 periods near or beyond the 66-month baseline are the least certain.
- GSP-Phot temperatures and gravities assume a single star.
- The proper-motion test samples the orbit uniformly, not at Gaia's real scan times. Expect about 20–30%
  scatter in `dpm_proj`.
- Variability classifications are not light curves. The BH4 call shows the cost of reading one as the
  other. `EPOCH_PHOTOMETRY` has returned HTTP 500 all day, so it is still pending.

## Next

1. **DR4 epoch RVs for 460498563758448512** at LAMOST's four in-span nights, once DataLink answers
   (`dr4.fetch_epochs`, cache `data/explore_lead_460498563758448512_epochs.csv`).
2. **Light curves** for the leads, once ESA serves `EPOCH_PHOTOMETRY`.
3. **Follow-up spectra** are now DPAC's and others' to take for the solids: someone took a FEROS frame
   of BH12 on 2026-12-04. Anything Lodestar might add, such as the forecasts in `EXPLORE_ROW23.md` or
   an approach to astronomers, is Finn's to approve.

## What this means

The Gaia team's own black-hole list, published this week, is a ready-made answer key, and Lodestar did
well against it. Of the 25 systems Arm B kept, 22 are on that list and none is one the Gaia team
refuted. It found 16 of their 26 best black holes, including both of our "new" leads (now Gaia BH12 and
BH26). The nine it missed failed one parallax rule carried over from DR3, which is worth loosening in a
future, pre-registered plan.

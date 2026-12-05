# EXPLORATORY: a closer look at DR4's leads

**Not pre-registered.** Every cut, diagnostic and ranking here was chosen after the release-night run
had seen DR4, so under AGENTS.md all of it is exploratory, however good it looks. Nothing here changes a
verdict in `comms/log.md`. Every object below is a candidate **for follow-up**. Confirming any of them
takes spectra over months (`ROADMAP.md` step 5).

Code: `src/gaia_dark/dr4_explore.py` imports the frozen `dr4.py` and changes nothing in it. Outputs:
`results/explore_dr4_tierB.csv` (Arm B's Tier B rows plus every diagnostic) and
`results/explore_dr4_sb1_sweep.csv` (beyond Arm B). Query caches go to `data/explore_*`.
Run it with `uv run python -m gaia_dark.dr4_explore`.

## Epoch RVs (criterion 5)

- **Arm B's epochs are in hand.** Run 3 fetched them into `data/dr4_armB_rvs_epochs.csv`: 423 transits
  over the Tier B rows.
- **Arm A's fetch is still failing.** ESA's DataLink resets the connection (`[Errno 104]`) even for one
  or two ids. A retry loop re-runs the unchanged `dr4.py` every 10 minutes. AGENTS.md's rule applies: the
  query stays as written.
- **BH1 and BH2 are covered anyway.** They are also Arm B rows (ranks 25 and 26), so their epoch RVs are
  available already.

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

## Leads

Columns:
- f_K is parallax-free.
- f_lo is Arm B's M2 lower bound, which depends on M1 and the parallax.
- K/K_pred ≈ 1 is what a dark companion predicts. A luminous companion drags the light-centre back,
  which gives K/K_pred > 1.

### Strongest: a main-sequence star with a heavy, dark companion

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

A claim this large needs the most scrutiny.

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

### Found by the sweep alone (Arm B cannot see these)

| id | star | P (d), K | f_K | for | against |
|---|---|---|---|---|---|
| 460498563758448512 | cool giant, 5490 K, M_G −2.9, ~4.2 kpc | 98.2, 125 ± 4 | **19.8** | DR3 had the same orbit (98.7 d, K 149); the light curve is ellipsoidal at P/2 = 49.1 d (0.03 mag), as a real binary with a tidally stretched giant should be; a ≥ 20 M☉ star would outshine it and turn its colours hot | no astrometric orbit, though a dark companion implies ≥ 0.27 mas wobble (RUWE 1.18); DR3 and DR4 K differ (149 against 125); gof 9.1 |
| 3401898906303342848 | B-type giant, 11 900 K, M_G −3.1 | 35.7, 99 ± 2 | 3.5 | on DPAC's own compact-companion list (q_min 0.95); its ellipsoidal period equals the RV period; DR3 had the same orbit | a B star with an "unseen" companion is the classic impostor (stripped star + fast-rotating star, as in LB-1 and HR 6819) |
| 6081751760764752640 | F dwarf, M_G 3.6 | 1.88, 318 ± 11 | 6.3 | main-sequence star, high K | no ellipsoidal signal, which a 6 M☉ companion at 1.9 d should show; classifier says SOLARLIKE; gof 7.9. **Probably spurious** |

### Likely impostors, or not testable here

- **Row 12** (2047645660063606144): the classifier says hot subdwarf (SDB, 1.00). Arm B's M1 assumes an
  ordinary star, and an sdB is about 0.47 M☉, so f_lo is overstated.
- **Row 17**: hot and faint (18 900 K, M_G 5.2), likewise subdwarf-like; flags F2 and F3.
- **Row 41**: e = 0.90, the classic shape of a spurious fit; PM angle 13.5°.
- **Row 76**: the classifier says Cepheid (CEP, 1.00). Pulsation explains epoch RVs with χ²ν 18.
- **Row 96**: the periodogram's 1.25 d peak beats the 2324 d orbit; χ²ν 713. Probably an inner binary or SB2.
- **Giants 10, 15, 45, 56, 64, 67, 76 and 92**: F7, so a luminous companion is not excluded.
- **5546523656584044032** (sweep, f_K 25.4): a Be star (0.99). Disc emission distorts RVs, so this is
  the textbook impostor.
- **The sweep's other rows:**
  - 14 eclipse, so their companions are stars.
  - Most of the rest are hot, massive stars (M_G −3 to −8) in few-day orbits, where f_K ≥ 3 is ordinary.
  - Four more luminous giants (M_G −4 to −8) are ellipsoidal (light period = RV P/2) but bright enough
    to hide a stellar companion.

## Literature

- **Web searches found no paper naming any of the ids above.** For the DR4-new orbits this is expected.
- **The web is not the proper check; SIMBAD is.** SIMBAD's TAP service (`/simbad/sim-tap`) returned
  HTTP 404 all session. `dr4_explore.py` fills the SIMBAD columns when it is re-run after CDS recovers.
- **Treat "new" as provisional until then.** This matters most for 460498563758448512 and
  3401898906303342848, which had public DR3 orbits.

## Caveats that apply throughout

- Post-hoc: the cuts (f_K ≥ 3, significance ≥ 20, the 0.3 mas wobble line, "MS-like") were picked
  while looking.
- DR4 periods near or beyond the 66-month baseline are the least certain.
- GSP-Phot temperatures and gravities assume a single star.
- The proper-motion test samples the orbit uniformly, not at Gaia's real scan times. Expect about 20–30%
  scatter in `dpm_proj`.

## Next

1. **SIMBAD.** Re-run once CDS is back.
2. **Arm A's epochs.** Land them when DataLink recovers, then log per `RELEASE_DAY.md` §4.
3. **Follow-up spectra.** Rows 23 and 33 first, then 460498563758448512 and row 1. Any approach to an
   observatory or to astronomers is Finn's to approve.

## What this means

The pipeline's known-answer tests still hold, and the new checks agree with them: they recover BH1, BH2
and BH3. Two Tier B stars, an F dwarf (row 23) and a K dwarf (row 33), pass every independent check I
could find. Each seems to orbit something at least 7 and 3 times the Sun's mass that gives off no light,
which is what a black hole looks like from here. These are leads chosen after looking at the data, not
discoveries: each needs SIMBAD, then months of spectra, before anyone calls it a black hole.

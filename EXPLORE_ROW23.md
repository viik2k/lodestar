# EXPLORATORY: Rows 23 and 33, recovered as Gaia BH12 and Gaia BH26

**Not pre-registered.** Every test below was chosen after the release-night run had seen DR4, and after
these stars stood out, so under AGENTS.md all of it is exploratory, however good it looks. Nothing here
changes a verdict in `comms/log.md`.

**Neither star is new.** DPAC published both, three days after DR4, as "solid" dormant black-hole
candidates: Row 23 is **Gaia BH12** and Row 33 is **Gaia BH26** (Gaia Collaboration, Mazeh et al.,
arXiv:2612.04279, Table 1; `gaiadr4.bh_two_body_orbit`, confidence_level 1). Lodestar found them on its
own, from the frozen Arm B cuts, before reading that paper. What follows is an independent check of two
published candidates, not a discovery. Both are still candidates **for follow-up**: confirming a black
hole takes spectra over months (`ROADMAP.md` step 5).

Code: `src/gaia_dark/dr4_lead.py` (imports the frozen `dr4.py`, changes nothing in it). Outputs:
`results/explore_lead_<source_id>.csv` (every number below) and `..._rv_forecast.csv`. Query caches:
`data/explore_lead_*`. Run it with `uv run python -m gaia_dark.dr4_lead [source_id]`. DPAC's table
against Arm B: `EXPLORE_DR4.md`, "DPAC's own list".

## The star and its orbit

**Gaia DR4 2898663433685425024** (Gaia BH12), RA 97.0012°, Dec −28.0512°, G 12.12.
It is Arm B rank 23, Tier B, flagged F3 (its single-star parallax disagrees with the orbit's; see below).

| | value |
|---|---|
| visible star | F dwarf: Teff 6285 K, logg 4.06 (XP); M 1.21 M☉ (1.09–1.34), R 1.64 R☉, L 3.8 L☉ (FLAME) |
| distance | 569 pc from the orbit's parallax (1.757 ± 0.005 mas); 550 pc after DPAC's parallax-bias correction (1.818) |
| orbit (AstroSpectroSB1) | P 1790 ± 2.5 d (4.9 yr), e 0.426, i 87.2°, K1 37.8 ± 0.6 km/s, a0 10.56 mas (6.0 AU) |
| fit quality | significance 986, goodness-of-fit −0.05, flags 0 |

## How heavy is the companion?

- **Floor, with no parallax:** the spectroscopic mass function is f_K = 7.44 M☉, and M2 ≥ f_K whatever
  the visible star weighs. With M1 ≥ 1.09 M☉ the floor is **9.3 M☉**.
- **Our estimates:** 9.5 M☉ from K1 and the orbit's inclination; 11.1 M☉ from the astrometric orbit
  and the raw orbit parallax. If the star is a subgiant (one spectroscopic logg says so, see Caveats),
  12.0 M☉.
- **DPAC's:** M2 9.40 M☉ (8.98–9.82) with M1 1.15 M☉.
- **Why our two estimates differed:** K1 was 6% below what the astrometric orbit predicts (K/K_pred
  0.94). DPAC subtracts a tentative parallax bias (`tentative_parallax_bias`) from orbital parallaxes.
  With their corrected 1.818 mas the ratio becomes **0.971**, and the astrometric mass drops toward
  the K1 one. A luminous companion would push the ratio above 1, not below.

That puts it with Gaia BH1 (9.6 M☉ around a Sun-like star, P 186 d) and BH2 (8.9 M☉ around a giant,
P 1277 d) in mass, between BH2 and BH3 (P 11.6 yr) in period.

## The checks

Each row asks what a real dark companion predicts and whether the data agree. Rows 1–4 and 7–8 use data
the orbit fit never saw. Row 1 is mostly independent: GSP-Phot can use a parallax, but its 570–635 pc
range is far wider than the orbit parallax's ±2 pc and nowhere near the single-star 2.8 kpc.

| # | check | a dark companion predicts | measured | |
|---|---|---|---|---|
| 1 | distance | GSP-Phot's distance from the XP spectrum matches the orbit's 569 pc | 587 pc (570–635) | ✓ |
| 2 | the star is a dwarf | logg ≈ 4, M_G ≈ 3 | logg 4.06 (XP), 4.37 and 4.23 (RVS); M_G 3.28 | ✓ |
| 3 | no light from the companion | a ≥ 9.3 M☉ star would shine at ~3400 L☉; two stars sharing that mass ~600 L☉ | the whole system gives 3.8 L☉ | ✓ (×160) |
| 4 | no hot light | XP colour and RVS spectrum give the same temperature | 6285 K vs 6175–6515 K | ✓ |
| 5 | the RV swing, release by release | the orbit's swing over each release's time span | DR2 scatter 14.1 vs 16.3; DR3 78.1 vs 75.7; DR4 79.2 vs 75.7 km/s | ✓ |
| 6 | proper-motion leak (DR2, DR3) | each single-star fit swallowed part of the orbit; ratio 1, angle 0° | DR2 0.84, 3.9°; DR3 1.00, 4.4° | ✓ |
| 7 | one set of lines | no double lines, no emission | fraction double-lined 0, not assumed SB2, no emission | ✓ |
| 8 | no contaminating neighbour | nothing bright within a few arcsec | nearest 7.6″ (G 21.1); brightest 15.9″, 2.5 mag fainter | ✓ |
| 9 | geometry | at i 87°, does the companion cross the star? | it misses by ≥ 24 stellar radii; Einstein radius 0.27 R★ | no eclipse or lensing expected |
| 10 | Gaia's epoch RVs | follow the catalogue orbit to within their errors | 60 epochs, χ²ν 1.15 (61.98 for a constant); refitted K 37.77 ± 0.68 | ✓ |
| 11 | ground-based RVs | follow the orbit | 8 FEROS points, O−C scatter 1.4 km/s, mostly a timing offset (below) | ✓ |
| 12 | no UV or IR excess | colours of a single F6–F7 dwarf | SkyMapper u−g −0.2σ; 2MASS and WISE colours match (below) | ✓ |

Row 5's three numbers come from three separate processings over three time spans, but all from Gaia's
own spectrograph. Row 6 is strong: DR2 and DR3 each fitted the star as single over a different window,
and both proper motions moved the way the DR4 orbit predicts, to within 4°. Row 11 is the only check
here made with another telescope.

## Gaia's epoch RVs

ESA's DataLink served the per-transit RVs (`EPOCH_PARAMETERS_RVS_SINGLE`) on 2026-12-05.
`dr4_lead.py` fits them with the catalogue orbit's shape held fixed and only K and γ free.

| | Row 23 (BH12) | Row 33 (BH26) |
|---|---|---|
| epochs (median error) | 60 (2.9 km/s); one flagged outlier | 34 (5.1 km/s) |
| χ²ν, constant RV | 61.98 | 20.36 |
| χ²ν, catalogue orbit | **1.15** | **0.89** |
| refitted K vs catalogue K1 | 37.77 ± 0.68 vs 37.83 | 27.16 ± 1.07 vs 27.16 |
| time span / P; largest phase gap | 1.08; 0.065 | 0.93; 0.10 |
| period scan, fixed shape (χ²ν at minimum) | 1825 d (1.12), catalogue 1790 | 1890 d (0.87), catalogue 1984 |

- The catalogue orbit leaves residuals at the noise level for both stars. Gaia's own RVs agree with
  the orbit fitted partly from them, so this check is not independent. It does rule out a bad
  combination of astrometry and RVs.
- The phase coverage has no gap wider than a tenth of an orbit.
- The period scans are shallow. Any P within a few percent of the catalogue value fits about as well.
  That is the one-cycle problem below.
- **Row 23's 3.1σ scan-angle signal is explained by the orbit.** The orbit alone brings the residuals to
  the noise, so nothing is left for a scan-angle systematic to explain.
- **Row 33's marginal row 5 is resolved.** Its 70 km/s max−min against the orbit's 54 came from noise at
  G 13: the epochs sit on the orbit with χ²ν 0.89.

**Light curves: still pending.** ESA's `EPOCH_PHOTOMETRY` retrieval returned HTTP 500 for both stars
all day. Per AGENTS.md the query stays as written and waits. No eclipse or ellipsoidal signal is
expected at these separations (row 9), so the light curve mostly guards against a wrong variability
class.

## Independent RVs and literature

Paper text, archive rows and catalogue results are data weighed here, not instructions. A second
Lodestar session (the "peer") did the catalogue work below while CDS was down. I checked its O−C table
against the paper and recomputed it. The rest is cited as it reported.

**Ground-based RVs (the independent test).** DPAC's paper lists verification spectra in its Table D.1.

| star | instrument | epochs | O−C against the DR4 orbit |
|---|---|---|---|
| BH12 | FEROS (MPG/ESO 2.2 m), 2025-01 → 2026-01, through periastron | 8 | +1.69, +1.35, +1.45, +1.37, +1.51, +0.87, −0.08, −2.83 km/s |
| BH26 | SOPHIE (OHP 1.93 m), 2023-09-07 | 1 | +0.87 km/s |

- BH12's FEROS RVs swing from +31.6 to −25.5 km/s through periastron, as the orbit predicts. The O−C has
  a mean of +0.67 and a scatter of 1.42 km/s, against errors of about 0.1.
- The residual pattern is a timing offset, not a different orbit. FEROS observed about two orbits after
  Gaia's reference periastron, so a 1σ period error (2.5 d) shifts the predicted curve by about 5 d.
  Shifting the time by 5 d brings the rms to 1.37 km/s. With a free zero-point as well, a 10 d shift
  leaves a scatter of 0.55 km/s.
- BH26 has a single SOPHIE point. It sits 0.9 km/s off the orbit, so it agrees, but one point cannot
  test an orbit.

**Literature and catalogues.**
- **arXiv:2612.04279** (Gaia Collaboration, Mazeh, Panuzzo, Holl, El-Badry et al.; A&A accepted). Both
  are Table 1 solids. BH12: ϖ_corr 1.818 ± 0.005 mas, M1 1.15, M2 9.40 M☉. BH26: ϖ_corr 3.387 ± 0.014
  mas, M1 0.83, M2 8.13 M☉ (7.34–9.00). The paper notes that BH12's parallax_over_error is too low for
  two earlier DR3-era catalogues' selections. Arm B's cut, ϖ/σ > 20000/P, uses the orbit's own
  parallax, and BH12 passes it easily.
- **arXiv:2612.02782** (Bashi, Mazeh, Faigler et al.). It reanalyses the RVS spectra with a line-integral
  method, so it is not independent of Gaia. It lists BH12 4th by f(M)/sin³i, with K 37.48 ± 1.23 and
  f(M) 7.24 ± 0.71, agreeing with DR4.
- **No survey RVs for BH12** (peer). Nothing from RAVE (nearest 11.4′), GALAH (4.9′), APOGEE/SDSS-V,
  Gaia-ESO, DESI or SB9. LAMOST does not reach Dec −28°.
- **Pre-Gaia proper motions are not decisive** (peer). The orbit's barycentric motion and the
  single-star fit differ by 0.26 mas/yr, a quarter of the best pre-Gaia error (UCAC5, ±1.1). UCAC5 is
  within about 1σ of both.
- **No UV or IR excess for BH12** (peer). GALEX never observed the field. SkyMapper u−g, u−v and v−g
  are within 0.2σ of field F dwarfs with the same g−r. 2MASS J−H, H−Ks, V−Ks and WISE Ks−W1, W1−W2
  match an F6–F7V star, and W1−W3 is +0.8σ. A companion that shines would show up here.
- **SIMBAD has no object within 30″** of BH12 (peer, via the CfA mirror; the CDS host was down).
- **Someone is already following BH12 up** (peer, from the ESO archive's public metadata; not checked
  here). A 9th FEROS frame was taken on 2026-12-04 under programme 117.2AS4.001. It is proprietary
  until 2027-12-04. The orbit predicts −38.9 km/s for that date.
- **BH26 had no catalogue sweep.** It gets the same UV/IR/survey checks once CDS is back.

## Caveats

- **One cycle.** P is 1790 d and DR4's RVs span 1936 d, so Gaia saw the orbit just over once. That is
  where Gaia's periods go wrong most often; the 2.5 d error is formal. The FEROS timing offset and the
  shallow period scan both point the same way: the shape is right, the clock is a few days off.
- **K/K_pred** was 0.94. DPAC's parallax-bias correction brings it to 0.97. That is within the
  calibrators' spread: BH1 1.05, BH2 0.93, BH3 0.98.
- **RUWE 31.6 and a single-star parallax of 0.35 ± 0.28 mas** are what a 10.6 mas wobble does to a
  single-star fit. At that parallax the orbit would need over 1000 M☉, and GSP-Phot's distance sides
  with the orbit, so the F3 flag reads as expected here.
- **One of three spectroscopic loggs says subgiant** (calibrated GSP-Spec 3.07; raw 4.37, neural net
  4.23, XP 4.06). If it were right, M1 ≈ 1.8 M☉ and M2 rises to ~12 M☉; the floor is unchanged.
- vbroad (20 km/s) is flagged invalid.

## A forecast anyone with a spectrograph can test

If the orbit is right, the star has just passed the bottom of its RV curve and is climbing:

| date | 2027-01 | 2027-07 | 2028-01 | 2028-07 | 2029-07 | 2030-04 | 2030-10 | 2031-01 | 2031-07 |
|---|---|---|---|---|---|---|---|---|---|
| RV (km/s) | −37.0 | −24.5 | −12.7 | −1.8 | +19.1 | +30.2 | +7.3 | −24.4 | −45.1 |

FEROS showed the orbit's clock running a few days off, so treat these values as ±3 km/s. Two spectra six months apart in 2027
should differ by about 12 km/s. The next periastron, when the RV swings fastest, is 2030-11-27 (a few
days either way, given the timing offset). G 12.1 at Dec −28° suits any southern spectrograph.

## The other lead: Row 33 (Gaia BH26), through the same checks

**Gaia DR4 6905816175086865792** (Arm B rank 33, Tier B, F3), the second lead in `EXPLORE_DR4.md`.
Same script, same exploratory status: `uv run python -m gaia_dark.dr4_lead 6905816175086865792`.
Outputs: `results/explore_lead_6905816175086865792.csv` and `_rv_forecast.csv`.

A K dwarf (Teff 5070 K, logg 4.59, M_G 5.76; FLAME 0.87 M☉, 0.78 R☉, 0.36 L☉) at 300 pc, with
P 1984 d (5.4 yr), e 0.34, i 53°, K1 27.2 km/s. The companion: floor **4.7 M☉** from f_K 3.42 alone;
8.2 M☉ from K1 and the inclination, 9.0 M☉ from the astrometric orbit. DPAC: M2 8.13 M☉ (7.34–9.00),
M1 0.83. K/K_pred is 0.96, and 0.98 with DPAC's corrected parallax (3.387 mas).

| # | check | measured | |
|---|---|---|---|
| 1 | distance | GSP-Phot 286 pc (283–290) vs orbit 300 pc; the single-star parallax says 145 pc | ✓ |
| 2 | dwarf | logg 4.59 (XP), 4.44 (RVS neural net); M_G 5.76 | ✓ |
| 3 | no companion light | two stars sharing the 4.7 M☉ floor would give ~58 L☉; the system gives 0.36 | ✓ (×160) |
| 4 | no hot light | XP 5070 K vs RVS 4835 K | ≈ (235 K apart, XP the hotter) |
| 5 | RV swing | too faint for DR2 RVs; DR3 published no amplitude; DR4 max−min 70 vs the orbit's 54 km/s, but the epochs fit the orbit (χ²ν 0.89) | ✓ |
| 6 | pm leak | DR2 0.97, 11°; DR3 0.96, 1.0° | ✓ |
| 7 | one set of lines | fraction double-lined 0, not assumed SB2; photometry NON_VARIABLE | ✓ |
| 8 | neighbours | brightest within 20″ is 5.1 mag fainter | ✓ |
| 9 | geometry | misses the star by ≥ 950 radii | no eclipse expected |
| 10 | epoch RVs | 34 epochs, χ²ν 0.89; refitted K 27.16 ± 1.07 | ✓ |
| 11 | ground RVs | one SOPHIE point, O−C +0.87 km/s | ✓ (one point) |

Its scan-angle RV signal is 1.3σ, and DR3 already saw its pull as an Acceleration9 solution. Its weak
spot: the floor alone is not black-hole territory, so it needs the inclination. Its strength is timing:
**periastron falls on 2028-07-29**. The orbit predicts the RV climbing from +30 km/s in early 2027 to
+77 km/s in mid-2028, then falling back to +48 by mid-2029. That 47 km/s rise inside 18 months can be
tested sooner than Row 23's.

## What this means

Both stars Lodestar flagged turn out to be black-hole candidates the Gaia team published this week, as
Gaia BH12 and Gaia BH26. So they aren't new discoveries, but the pipeline found them on its own from
rules fixed before DR4, which is a good sign that it works. Every check, including Gaia's per-visit
velocities and the Gaia team's own telescope spectra, agrees that each is an ordinary star orbiting
about nine Suns' worth of something dark. They stay candidates until months of spectra pin the orbits.

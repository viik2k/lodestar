# EXPLORATORY: Row 23, an F dwarf with a ~10 M☉ unseen companion

**Not pre-registered.** Every test below was chosen after the release-night run had seen DR4, and after
this star stood out, so under AGENTS.md all of it is exploratory, however good it looks. Nothing here
changes a verdict in `comms/log.md`. The star is a candidate **for follow-up**. Confirming a black hole
takes spectra over months (`ROADMAP.md` step 5).

Code: `src/gaia_dark/dr4_lead.py` (imports the frozen `dr4.py`, changes nothing in it). Outputs:
`results/explore_lead_2898663433685425024.csv` (every number below) and
`results/explore_lead_2898663433685425024_rv_forecast.csv`. Query caches: `data/explore_lead_*`.
Run it with `uv run python -m gaia_dark.dr4_lead`.

## The star and its orbit

**Gaia DR4 2898663433685425024**, RA 97.0012°, Dec −28.0512°, G 12.12.
It is Arm B rank 23, Tier B, flagged F3 (its single-star parallax disagrees with the orbit's; see below).

| | value |
|---|---|
| visible star | F dwarf: Teff 6285 K, logg 4.06 (XP); M 1.21 M☉ (1.09–1.34), R 1.64 R☉, L 3.8 L☉ (FLAME) |
| distance | 569 pc from the orbit's parallax (1.757 ± 0.005 mas) |
| orbit (AstroSpectroSB1) | P 1790 ± 2.5 d (4.9 yr), e 0.426, i 87.2°, K1 37.8 ± 0.6 km/s, a0 10.56 mas (6.0 AU) |
| fit quality | significance 986, goodness-of-fit −0.05, flags 0 |

## How heavy is the companion?

- **Floor, with no parallax:** the spectroscopic mass function is f_K = 7.44 M☉, and M2 ≥ f_K whatever
  the visible star weighs. With M1 ≥ 1.09 M☉ the floor is **9.3 M☉**.
- **Best estimates:** 9.5 M☉ from K1 and the orbit's inclination; 11.1 M☉ from the astrometric orbit
  and the parallax. If the star is a subgiant (one spectroscopic logg says so, see Caveats), 12.0 M☉.
- The two estimates differ because K1 is 6% below what the astrometric orbit predicts (K/K_pred 0.94,
  formally 3.6σ). The known black holes scatter about as much: BH1 1.05, BH2 0.93, BH3 0.98. A luminous
  companion would push the ratio above 1, not below.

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

Row 5's three numbers come from three separate processings over three time spans, but all from Gaia's
own spectrograph. Row 6 is the strongest: DR2 and DR3 each fitted the star as single over a different
window, and both proper motions moved the way the DR4 orbit predicts, to within 4°.

## Epoch RVs and light curve

_Pending: ESA's DataLink has been resetting connections all day. `dr4_lead.py` reads them once cached._

## Independent RVs and literature

_Not checked yet._ CDS (SIMBAD, VizieR) has returned 404 all day and the Harvard mirrors time out; per
AGENTS.md the queries wait rather than change. Still to do for both stars: SIMBAD for any name or paper,
other surveys' RVs (RAVE, GALAH, LAMOST, APOGEE) as independent points on the orbit, and UV/IR
photometry for any excess light from the companion.

## Caveats

- **One cycle.** P is 1790 d and DR4's RVs span 1936 d, so Gaia saw the orbit just over once. That is
  where Gaia's periods go wrong most often; the 2.5 d error is formal.
- **K/K_pred 0.94** (above). Within the calibrators' spread, but Gaia's formal errors are too small.
- **RUWE 31.6 and a single-star parallax of 0.35 ± 0.28 mas** are what a 10.6 mas wobble does to a
  single-star fit. At that parallax the orbit would need over 1000 M☉, and GSP-Phot's distance sides
  with the orbit, so the F3 flag reads as expected here.
- **One of three spectroscopic loggs says subgiant** (calibrated GSP-Spec 3.07; raw 4.37, neural net
  4.23, XP 4.06). If it were right, M1 ≈ 1.8 M☉ and M2 rises to ~12 M☉; the floor is unchanged.
- **A 3.1σ scan-angle signal in the RVs** (11.7 km/s). Orbital motion correlated with Gaia's scan
  pattern can produce one; the epoch RVs will show which.
- vbroad (20 km/s) is flagged invalid.

## A forecast anyone with a spectrograph can test

If the orbit is right, the star is near the bottom of its RV curve now and climbing:

| date | 2027-01 | 2027-07 | 2028-01 | 2028-07 | 2029-07 | 2030-04 | 2030-10 | 2031-01 | 2031-07 |
|---|---|---|---|---|---|---|---|---|---|
| RV (km/s) | −37.0 | −24.5 | −12.7 | −1.8 | +19.1 | +30.2 | +7.3 | −24.4 | −45.1 |

Two spectra six months apart in 2027 should differ by about 12 km/s. The next periastron, when the RV
swings fastest, is 2030-11-27. G 12.1 at Dec −28° suits any southern spectrograph.

## The other lead: Row 33, through the same checks

**Gaia DR4 6905816175086865792** (Arm B rank 33, Tier B, F3), the second lead in `EXPLORE_DR4.md`.
Same script, same exploratory status: `uv run python -m gaia_dark.dr4_lead 6905816175086865792`.
Outputs: `results/explore_lead_6905816175086865792.csv` and `_rv_forecast.csv`.

A K dwarf (Teff 5070 K, logg 4.59, M_G 5.76; FLAME 0.87 M☉, 0.78 R☉, 0.36 L☉) at 300 pc, with
P 1984 d (5.4 yr), e 0.34, i 53°, K1 27.2 km/s. The companion: floor **4.7 M☉** from f_K 3.42 alone;
8.2 M☉ from K1 and the inclination, 9.0 M☉ from the astrometric orbit (K/K_pred 0.96).

| # | check | measured | |
|---|---|---|---|
| 1 | distance | GSP-Phot 286 pc (283–290) vs orbit 300 pc; the single-star parallax says 145 pc | ✓ |
| 2 | dwarf | logg 4.59 (XP), 4.44 (RVS neural net); M_G 5.76 | ✓ |
| 3 | no companion light | two stars sharing the 4.7 M☉ floor would give ~58 L☉; the system gives 0.36 | ✓ (×160) |
| 4 | no hot light | XP 5070 K vs RVS 4835 K | ≈ (235 K apart, XP the hotter) |
| 5 | RV swing | too faint for DR2 RVs; DR3 published no amplitude; DR4 70 vs the orbit's 54 km/s | ≈ (max−min carries noise at G 13) |
| 6 | pm leak | DR2 0.97, 11°; DR3 0.96, 1.0° | ✓ |
| 7 | one set of lines | fraction double-lined 0, not assumed SB2; photometry NON_VARIABLE | ✓ |
| 8 | neighbours | brightest within 20″ is 5.1 mag fainter | ✓ |
| 9 | geometry | misses the star by ≥ 950 radii | no eclipse expected |

Its scan-angle RV signal is 1.3σ (Row 23's is 3.1σ), and DR3 already saw its pull as an Acceleration9
solution. Its weak spots: the floor alone is not black-hole territory (it needs the inclination), and
rows 4 and 5 are marginal. Its strength is timing: **periastron falls on 2028-07-29**, and the orbit
predicts the RV climbing from +30 km/s in early 2027 to +77 km/s in mid-2028, then falling back to
+48 by mid-2029. That is a 47 km/s rise inside 18 months, testable sooner than Row 23.

## What this means

Two stars from the DR4 run each look like an ordinary star circling something around ten times the Sun's
mass that gives off no light, and every check we could run on Gaia's own data agrees with that. Neither
is confirmed: Gaia saw each orbit only about once, and all of this was chosen after looking, so it is
exploratory. The forecast RVs are the real test (Row 33's big swing comes in 2028, Row 23's in 2030),
and a few spectra from a professional telescope would settle both.

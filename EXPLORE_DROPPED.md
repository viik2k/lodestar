# EXPLORATORY: the 56 systems we dropped, asked again with the raw transits

Not pre-registered. On 5 December 56 systems on no DPAC list were screened out, mostly because a stellar companion could not be
excluded (`results/explore_dr4_new_candidates.csv`). "Can't tell" was read as "no", and two of them have since been
published by others as black-hole candidates (`EXPLORE_DR4.md` § Checked against the later DR4 papers). This asks each one
the question the raw transits can answer: does the light move as far as the star does? Code: `src/gaia_dark/dropped.py`.

**Sections "Method" to "Known answers" were committed before any of the 56, or of the twins, had its transits downloaded.** Seen before:
the catalogue rows, both papers, and Gaia BH2 and BH3, on which the code was debugged.

## Method

The radial velocities (DR4 `nss_two_body_orbit`) give P, e, ω, T and K1, so the visible star's own orbit is
a1 sin i = K1 P √(1−e²) / 2π in au. The raw transits show the light centre's orbit a0. Their ratio is

    R = a0 / (a1 × parallax) = 1 − β (1 + M1/M2)      β = the companion's share of the G light

- **R = 1: dark companion. R < 1: the companion shines.** Two equal stars give 0.
- Position, proper motion and parallax are solved exactly at every trial (cos i, node, R). Transit errors get a jitter that makes the
  free fit's reduced χ² one; transits beyond 4.5σ are dropped once.
- Only |R| is measurable: a reversed orbit is the same orbit with the node turned by 180°.
- Companions above ~100 M☉ are not considered (that bounds how face-on an orbit may be).

Models compared: **S** no orbit; **D** R = 1 within 2σ of K1; **F** R free; **one** the companion is one main-sequence star of the mass the
RVs demand; **pair** it is two equal ones, which is the hardest stellar case because it is fainter. For *one* and *pair* the visible star's mass is free (0.3–20 M☉), and the light comes
from Mamajek's dwarf table made 0.5 mag fainter.

Every Δχ² is the smallest over the choices that are not known: parallax zero point 0 or −0.063 mas, and G extinction as in DR4 or 1 mag
more.

## Verdict rules

1. **Luminous favoured:** χ²(D) − χ²(F) > 9 with R < 1. (Also what a wrong RV orbit would give; say so if no wobble is seen.)
2. **Dark favoured:** D not rejected, S worse by > 25, and *one* **and** *pair* both worse by > 9.
3. **Can't tell:** the rest, with the reason. "One star out, a pair not" is noted, but is not "dark".

The final verdict may be changed only by evidence from outside these fits, named in the table: an eclipse, a published orbit, a ground-based velocity.

## Known answers

1. **5880159842877908352:** the blind period (circular, 20–1,000 d, astrometry only) within 1 % of 63.317 d; a0 under D inside the paper's 90 % interval
   0.160–0.209 mas.
2. **4266094571682171136:** blind period within 1 % of 82.813 d; a0 under D within 10 % of 0.132 mas; i within 10° of 113.75°.
3. **DPAC's solid black holes with an RV orbit** (6, BH2 and BH3 among them): dark not rejected in at least 5.
4. **12 twins** (DR4 SB2 orbits, K2/K1 = 0.97–1.03, 20–600 d, G 10–14, expected dark orbit 0.1–1 mas): dark rejected in at least 10.
5. **Planted orbits** in each of the 56's own transits and errors, i = 60°: R = 1 wrongly rejected in ≤ 2 %; the 2σ interval holds the truth in ≥ 90 %.

If 3, 4 or 5 fails, no verdict from this file is used.

## Results (run 2026-12-23)

| | systems |
|---|---|
| dark favoured | **0** |
| luminous favoured | **21** (12 eclipse at the orbital period in DR4; 9 on the wobble alone; 2 on both) |
| can't tell | **35** (17 wobble seen, both fit; 13 wobble too small; 5 other, see the table) |

Full table: `results/explore_dropped.csv`. Fits, controls included: `results/explore_dropped_fits.csv`. Figure: `plots/explore_dropped.png`.

**Known answers**

1. 5880159842877908352: **pass.** Blind P 63.33 d (63.317); a0 0.191 mas (0.160–0.209).
2. 4266094571682171136: **pass like for like.** Blind P 82.72 d (82.813); i 107.8° (113.75°). The paper applies no parallax zero point;
   without one a0 is 0.131 mas (0.132). With −0.063 it is 0.155, outside the 10 % line as literally written.
3. Solid black holes: **6 of 6** keep a dark companion, all "dark favoured".
4. Twins: dark rejected in **11 of 12**. The twelfth is "can't tell".
5. Planted orbits: dark wrongly rejected in **0 of 165**. The 2σ interval holds the truth in 96 % (R = 1), 98 % (R = 0.5) and only
   **76 % (R = 0)**; 90 % over all. |R| cannot go below zero, so noise pushes a true zero up. Lower ends near 0 are too tight; no verdict uses them.
   The test also shows the reach: a companion with R = 0.5 is caught in 33 %, one with R = 0 in 58 %. **"Can't tell" is often just that.**

**What stands out**

- **460498563758448512** (once our best "survivor"): R = 0.21, luminous, from Gaia alone. LAMOST had already shown the same thing, and was not used here.
- **4156611968305726592** is in the second tier of arXiv:2612.10109's OB + black-hole list (set aside there only for P < 55 d). They fit
  a0 = 0.132 ± 0.012 mas; so do we (0.132), independently. Gaia's K1 of 124 ± 2 km/s needs 0.22 mas if the companion is dark. R = 0.52 (0.40–0.72):
  the companion shines, or Gaia's K1 is twice too large.
- **The two published candidates stay open.** 5880159842877908352 has R = 0.96 (0.78–1.33) and 4266094571682171136 R = 0.76 (0.59–1.20). Neither
  excludes a pair of stars. For the second, "dark" rests on the parallax zero point: R is 0.98 without one and 0.76 with the −0.06 mas that
  arXiv:2612.10109 also uses for stars like it.
- **Twelve more** look like those two (wobble seen, R = 1 allowed, lower end above 0.45): 5350828522636862976, 5609675068989104384, 2020131304964980992,
  5307567722242799232, 448509553389134848, 430640638318900096, 2199766353613691392, 4309152855728486272, 251157906379754496,
  5336275421121451392, 2174777963318889344, and 5865217647344332928 (whose R changes side with the zero point). They are giants bright enough to
  hide a companion. Spectra searched for a second set of lines would settle them; more astrometry of this quality would not.

**Rules tightened after the fits were seen** (each can only weaken a verdict): the RV orbit may move within its errors (`loose`; 2 of 15 luminous calls fell); R must be below 1 under both
zero points (1 fell); if neither a dark companion nor a star fits, the RV orbit is suspect (1 fell).
`explore_dropped_loose.csv` was run before the second rule: a rerun has 14 rows, without 5865217647344332928, and no verdict changes.

**Limits.** *One* and *pair* use ordinary dwarfs, so stripped or rapidly rotating stars are not covered. Eclipse calls are DR4's classification, not a
light curve read here. Ground velocities: LAMOST DR11 has 10 of the 56 at medium resolution; APOGEE DR17 has none; SDSS-V's newest release was not reachable. Papers: every
arXiv paper since 1 December that the watch lists was searched for our ids (`paper_ids.py`); three are withdrawn, and their first versions name none of the 56.

## What this means

None of the 56 is a black hole we can show. For 21, the companion is a star. For the other 35 the Gaia data cannot say, and that includes the two
systems other people have published. The method works: it keeps all six known black holes and rejects 11 of 12 pairs of ordinary stars.

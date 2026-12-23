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

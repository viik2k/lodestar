# EXPLORATORY: is our epoch-data screener still worth finishing?

Two DR4 searches appeared this month: Çetin (arXiv:2612.02630, a method frozen before DR4, with a planned first run) and OpenOrbit
(arXiv:2612.30798, a finished catalogue). This page asks what they leave for `screener.py`.

## Plan (written before any score below was computed)

Papers alone cannot say what our rule finds that Çetin's would not, so run both decisions on the same stars. Code: `explore_overlap.py`.

- **Ours, unchanged:** `sig` > 100, `chi12` < 1.5, `f_lo` > 0.274 M☉ (Δχ² = 16).
- **His, imitated with our fitter:** Δχ² ≥ 68.7 after scaling each star's errors by its own misfit; at least 40 transits; lower mass limit above
  3 M☉ at Δχ² = 2.71 with the star at 0.607 of its mass (his 2σ low), i.e. `f_lo95` > 2.08 M☉ for a 1 M☉ star. Not imitated: his exact
  bound, outlier clipping, influence veto, starlight and neighbour tests. All of those can only *remove* flags.
- **Stars:** dark 5 and 10 M☉ around 1 M☉ at 1 kpc, P = 3,000, 4,500, 6,500, 10,000 d, e uniform 0–0.9, put into real quiet and real disturbed
  hosts at G 13.5–16; then the real quiet, disturbed and sweep-target stars with nothing injected.
- **Check of the imitation:** his paper gives, for 10 M☉ at 1 kpc, 0.50 recognised at 4,500 d, 0.31 at 6,500 d, 0.19 at 10,000 d. If ours is more
  than 0.2 away at any of them, the imitation is not him and the comparison is only a guide.
- **BH3:** our lower limit from the real DR4 transits against his 30.8 M☉ (2024 file) and 32.45 M☉ (DR4 format). Published: 32.7 ± 0.8.
- **Line:** there is something left for us if, in any cell, we flag ≥ 10 % of black holes that his rule does not. Otherwise: stop.

**Changed before the run, after trying BH3 alone:** our period grid past the span steps by a factor 1.25 and jumps over BH3's answer (35.8 M☉ on
our grid, 33.6 on a grid 25 times finer), so his imitation gets a grid three times finer. Our own rule is left as it was judged.

## Answer (2026-12-23): he has the long-period black holes covered. Don't freeze a second search for them.

**Decided the same day: Finn agreed, the search is stopped.** `screener.py` stays, for checking his candidates when they are published.

**The line above was met on paper, and that is misleading.** In quiet hosts our rule flags up to 32 % of black holes that his does not. All 67 of those
are there because our mass bar is lower (0.27 against 2.08 M☉ in mass function): the data show something dark, not something heavier than 3 M☉. Put his bar
on our rule and **2 of 640** are left. I wrote the line without asking for equal bars; that was the mistake.

### What each covers

| | Çetin | OpenOrbit | ours |
|---|---|---|---|
| Stars | G 10–17, first run 100,000: 80 % by DR3–DR4 proper-motion mismatch, 20 % by RUWE; plus 5,000 DR3 accelerations | every star with ≥ 13 transits; 433 M fitted | ~1,360 above BH3 by proper-motion change in km/s, DR3 parallax/error > 10 |
| Periods | 100–100,000 d | searched to 10,000 d, but 39 % found at 2,000–2,500 d and **5 % at 3,000–4,000 d**; poor long ones flagged | 50 d to 12 spans (~22,000 d) |
| Answer | lower mass limit, proven per orbit shape; true mass below it ≤ 2.1 % of the time in any bin | an orbit | smallest mass function that fits; **not a true limit, see below** |
| Significance | Δχ² ≥ 53, 68.7 for the DR4 run | a0/σ > 5, plus scan-angle, alias and leave-one-out tests | `sig` > 100 |
| False alarms | 0 of 61,500 simulated stars ≥ 53; control stars and sign-flip test on the real data before the scan | ~94 % pure for new orbits, checked with velocities | 0 of 62 sweep targets, 2 of 186 disturbed, 0 of 218 quiet |
| Bad fits | scales the errors up | rejects | rejects (`chi12` < 1.5) |
| Starlight, dust, neighbours | tested | tested | not tested |

Our `sig` > 100 is the stricter threshold of the two, but it was never tied to a false-alarm rate. His was.

### Same stars, both rules

Fraction flagged, 40 systems a cell, 1 M☉ star at 1 kpc (binomial error up to 0.08; cells share 77 quiet and 65 disturbed host stars):

| host | M2 | P (d): 3,000 | 4,500 | 6,500 | 10,000 |
|---|---|---|---|---|---|
| quiet | 10 M☉ | ours 0.85, his 0.95 | 0.80, 0.68 | 0.38, 0.40 | 0.32, 0.18 |
| quiet | 5 M☉ | 0.85, 0.60 | 0.55, 0.25 | 0.28, 0.30 | 0.18, 0.20 |
| disturbed | 10 M☉ | 0.15, 0.95 | 0.12, 0.57 | 0.10, 0.52 | 0.00, 0.32 |
| disturbed | 5 M☉ | 0.12, 0.80 | 0.08, 0.48 | 0.08, 0.28 | 0.02, 0.35 |

- **The imitation is close enough:** his paper has 0.50 / 0.31 / 0.19 where it gives 0.68 / 0.40 / 0.18 (line: within 0.2).
- **He would download our stars anyway.** On 73 complete chunks of our sky sample his 80,000-star ranking holds 20 of our 23 above BH3 (an upper bound), and
  BH3 itself ranks about 1,200th. 27 chunks cut at ESA's row limit are left out; they are the crowded ones.
- **He finds black holes in messy stars, we don't**: 28–95 % against 0–15 %. That is the price of our fit cut.
- **What the fit cut buys:** with nothing injected, the imitation flags **43 of 62** sweep targets and 10 of 186 disturbed stars; ours 0 and 2. Most of those 62 fit no
  orbit at all (reduced χ² in the hundreds), and scaling the errors does not remove them. His clipping, influence veto and vetting are not imitated and may well
  catch them. If they do not, his first run will be full of broken solutions, and a plain fit-quality cut is the fix.

### BH3, and a fault in ours

| lower limit on M2, star 0.76 M☉ | M☉ |
|---|---|
| Çetin, 2024 file / DR4 format | 30.8 / 32.45 |
| ours as the rule uses it (Δχ² = 16) | 32.9 |
| ours at his Δχ² = 2.71 | 34.9 |
| published | 32.7 ± 0.8 |

**`f_lo` is not the lower limit `EXPLORE_SCREENER.md` calls it.** At his setting it lands above the published mass. Two causes, one tested: our trial periods step by a factor
1.25 past the span and jump over the answer (a grid 25 times finer brings 35.8 down to 33.6, with a 0.03 mas floor). The rest I think comes from keeping only the best orbit at each
period and using the fitted parallax rather than its upper end; he scans every shape. The flags hardly change (the bar is 0.27, not 30), but no mass from `f_lo` should be quoted.

### What to do instead

1. **Drop the frozen long-period search** (iteration 2 and its plan). It would find a subset of his list, later, with a weaker limit.
2. **Keep `screener.py` as a check on other people's lists.** When his candidates appear, run ours: does an orbit fit at all? That is the one thing ours does that his paper does not.
3. **What is really open:** stars brighter than G = 10, which his run skips and where OpenOrbit is weak past ~2,500 d; and dark companions of 1–3 M☉ on long orbits, which his
   3 M☉ bar throws away by design. Ours flags them, but it cannot tell a neutron star from a white dwarf or a faint star, so that needs a starlight test first.

**How steady these numbers are.** A full rerun after 146 more random stars were cached gives each fit another random seed: 1 of 640 instead of 2, 40 of 62 instead of 43, cells of the table
move by up to 0.05, and the answer is the same. On the original star set, 79 sampled rows (every 16th) come back identical.

**Limits.** One star type at one distance; his rule is imitated with our fitter; "disturbed" hosts are our own calibration set. Exploratory throughout.

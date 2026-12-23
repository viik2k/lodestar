# EXPLORATORY: the epoch-data screener, iteration 1 (ROADMAP.md §4.2)

Not pre-registered (no FREEZE entry). This is the first of the two development iterations the stop rule allows. The plan
below was committed before any injection or calibration star was scored. Seen before writing it: the score on the three
known black holes (f_lo = 9.1, 8.5, 31 M☉ for BH1, BH2, BH3).

## Idea

A period past DR4's span cannot be measured, so do not ask for the orbit. Ask: **what is the lightest dark companion
that still explains the transits?** For each trial period (50 d to 12 spans) fit the best Kepler orbit, take its mass function
f = (a0/ϖ)³/P² = M2³/(M1+M2)², and keep the smallest f among all orbits within Δχ² = 16 of the best (χ² rescaled if
the best fit is poor). That is `f_lo`. Around a 0.8 M☉ star a dark 0.6 M☉ gives f = 0.11, 1.4 M☉ 0.57, 3 M☉ 1.9, 5 M☉ 3.7,
33 M☉ 31. Light from the companion only lowers f. Code: `screener.py` (method), `screener_run.py` (this test).

## Test

- **Hosts:** the quiet calibration stars (`EXPLORE_EPOCH.md`): real transit times, angles, errors and noise. Each star, quiet,
  disturbed or random, is in the train or the test half by the last bit of a hash of its id.
- **Noise floor** per G bin: set on the train quiet stars so their median 5-parameter reduced χ² is 1.
- **Injected** into a host's transits, at the host's own parallax: star 0.8 M☉, dark companion 0.6, 1.4, 3, 5, 10, 20, 33 M☉;
  P log-uniform over 1,000–30,000 d; e uniform 0–0.9; isotropic; random phase.
- **BH3 twins:** BH3's P, e and a0 in AU, random phase and orientation, (a) at the host's parallax, (b) at BH3's 1.69 mas.
- **Contaminants:** the disturbed and random real stars, nothing injected.

**Rule-based screener:** flag if `sig` > 100, `chi12` < C and `f_lo` > F. C and F are chosen on the **train** half only: the pair that
flags at most 1 % of train disturbed stars and recovers most train injections with M2 ≥ 5 M☉.
**ML screener:** gradient-boosted trees on the same features, trained on the train half (positives M2 ≥ 5; negatives lighter injections,
real disturbed, random and quiet), threshold at the same 1 %. It has to beat the rule to be worth having.

## Reading, fixed now (test half only)

- **Pass:** ≥ 50 % of BH3 twins (b) recovered with ≤ 2 % of real disturbed stars flagged.
- **Strike one:** < 30 %. In between: say so, and say what limits it.
- Reported whatever happens: recovery against P and M2, twins (a), the flag rate on each kind of real star, the cheap screen's 19 % alongside.

Known limits going in: real disturbed stars are assumed not to be black holes; the hosts are quiet stars, so an injected system never
carries a second problem (crowding, an inner binary); Gaia's own rejection of large residuals is not modelled.

## Results: iteration 1 (run 2026-12-23): PASS on the line set above, with doubts

328 stars with epoch data at the cut-off for this run (`results/explore_screener_iter1_ids.txt`); 4,000 injections. Gaia's quoted epoch
errors are good: quiet stars need a floor of 0.000–0.027 mas per transit. Chosen on the train half: `chi12` < 1.5, `f_lo` > 0.274 M☉.

| test half | rule | ML | n |
|---|---|---|---|
| **BH3 twins, random phase, at 1.69 mas** | **84 %** | **98 %** | 313 |
| BH3 twins at the host's own parallax | 77 % | 97 % | 326 |
| injected M2 ≥ 5 M☉, P 5,477–9,655 d | 16–58 % | 69–88 % | |
| injected M2 ≥ 5 M☉, P 17,019–30,000 d | 3–8 % | 24–45 % | |
| real disturbed stars flagged | 1.4 % (1) | 1.4 % (1) | 69 |
| real quiet stars flagged | 0 | 1.1 % (1) | 94 |

The cheap proper-motion screen put 19 % of BH3 twins above BH3's own score. (A different bar, so a guide only.)

**Doubts, and what would settle them.** 1 of 69 is a weak limit (95 %: up to 7.8 %). The ML flagged a quiet star with no signal
(`sig` = 37), so it may be reading the host rather than the orbit: every injection sits in a quiet star, every contaminant does not. And the
disturbed set was chosen with Δv_t < 10 km/s, which leaves out the big movers the screener would really be pointed at.

## Attack on iteration 1: plan (written and committed before any of these stars was scored or fetched)

Nothing is retuned: the thresholds and trees above are applied as they are. Code: `screener_attack.py`.

1. **Fresh stars:** calibration stars that arrived after the iteration-1 cut-off. Test half + fresh disturbed stars together: is the flag rate
   still ≤ 2 %? Reported with a Wilson 95 % interval.
2. **The real target population:** the 68 stars above BH3 in the 5 % sample (`results/explore_screen_tail_fixed.csv`). **This changes a rule above:**
   those 68 are read now, as a development field, and are out of the judged DR4 run for good. The other 95 % of the sky stays unread. Line:
   ≤ 10 % flagged = a full-sky list short enough to follow up (~136 of ~1,360); more = the screener does not do its job there.
3. **BHs in messy stars:** BH3 twins (at BH3's parallax) and M2 ≥ 5 injections put into the *disturbed* test and fresh stars. If the ML's recovery falls
   by more than half against quiet hosts, its 98 % is a property of the hosts, not of the method.
4. **Ablation:** the ML retrained without `chi5`, `chi12`, `n`, `g`, `plx_used` (everything that can identify the host).
5. **Known answers:** Gaia BH1, BH2, BH3 themselves through both.

![recovery](plots/explore_screener.png)

## Results: attack (run 2026-12-23)

Real stars flagged (nothing retuned):

| | rule | ML | ML without host features |
|---|---|---|---|
| **sweep's real targets (68; 66 have epoch data, 62 with ≥ 25 transits)** | **0 / 62** (95 %: < 5.8 %) | **49 / 62 (79 %)** | 41 / 62 (66 %) |
| disturbed, test + fresh | 2 / 161 = 1.2 % (0.3–4.4 %) | 3.1 % (1.3–7.1 %) | 1.9 % (0.6–5.3 %) |
| quiet, test + fresh | 0 / 198 (< 1.9 %) | 1.0 % | 0.5 % |
| Gaia BH1, BH2, BH3 | 3 / 3 | 3 / 3 | 2 / 3 (misses BH1) |

Injected black holes recovered:

| | rule | ML | ML without host features |
|---|---|---|---|
| BH3 twins, quiet hosts | 84 % | 98 % | 94 % |
| BH3 twins, **disturbed** hosts | **7 %** | 72 % | 86 % |

1. **The ML screener fails** its ≤ 10 % line by a wide margin. The big movers are broken solutions of a kind it never saw in training, and it calls them
   black holes. Its 98 % is not usable. Dropping the host features does not help: the training set lacked the right contaminants.
2. **The rule passes** every line. Why it works: a real orbit fits, a broken solution does not. No Kepler orbit fits 56 of the 62 targets (reduced
   χ² > 10; 46 of them > 100). So the epoch data say most of what outranks BH3 in the cheap screen is not orbital motion of one star at all.
3. **The rule's price:** it asks for a clean fit (χ² < 1.5), so a black hole in a star with any second problem is lost, 93 % of the time. BH3 itself
   passes with 1.38, so the cut is close to losing the real one: bright stars need a larger noise floor or a looser cut.
4. **Looser cuts, looked at after the fact (does not count):** `chi12` < 2 keeps 89 % of twins and 11 % in disturbed hosts, flagging 0 / 62 targets and
   3 / 161 disturbed; < 5 gives 93 % and 32 %, 3 / 62 and 15 / 161.

**Against the moonshot's stop rule:** not triggered. The rule recovers well over half of BH3-like systems at BH3's signal, for clean stars.
Useful range: ≥ 10 M☉ to about 6,000–9,000 d, ≥ 3 M☉ to about 4,000 d; past ~17,000 d nearly blind (3–8 %).

**Limits.** The curve's error bars treat injections as independent, but they share 94 host stars. The threshold f_lo > 0.27 M☉ lets white dwarfs and neutron
stars through at short periods (1.4 M☉: 94 % at 1,000–1,763 d), so a flag means "dark and at least this heavy", not "black hole". And 0 of 62 still allows up to ~80 of the ~1,360.
Even 1.2 % would be far too many over all disturbed stars in the sky: this is a second stage for a shortlist, not a whole-sky search.

## Compared with others (2026-12-23, `EXPLORE_OVERLAP.md`)

Çetin (arXiv:2612.02630) and OpenOrbit (arXiv:2612.30798) were read and Çetin's rule run beside ours. **Çetin covers the long-period black holes; the advice is
not to do iteration 2.** At the same mass bar ours adds 2 of 640. **Correction:** `f_lo` is not a true lower limit: at Δχ² = 2.71 it puts BH3 at 34.9 M☉, above the published
32.7 (coarse period grid, best orbit only). The flags above stand; masses from `f_lo` should not be quoted.

## For iteration 2 (the last one the stop rule allows; on hold, see above)

- Contaminants from the real target population in training, and a **fresh** field to judge on: the 62 above are now used up.
- A brightness-dependent noise floor (BH3 at 1.38 against a cut of 1.5), and a looser fit cut chosen on training data only.
- Decide whether ML earns its place at all: it has to beat the rule on the fresh field, not on injections.
- Then the frozen plan, for Finn's merge.

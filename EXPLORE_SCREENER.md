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

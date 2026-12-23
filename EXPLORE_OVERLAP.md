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

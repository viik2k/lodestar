# EXPLORATORY: which DR3 orbits survive DR4 (ROADMAP.md §3, first step)

**Not pre-registered.** Every bin, label and cut here was chosen by the agent for this look; none was
frozen first, so under AGENTS.md all of it is exploratory. Nothing here changes a verdict in
`comms/log.md`, and no frozen file was touched: `src/gaia_dark/survival.py` imports `dr4.py`, `m1.py` and
`m2.py` and changes nothing in them.

Run: `uv run python -m gaia_dark.survival` (first run ~1.5 h: ESA aborts anonymous jobs at 60 s, so the
query runs in 100 sky chunks, halving any that time out; chunks cache to `data/explore_survival_chunks/`).
Outputs: `results/explore_survival_bins.csv`, `results/explore_survival_armB_dr3.csv`,
`plots/explore_survival.png`, and the per-orbit table `data/explore_survival.csv` (gitignored, 30 MB).

## What was done

- **Input:** all 168,065 DR3 astrometric orbits (134,598 Orbital, 33,467 AstroSpectroSB1), from the cached
  VizieR I/357 tables `m1.load_orbits()` reads.
- **DR4 side:** one ADQL join on ESA's archive, per sky chunk: DR3 orbit → `gaiadr4.dr3_neighbourhood` →
  DR4 `nss_two_body_orbit`, `nss_acceleration_astro` and `all_source_astrometry` (RUWE).
- **Match:** the frozen `dr4.pick_match` (nearest DR4 neighbour, rejected if |ΔG| > 0.3 mag).
- **Outcome** for each DR3 orbit, best first:
  - `orbit`: the DR4 star has an Orbital or AstroSpectroSB1 solution (Arm A/B's `KEEP4`);
  - `other_two_body`: only other NSS types (SB1, OrbitalPoorlyConstrained, OrbitalAlternative, ...);
  - `acceleration`: an acceleration solution only;
  - `single_star`: matched, no NSS solution at all;
  - `no_match`: no acceptable DR4 neighbour.
- **Same period:** `orbit` and the DR4 period agrees under Arm A criterion 2 (within 10 % if P_DR3 < 1038 d,
  else 25 %). Where a star has several DR4 orbit rows, the one closest in period is used.

## Known-answer checks (asserted in the code; all pass)

- Gaia BH1 and BH2 come back as DR4 orbits with the DR3 period, as Arm A found on release night.
- Rank 19 (4467000291193143808) has no DR4 orbit, as Arm A found.
- Gaia BH3 has no DR3 orbit, so it is not in the table.
- The DR3 → DR4 matches equal release night's (`results/dr4_neighbourhood.csv`) for every star there.
- Completeness: all 168,065 DR3 orbits appear in the query output (0 missing; 1 has no DR4 neighbour).
- The Arm-B-like subset (parallax > 0, ϖ/σ > 5, f > 0.5 M☉, Orbital/AstroSpectroSB1) has 371 rows, the
  same 371 DR3 gave the rehearsal of Arm B.

## Results

| DR3 type | n | DR4 orbit | same period | other NSS | acceleration | single star | no match |
|---|---|---|---|---|---|---|---|
| all | 168,065 | 94.2 % | 86.2 % | 2.3 % | 0.2 % | 3.2 % | 0.1 % |
| Orbital | 134,598 | 94.2 % | 85.0 % | 1.8 % | 0.3 % | 3.7 % | 0.1 % |
| AstroSpectroSB1 | 33,467 | 93.9 % | 90.9 % | 4.6 % | 0.0 % | 1.4 % | 0.1 % |

![survival](plots/explore_survival.png)

**The counts show structure** (per-bin numbers in `results/explore_survival_bins.csv`):

- **Significance mostly decides the period, not whether an orbit exists.** For Orbital, DR4 has an orbit
  for 93–96 % in every significance bin. But the period agrees for 67 % at significance 5–10 and 95 % at
  50–100. (For Orbital, DR3's `significance` *is* a0/σ(a0), so those two panels are the same test.)
- **Goodness of fit > 10 is where orbits vanish.** DR4 has an orbit for 86 % of those Orbital rows (9 % come
  back as single stars) and 76 % of AstroSpectroSB1 rows (19 % come back as other NSS types). Below 10 the
  rate is flat at 91–96 %.
- **Short periods vanish, long ones change.** Orbital with P < 0.25 × 1038 d: about 14 % get no orbit (9 %
  single stars). P > 1038 d: the orbit usually returns, with a different period (56–62 % agree at P > 2 × 1038 d).
- **RUWE barely matters** once a star has a DR3 orbit (83–92 % same period across all RUWE bins and both types).

## DR3 periods past the span are biased short (checked 2026-12-19, exploratory)

`uv run python -m gaia_dark.survival_period` (reads the cached tables, no query) →
`results/explore_survival_period_bias.csv`. For the 158,242 DR3 orbits that came back as DR4 orbits, it
compares P_DR4 / P_DR3 and the pull (P_DR4 − P_DR3) / √(σ²_DR4 + σ²_DR3), **binned by the DR4 period**.

Why DR4's period and not DR3's: DR4's errors are 0.3–2 % against DR3's 1–19 %, so DR4 is close to the truth.
Binning on the noisy DR3 value makes regression to the mean look like a bias at both ends. Binned by P_DR3,
the ratio falls below 1 past 1.25 × 1038 d. That was the artefact, and it vanishes once binned by P_DR4.

| P_DR4 / 1038 d | n | median P4/P3 | IQR | median pull | pull > +3σ | pull < −3σ | same period (crit. 2) |
|---|---|---|---|---|---|---|---|
| < 0.25 | 18,558 | 1.000 | 0.997–1.003 | −0.03 | 2.7 % | 3.0 % | 99.8 % |
| 0.25–0.5 | 39,080 | 1.000 | 0.993–1.006 | −0.07 | 2.6 % | 3.0 % | 99.9 % |
| 0.5–0.75 | 57,102 | 1.000 | 0.990–1.011 | +0.05 | 4.1 % | 2.3 % | 98.2 % |
| 0.75–0.9 | 18,162 | 1.004 | 0.977–1.034 | +0.15 | 8.2 % | 0.7 % | 89.3 % |
| 0.9–1.0 | 7,840 | 1.023 | 0.977–1.088 | +0.42 | 12.7 % | 0.3 % | 77.8 % |
| 1.0–1.1 | 5,197 | 1.058 | 0.989–1.157 | +0.80 | 18.1 % | 0.2 % | 61.4 % |
| 1.1–1.25 | 4,597 | 1.124 | 1.010–1.262 | +1.23 | 25.9 % | 0.2 % | 57.0 % |
| 1.25–1.5 | 3,792 | 1.256 | 1.041–1.451 | +1.96 | 37.3 % | 0.1 % | 48.3 % |
| 1.5–2 | 2,594 | 1.475 | 1.085–1.795 | +2.89 | 48.8 % | 0.0 % | 35.2 % |
| ≥ 2 | 1,320 | 1.779 | 1.192–2.405 | +2.93 | 48.9 % | 0.0 % | 26.5 % |

- **Verified, as far as DR4 is the truth:** when the real period (DR4's) is past ~0.9 × the DR3 span, DR3
  underestimated it, by a median of 6 % at 1.0–1.1 × and 78 % beyond 2 ×. The pulls go one way only (≤ 0.3 %
  below −3σ, up to 49 % above +3σ), so DR3's quoted period errors do not cover it.
- **Control:** below 0.5 × the span, the pulls are centred on zero and symmetric (asserted in the code).
  Their tails (2.6–3.0 % beyond 3σ each side, against 0.13 % for a Gaussian) say the combined errors run a
  little small, but not in one direction.
- **What it does to Lodestar:** of the 342 Arm-B-like rows that came back as DR4 orbits, 81 failed criterion
  2. 67 of those came back longer, and 63 have P_DR4 > 0.9 × 1038 d. Same-period agreement is 88.9 % for
  P_DR4 ≤ 0.9 × the span and 65.0 % above it. So most of Arm B's "different period" losses are this bias,
  not wrong orbits, and criterion 2's 10 % window (for P_DR3 < 1038 d) is too tight near the span. Nothing
  frozen changes. DR4's own periods past *its* span (~2,000 d) will carry the same bias, and DR4 > 2 × 1038 d
  is already past it, so the last row is a lower limit.
- **Not checked:** whether a0, and so the mass function, is biased with it (that needs DR4's Thiele–Innes
  constants, which the cached query did not fetch).

## Arm B's expected false-positive rate (the number ROADMAP.md §3 asked for)

The 371 DR3 rows that Arm B's input filter keeps (the high-f end, where noise fits live):

- 342 come back as DR4 orbits (**92.2 %**). The other 29 (**7.8 %, 95 % Wilson interval 5.5–11.0 %**) are
  14 single stars, 13 other NSS types, 1 acceleration solution and 1 with no match.
- Only 261 (**70.4 %**) come back with the same period.
- The whole catalogue loses 5.8 %, so the high-f end loses orbits only slightly more often.

How to read it, with its limits:

- On DR3, **roughly 1 in 13 orbits Arm B would take in had no DR4 orbit at all.** For DR3-only candidates,
  that is the false-positive rate to expect from the orbit itself, before any mass or RV check.
- It is an **upper bound on "spurious"**: an orbit can drop out of DR4 for pipeline reasons (a different
  model won, the star was reclassified) while the binary is real.
- It is a **lower bound on "wrong"**: a further 22 % come back with a different period, which changes f.
- It **does not carry over to DR4's own orbits**. DR4 has about twice the epochs, so its orbits should fail
  less often. The real test of DR4 orbits needs DR5.

## Survival classifier: the plan, written before training (2026-12-19)

Exploratory under AGENTS.md: it trains on DR4 outcomes, so no result here is pre-registered in the
`comms/log.md` sense. The plan is still committed before any model is fitted, and the commit that adds this
section is the record. Whatever the result, it is reported as it comes out.

- **Question:** can DR3-only numbers predict whether a DR3 orbit comes back in DR4, better than the best
  single DR3 column can?
- **Rows:** the 168,065 DR3 orbits in `data/explore_survival.csv`, one per (source, solution type).
- **Primary label:** `lost` = no DR4 Orbital/AstroSpectroSB1 solution (5.8 %). **Secondary:** `lost_P` = lost
  or a different period under criterion 2. The secondary label carries the period bias above, so it is
  reported but not judged.
- **Features (DR3 only, 13):** solution type, P / 1038 d, σP/P, eccentricity, a0, a0/σ(a0), significance,
  goodness of fit, efficiency (`eff`), number of along-scan points (`NAL`), RUWE, G mag, parallax/σ, and
  mass function f. No DR4 column, and no transforms (trees don't need them).
- **Split:** by sky, so neighbours in the scanning law don't leak. Fold = HEALPix level-2 pixel
  (source_id // (2^35 · 4^10)) mod 5, giving 5 folds of about 33,000 rows each. **Fold 0 is the test set**, scored once.
  Folds 1–4 train it. The same model is refit on each of the 5 folds in turn, giving out-of-fold scores for
  every row and a spread across folds. Those are reported, not used to choose anything.
- **Model, fixed now and not tuned:** scikit-learn `HistGradientBoostingClassifier(learning_rate=0.05,
  max_iter=500, early_stopping=True, validation_fraction=0.1, random_state=0)`. Early stopping uses
  training rows only.
- **Metrics on fold 0:** ROC AUC, average precision (AP) for `lost` (chance = the base rate), and Brier score.
- **Baselines:** the ROC AUC of each of the 13 features alone. The direction is picked on the training folds,
  and the best one is the baseline.
- **Success line:** **useful** if the classifier's fold-0 AUC beats the best single feature by ≥ 0.02,
  otherwise **no better than one column**. Both are results.
- **Also reported:**
  - the mean out-of-fold P(lost) of the 371 Arm-B-like rows, against their observed 7.8 % (a calibration
    check where it matters);
  - permutation importance on fold 0;
  - the out-of-fold scores of the M2 shortlist stars (`results/m2_candidates.csv`), as information only.
- Run: `uv run --with scikit-learn python -m gaia_dark.survival_clf` (scikit-learn is not a project
  dependency; `--with` keeps the lockfile untouched).

## Survival classifier: results (2026-12-19, exploratory, run once as planned)

`uv run --with scikit-learn python -m gaia_dark.survival_clf` (34 s on CT124) → `results/explore_survival_clf_*.csv`.
It is the plan above, unchanged. Two things in the plan were off. It says "13 features" but lists 14, and
the 14 were used. Fold 0 has 36,879 rows, not "about 33,000".

| label | fold-0 base rate | AUC | AP | Brier | best single feature (AUC) | other folds' AUC | verdict |
|---|---|---|---|---|---|---|---|
| `lost` (no DR4 orbit) | 5.95 % | **0.787** | 0.276 | 0.0496 | P / 1038 d (0.633) | 0.769–0.790 | **useful** |
| `lost_P` (lost or new period) | 13.95 % | **0.848** | 0.522 | 0.0888 | σP/P (0.707) | 0.844–0.850 | **useful** |

- **It beats one column by a lot:** +0.15 AUC on `lost`, against a line of +0.02. The fold spread
  (0.769–0.790) is small next to that margin, so the gap isn't one lucky patch of sky.
- **What it uses (permutation importance, AUC drop):** P / 1038 d 0.153, goodness of fit 0.107, G mag 0.044,
  NAL 0.017. Everything else is below 0.014. Significance and a0/σ(a0) add almost nothing once those are in,
  which matches the counts above: significance decides the period, not whether the orbit exists.
- **Calibration where Lodestar cares:** the 371 Arm-B-like rows have a mean out-of-fold P(lost) of 0.077,
  against an observed 0.078. For P(lost_P) it is 0.262 against 0.296.
- **The M2 shortlist (information only, out-of-fold):** rank 19, the one DR4 dropped, scores P(lost) =
  **0.76**. Ranks 26 and 28, which survived, score 0.17 and 0.04. One star is an anecdote, not a test. But
  DR3-only numbers flagged the shortlist's failure well before DR4 did.
- **Limits:** `lost` can mean a pipeline choice, not a fake orbit (see Arm B above), and `lost_P` carries the
  period bias. A score trained on DR3 → DR4 says how much to trust a DR3 orbit. Applied to DR4 orbits, it
  predicts DR5 survival only loosely: DR4 has twice the epochs, so its scale will be off.

## What this means

Gaia DR4 brought back about 94 % of DR3's orbits, and 86 % with the same period. The ones that vanished are
mostly badly fitting, very short-period or near the edge of what DR3 could see. A model on DR3's own
numbers picks them out (AUC 0.79), and it would have flagged the one shortlist star DR4 dropped. Many of the
"different period" cases are not wrong orbits: DR3 measured periods longer than its 34-month window too
short, by a median of 26 % at 1.25–1.5 × and 78 % beyond 2 ×, so the period check is stricter than it should
be there.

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

**An "I think", not verified: DR3 periods near the baseline look biased short.** 13,370 orbits come back
with a period outside criterion 2. 11,273 of them (84 %) had DR3 P between 519 and 1038 d, and the median
P_DR4 / P_DR3 over all 13,370 is 1.24 (quartiles 1.13–1.45). That is what a 1038 d window fitting an orbit
about as long as itself would do. Not yet checked: the ratio as a function of P_DR3 / 1038 d, or against
DR4's period errors. If it holds, Arm A's 10 % period window is tight for DR3 orbits of 500–1038 d.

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

## Not done yet

- The classifier on DR3-only features (ROADMAP.md §3, second half). The structure above says it is worth
  doing. Its train/test split and metric must be written down before training.
- The P_DR4 / P_DR3 bias check above.

## What this means

Gaia DR4 brought back about 94 % of DR3's orbits, and 86 % with the same period. The ones that vanished are
mostly low-significance, badly fitting or very short-period. For the black-hole hunt, on DR3 about 1 in 13
of the heavy-companion orbits Arm B starts from was not real enough to come back. Nearly 1 in 3 came back
with a different period, so a DR3-only mass is shakier than the orbit catalogue makes it look.

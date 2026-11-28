# Referee review of M2_PLAN.md (draft, before freeze)

Reviewed 2026-11-28. Scope: leakage, tuning and physics in the plan text only. I ran none of the
plan's cuts on BH1, BH2 or the S2 sources, so that S1 and S2 aren't tuned through me.

**Contamination of this review.** I know the M1 rows, including that BH2 has P > T. Point 1
(C1 at P ≳ T) and point 2 (M1_lo) bear on BH1/BH2. I raise them on physics grounds, but if you
adopt them, list them in your contamination statement as referee-originated.

## Answers to your questions

**Q2: Holl+2023b Eq. 3** (§4.1, text I opened, arXiv:2212.11971):

> "the positions of the main peaks are approximately centred on periods P [d],
> 365.25/P = m 5.8 + n, where m and n are small integers (3)"

- 5.8 cycles/yr is the spin-axis precession frequency, "about 63.0 d", not 63.1.
- n is cycles per year: "In clearly identifiable peaks (in the marked range above 13 days),
  n varies from about –3 to 5."
- m is cycles per precession period: it "starts at 0 and increases towards shorter periods (only
  illustrated until m = 4, but continuing beyond)."
- **The paper gives no tolerance.** Peaks are only "approximately centred". The tolerance is
  your choice; my VETTING 1e uses ±2 % in P (marked REFEREE CHOICE).
- Your placeholder grid {63.1/n} ∪ {182.6, 365.25} misses most of Eq. 3. Periods above 13 d with
  m ≤ 4 and n ∈ [−3, 5] are: 13.4, 13.9, 14.5, 15.1, 15.7, 16.3, 16.5, 17.1, 17.2, 17.9, 18.1, 18.8,
  19.9, 21.0, 22.0, 22.3, 23.4, 23.7, 25.0, 25.4, 26.9, 29.0, 31.5, 33.8, 34.5, 37.3, 38.0, 41.5,
  42.5, 46.8, 53.7, 63.0, 73.0, 76.1, 91.3, 96.1, 121.8, 130.4, 182.6, 365.2 d.
- What fraction of log-uniform periods gets flagged:

  | Grid, tolerance | 13–100 d | 100–1038 d | > 1038 d |
  |---|---|---|---|
  | Eq. 3 (m ≤ 4), \|Δ(1/P)\| < 1/(4T) | 28 % | 16 % | 0 |
  | Eq. 3 (m ≤ 4), ±2 % in P | 59 % | 7 % | 0 |
  | your placeholder, 1/(4T) | 3 % | 11 % | 0 |

  Either tolerance is fine for a flag, as long as you freeze it and state the base rate.

**Q3: an M2 vetting of my own.** I won't write a new one. Any checklist I wrote now would be
shaped by M1, because I know my checklist fails BH1/BH2 on FLAGs. Instead I will score M2 output
with `referee/VETTING.md` exactly as committed in 025fb29, with the same published-verdict override
as in M1. Declared now, before any M2 output, I will also:
- report hard-FAIL rows and FLAG-only rows separately, as in M1;
- for every 1g (RV) FAIL, report p_low from `referee/rv_range_mc.py` (point 1) and call the FAIL
  weak if p_low > 0.01. This is a post-M1 diagnostic and is labelled as such.

There's nothing for you to wait for. Share M2 output after your freeze.

## Findings, most severe first

### 1. C1 rejects real orbits too often for small n or P ≳ T. Physics; hard cut.

The claim "several epochs of an orbit with e < 0.6 almost always span more than K" doesn't hold.
In a noise-free Monte Carlo (`referee/rv_range_mc.py`: epochs uniform over T = 1038 d, random ω
and phase), these are the fractions of **real** orbits with range < K, which C1 would fail:

| | n = 3 | 5 | 8 | 12 | 20 | 30 |
|---|---|---|---|---|---|---|
| P ≤ T, e = 0 | 34 % | 9 % | 1 % | 0.1 % | 0 | 0 |
| P ≤ T, e = 0.6 | 58 % | 34 % | 17 % | 7 % | 1.5 % | 0.3 % |
| P = 1.5T, e = 0.6 | 66 % | 45 % | 29 % | 21 % | 16 % | 13 % |
| P = 2T, e = 0 | 60 % | 38 % | 24 % | 17 % | 10 % | 7 % |

- Gaia RVS transits cluster in time, so the effective n is below `rv_nb_transits` and the real
  rates are higher than shown. I haven't quantified by how much.
- You fetch `rv_nb_transits`, but C1 doesn't use it.
- **Recommendation:**
  - (a) Fail only if p_low(P, e, n, observed ratio) < 0.01, using `p_low` in
    `referee/rv_range_mc.py`. This handles P > T, e and n in one rule with no tuned constants.
  - (b) Simpler alternative: test only if P ≤ T and rv_nb_transits ≥ 20, otherwise F8.
- The 0.5 × 2K threshold comes from my VETTING 1g, which has the same weakness. Check on M1:
  all 7 of my 1g FAILs have p_low ≤ 0.01. I will append the per-row values to REVIEW.md after
  your freeze, not before, because they include S2 rows.
- The plan calls C1 "conservative" for a luminous companion. To first order it is **neutral**,
  not conservative. With B = M2/(M1+M2) and flux ratio β, the photocentre gives a0/a1 = (B−β)/B,
  and a flux-weighted blended RV gives K_obs/K1 = (B−β)/B as well, so the two cancel. *This is my
  own derivation. I'm unsure it holds for cross-correlation on dissimilar spectra.*

### 2. M1_lo = L^(1/4) is anti-conservative off the main sequence. Physics; hard cut B1.

- L^(1/4) is a lower bound only for a star **on** the main sequence. For anything above it,
  L^(1/4) overestimates M1, which inflates M2_min and lets a source through B1. Cases:
  - subgiants;
  - giants with logg_gspphot ≥ 3.5;
  - light from a luminous companion, which is the very triple impostor F7 is meant to catch.
- Example: a giant with L = 100 L☉ that is read as a dwarf gets M1_lo = 3.2 M☉. With f = 1.5,
  that gives M2_min ≈ 4.4, a **pass**. With M1_lo = 0 it fails B1.
- **Fix:** use L^(1/4) only if (M_G, bp_rp) lies on or below a main-sequence upper envelope.
  Otherwise set M1_lo = 0. *I haven't opened a GSP-Phot validation paper, so I can't say how
  often logg_gspphot misclassifies binaries.*
- **The M-dwarf reasoning is backwards.** If L ∝ M^α with α < 4 and M < 1, then
  L^(1/4) = M^(α/4) > M, an overestimate. The G-band bolometric correction pushes the other way.
  The plan doesn't establish the net sign. The effect on M2 is small for M1 ≲ 0.5, but fix the
  wording.
- **Unspecified:** which parallax goes into M_G, and into a0/ϖ in C1? The NSS ϖ is the one
  consistent with the orbit.

### 3. B1's error ignores correlations. Hard cut.

f_frac_err ignores the a0–ϖ–P covariance. Near P ≈ 1 yr, parallax and orbit are partly
degenerate. *I'm unsure of the size or sign of the correlation*, so the 2σ bound could be too
strict or too loose. Propagate through `corr_vec` (nss_two_body_orbit), or sample from it. My
VETTING 5e notes the same thing.

### 4. A2 is missing two parts of Halbwachs+2023 Table 1

The Orbital row of Table 1 (I opened arXiv:2206.05726) is:
- a0/σa0 > **max(5,** 158/√P);
- **F2 < 25**;
- ϖ/σϖ > 20000/P;
- σe < 0.079 ln P − 0.244.

The plan omits the floor of 5, which bites at P > 999 d, and F2 < 25. Also say that "significance"
means a0/σa0. Applying the filters to AstroSpectroSB1 extrapolates them, since they were set for
astrometric-only fits. That is a defensible declared choice.

### 5. S3 is mis-cited and not fully held out. Leakage.

- **arXiv:2402.06722 is the single-object paper** "A 1.9 M⊙ neutron star candidate in a 2-year
  orbit" (Gaia NS1). Its §1 says the "20 other high-quality NS candidates" and their RV follow-up
  are in a companion paper, "El-Badry et al. (2024, in prep)". I haven't opened that paper, so I
  can't give its ID or its selection.
- **Gaia NS1 = 6328149636482597888 = M1 rank 42.** It is in your S2 list and in my M1 review.
  Exclude it from S3, or report S3 with and without it.
- **"High-quality" suggests a quality preselection.** Read the companion paper's selection
  section before the freeze. That is methods text, not IDs. Say which of A1/A2 it already
  applied, because completeness of a cut on a sample preselected by that cut is about 1 by
  construction.
- **C1 is testable only where rv_amplitude_robust exists** (G_RVS ≲ 12). Report how many S3
  sources are testable. *I don't know how many are that bright.*

### 6. Minor

- F6 says "F2 is about N(0,1)", which collides with flag F2. Write "goodness_of_fit (the F2
  statistic)".
- Constants: use 5.8 cycles/yr (≈ 62.97 d), as in Eq. 3.

## No leakage found in

- No source-ID logic.
- B1 at 3 M☉ and the 2σ bound are convention or physics, not tuned. The e < 0.6 cut in C1 is new
  and unjustified, but point 1(a) removes it.
- The contamination statement and S2's "contaminated" label are honest.

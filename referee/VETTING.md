# Vetting checklist: false black-hole candidates from Gaia DR3 astrometric orbits

Referee document. Written **blind** (phase 1): before seeing any of the main
agent's code, data or results. Written 2026-11-28.

Every threshold below is either quoted from a paper I opened (cited with arXiv ID
and section) or marked **[REFEREE CHOICE]**, meaning it is my own judgement and
not from the literature. Anything I could not verify is marked **[UNSURE]**.

---

## 0. Notation and the quantities being vetted

| Symbol | Gaia DR3 column (table) | Unit |
|---|---|---|
| P | `period` (`nss_two_body_orbit`) | d |
| e, σe | `eccentricity`, `eccentricity_error` | |
| a0 | photocentre semi-major axis, from Thiele–Innes `a_thiele_innes`, `b_thiele_innes`, `f_thiele_innes`, `g_thiele_innes` | mas |
| ϖ, σϖ | `parallax`, `parallax_error` (**NSS solution's own parallax**) | mas |
| s | `significance` = a0/σa0 | |
| GoF | `goodness_of_fit` | |
| M1 | primary (luminous) star mass, e.g. `m1` in `binary_masses` (`m1_ref` = IsocLum means main-sequence isochrone mass) | M☉ |

- Astrometric mass function (Halbwachs+2023 Eqs. 13–15; El-Badry+2024b Eq. 19):
  `fM = (a0/ϖ)^3 / (P/365.25)^2` [M☉]. For a dark companion, `fM = M2^3/(M1+M2)^2`.
- AMRF (Shahaf+2019, restated in Shahaf+2023 Eq. 1 and Arenou+2023 Eq. 9):
  `A = (a0/ϖ) · (M1/M☉)^(-1/3) · (P/yr)^(-2/3)`.
  With a dark companion (S = 0), `A = q/(1+q)^(2/3)`, where q = M2/M1.
- **Which way the error goes:** a luminous companion *shrinks* the photocentre orbit, so
  the dark-companion M2 is a **lower** limit when the companion really is a single
  luminous star (El-Badry+2024a §8.2, item 3). A luminous companion
  therefore does not inflate M2 on its own. False high masses come from
  (i) a spurious orbit, (ii) a bad parallax, (iii) an overestimated M1, or
  (iv) a companion that is faint for its mass (an inner binary or triple).

Data context: DR3 orbits use about 34 months of data (Holl+2023a §2), roughly a
1000-day baseline (El-Badry+2023a; Shahaf+2023 §3.1). DR3 published **no epoch
astrometry** (El-Badry 2024 review §5.1), so no check here can look at residuals.

---

## 1. How a candidate is scored

Each check gives **PASS**, **FLAG** (soft: suspicious but not decisive) or
**FAIL** (hard). If a required input is missing, the result is **NO-DATA**,
never a silent pass.

| Candidate verdict | Rule |
|---|---|
| **fail** | any hard FAIL, **or** FLAGs from ≥ 2 *different* failure modes (F1–F6) **[REFEREE CHOICE]** |
| **unsure** | exactly one FLAG, or NO-DATA on a check that could produce a FAIL |
| **pass** | everything else |

- **pass does not mean "is a black hole".** It means the candidate survives DR3-only
  vetting and deserves RV follow-up. Every source I read says DR3 alone cannot
  confirm these:
  - Shahaf+2023 §6.2: "the orbits in our sample should be validated by RV follow-up
    observations".
  - El-Badry+2023a §2: 4 of their 6 best astrometric BH candidates had spurious
    solutions.
  - El-Badry+2023b §6.1: "we suspect that Gaia BH1 and BH2 are the only BHs with DR3
    astrometric orbital solutions, at least among sources with implied companion
    masses M2 ≳ 2.5 M☉".
- A **published dynamical verdict** for a specific source_id (§8) overrides FLAGs,
  but not a hard FAIL that shows the row's numbers are wrong.

---

## F1. Spurious or poorly constrained orbital solution

**What it is.** The DR3 period search can lock onto periodic signals that come from
the scanning law rather than from orbital motion. The main sources are:
- partially resolved pairs at fixed orientation, separated by less than 0.5″
  (including wide binaries with P ≫ 5 yr);
- the cores of distant galaxies.

These spurious solutions typically carry **huge mass functions**, which makes them
exactly the false-BH tail. Supporting evidence:
- Holl+2023b, abstract.
- Arenou+2023 §2.3: "most detected periods below ≈ 100 days were wrong, leading to
  solutions with huge and wrong mass functions".
- Shahaf+2023 §6.2: "spurious orbital solutions … are often characterized by high
  mass functions".
- El-Badry+2024b §4.5: astrophysical binaries almost always have fM ≲ 0.3 M☉, so
  "Orbits with significantly larger fM are thus either spurious or contain black
  holes and neutron stars". The goodness-of-fit of spurious solutions "is often
  unremarkable".

| # | Check | Result | Source |
|---|---|---|---|
| 1a | `nss_solution_type` ∈ {`Orbital`, `AstroSpectroSB1`} (main pipeline) | Otherwise FLAG. `OrbitalAlternative*` has ~5 % spurious, `OrbitalTargetedSearch*` ~10 %. | Holl+2023a §6.2.4, §6.3.4 |
| 1b | Halbwachs post-processing filters: s > max(5, 158/√P); ϖ/σϖ > 20000/P; σe < 0.079 ln P − 0.244 | Any failure → FAIL. Published `Orbital` solutions should all pass, so a failure means a different solution type or a data error. | Halbwachs+2023 §5.3, Eq. 16, Table 1; also Shahaf+2023 §3.1 |
| 1c | `goodness_of_fit` | G ≥ 13 and GoF > 5 → FLAG. G < 13 and GoF > 10 → FLAG. | El-Badry 2024 review §5.1: "many but not all solutions with goodness of fit ≳ 5 appear to be spurious". El-Badry+2023a App. E: GoF jumps at G = 13; faint sources follow about N(0, 1.5); bright ones peak near 3.5, with 13 % > 10. Exact cut **[REFEREE CHOICE]** |
| 1d | Thiele–Innes precision: (σA/A)² + (σB/B)² + (σF/F)² + (σG/G)² ≤ 36 | Otherwise FLAG | Shahaf+2023 §3.1 Eq. 4 (they call it "somewhat arbitrary") |
| 1e | Scan-law period: is P within ±2 % of 365.25/(5.8m + n) for small integers m ≥ 0, n ∈ [−3, 5]? This includes 63.0, 31.5, 91, 182.6 and 365.25 d. | FLAG. **Not** a FAIL: Gaia BH1 (P ≈ 186 d ≈ 3 × 63 d, close to half a year) is real. Andrews+2022 wrongly dropped it for this reason (El-Badry+2023a §9.3). | Holl+2023b §4.1 Eq. 3. Most common spurious periods: 91, 31.5, 182 d (El-Badry+2024b §4.5). Tolerance **[REFEREE CHOICE]** |
| 1f | P < 100 d | FLAG | Arenou+2023 §2.3 |
| 1g | Gaia RV check, for sources with `rv_amplitude_robust` (gaia_source; G_RVS ≲ 12). Predict the peak-to-peak 2K1 = 2 · 2π·(a0/ϖ)·sin i / (P·√(1−e²)) [AU/yr × 4.74 = km/s], with i from Thiele–Innes. | rv_amplitude_robust < 0.5 × 2K1 → FAIL | Method: El-Badry+2023a App. E (it ruled out 3640889032890567040 and 6281177228434199296). Factor 0.5 **[REFEREE CHOICE]**. Formula is standard Keplerian, not from a paper. |
| 1h | fM or M2 physically absurd (e.g. M2 > 100 M☉ for a ~1 M☉ star) | FAIL | El-Badry+2023a App. E ("implausibly high companion mass"). Cut **[REFEREE CHOICE]** |
| 1i | `AstroSpectroSB1` solution | Positive evidence: spectroscopic and astrometric orbits would have to be "spurious in compatible ways". Does not cancel a FAIL. | El-Badry+2023b §4.1 |

**[UNSURE]**
- **20000/P vs 20000/√P.** Arenou+2023 §2.3 writes the parallax filter as
  20000/√P. Halbwachs+2023 Eq. 16 and Fig. 3, Shahaf+2023 §3.1 and the El-Badry 2024
  review all write 20000/P. I use 20000/P and treat the √ as a typo.
- **Unused columns.** I could not open the DR3 data-model pages: the ESA archive
  returned "temporarily unavailable due to preparations for DR4" on 2026-11-28. So I
  have not verified what the `flags` and `efficiency` columns mean, and do not use
  them. `bit_index` ∈ {8191, 65535} (all orbital parameters fitted) is from
  Shahaf+2023 §3.1.

---

## F2. Periods near 1 year or longer than the DR3 data span

**What it is.**
- **Near 1 yr:** orbital motion is degenerate with parallactic motion. The orbit
  and the parallax trade off, and DR3 has a "prominent lack of solutions around one
  year" (Arenou+2023 §3; Halbwachs+2023 §7). 1 yr and 6 months are also scan-law
  aliases (Holl+2023a §6.2.4).
- **P longer than the baseline:** the orbit is only partly covered, so P and a0 (and
  therefore M2) are poorly constrained. Periods "significantly under-estimated" is
  "an expected feature … in the limit of periods longer than the timespan"
  (Holl+2023a §6.3.4). Shahaf+2023 drop P > 1000 d. El-Badry+2023a App. E rejected
  4467000291193143808: P = 1647 d plus an implausible mass plus poor GoF.
- **Counter-example:** Gaia BH2 had a DR3 P = 1352 d (true 1277 d). It was an
  `AstroSpectroSB1` solution with about 90 visits and is real (El-Badry+2023b §2,
  §4.1). So a long period alone is not a FAIL.

| # | Check | Result | Source |
|---|---|---|---|
| 2a | \|P − 365.25\| / 365.25 < 0.15 | FLAG. Also run check 5d (NSS vs single-star parallax). | ±15 % window: El-Badry+2023a §9.1, which assumes nothing is detectable there |
| 2b | P > 1000 d | FLAG | Shahaf+2023 §3.1; El-Badry+2023a App. E |
| 2c | P > 1500 d, and not `AstroSpectroSB1` | FAIL | **[REFEREE CHOICE]**, based on the 1647 d case above |

---

## F3. Blended or contaminated sources

**What it is.**
- **Partially resolved pairs.** A pair separated by about 9 mas to 0.27″ moves the
  epoch position off the true photocentre (Arenou+2023 §2.2.1). Fixed-orientation
  pairs closer than 0.5″ create scan-angle-dependent signals and the spurious periods
  of F1. Holl+2023b, conclusions: "Gaia DR3 data remain that should be treated with
  care".
- **Contaminated BP/RP photometry.** Wrong colour leads to a wrong M1 and a wrong CMD
  position.
- **Nearby bright source.** Its light can corrupt RVS spectra and make spurious RVs
  (Arenou+2023 §2.3).

DR3 orbit processing already required, as input cuts (Arenou+2023 §2.2.1):
ruwe > 1.4, G < 19, `ipd_frac_multi_peak` ≤ 2,
`ipd_gof_harmonic_amplitude` < 0.1, `visibility_periods_used` > 12 for orbits,
and |C*| < 1.645 σC*(G). Breaking any of these means the row does not match DR3.
`OrbitalTargetedSearch*` is the exception: those sources were all processed with
no input cuts (Arenou+2023 §2.2.2).

| # | Check (gaia_source columns) | Result | Source |
|---|---|---|---|
| 3a | `ipd_frac_multi_peak` ≤ 2 and `ipd_gof_harmonic_amplitude` < 0.1 | Otherwise FAIL | Arenou+2023 §2.2.1. IPD meanings: Lindegren+2021a §5.3 |
| 3b | `visibility_periods_used` > 12 | Otherwise FAIL | Arenou+2023 §2.2.1 |
| 3c | Corrected excess C* = `phot_bp_rp_excess_factor` − f(BP−RP) (Riello+2021 Eq. 6, Table 2); σC*(G) = 0.0059898 + 8.817481e-12 · G^7.618399 (Eq. 18) | \|C*\| ≥ 1.645 σC* → FAIL | Riello+2021 §6, §9.4; Arenou+2023 §2.2.1 |
| 3d | `duplicated_source` = true (another source found within 0.18″) | FLAG | Lindegren+2021a §4.4 |
| 3e | `ipd_frac_odd_win` notable (> 0.1) — another, usually brighter, source gated the window | FLAG | Meaning: Lindegren+2021a §5.3. Cut **[REFEREE CHOICE]** |
| 3f | CMD: well blueward of the main sequence, without a low-metallicity explanation | FLAG. Possible blend, white-dwarf companion, or spurious solution. | El-Badry+2023a §9.3 |
| 3g | `phot_bp_n_blended_transits`, `phot_rp_n_blended_transits` relative to the number of observations | Information only | Riello+2021 §3.1 (no threshold given) |

ruwe is **not** a rejection criterion here: a large ruwe is what selected these
sources in the first place (Arenou+2023 §2.2.1).

**[UNSURE]** I could not find a published separation and contrast rule for "a
neighbour within N″ ruins the orbit", so I do not apply a neighbour-search cut.

---

## F4. Luminous companions: triples, giants, hidden stars

**What it is.** These give a false BH even when the orbit itself is real.

1. **Hidden inner binary or triple as the "companion".** Two main-sequence stars of
   M2/2 each are much fainter than one star of mass M2. They can reproduce a large
   AMRF without any compact object.
   - Triage classes (Shahaf+2023 §2; Arenou+2023 §7.1): class I = consistent with a
     single main-sequence companion; class II = "most likely a close MS binary";
     class III = cannot be either, so likely compact.
   - "the hierarchical triple scenario can only be ruled out when the mass ratio is
     M2/M1 ≳ 1" (El-Badry 2024 review §5.1.2).
2. **Giant or evolved primary.**
   - Isochrone M1 is unreliable for giants, and "the secondary is a normal MS star
     outshined by an evolved primary" (Arenou+2023 §7.4, restricting to MS primaries).
   - fM up to about 0.3 M☉ is natural "for binaries with a giant component … or for
     a triple system with a massive pair as a secondary component" (Halbwachs+2023 §5.3).
3. **Overestimated M1, which inflates M2.**
   - Metal-poor or moderately evolved stars "can be easily mistaken for higher-mass
     stars near the zero-age main sequence" (El-Badry+2023a §9.3).
   - 6328149636482597888: M★ went from 1.21 to 0.78 M☉, and M2 from 2.71 to
     2.25 M☉.
   - 5136025521527939072: M★ went from 1.2 to 0.77 M☉, and M2 from 1.5 to
     1.23 M☉ (a white dwarf).

| # | Check | Result | Source |
|---|---|---|---|
| 4a | Dark-companion mass ratio q = M2/M1 ≥ 1 (triple ruled out) | q < 1 → FLAG | El-Badry 2024 review §5.1.2; NS1 argument in El-Badry+2024a §8.2 |
| 4b | AMRF class: A above Shahaf+2023's global A_tr(M1) envelope (Fig. 4; lookup table in their supplementary material) | Class I/II → FAIL as a BH candidate | Shahaf+2023 §2.3; Arenou+2023 §7.1 (≥ 4σ above the triple limit) |
| 4c | Primary on the main sequence: `m1_ref` = IsocLum, and `combination_method` ∈ {Orbital+M1, AstroSpectroSB1+M1} | Giant or subgiant → FLAG (M1 unreliable). Missing M1 → NO-DATA. | Shahaf+2023 §3.1; Arenou+2023 §7.4 |
| 4d | M1 for photometric masses > 5 M☉ | Expect A > 0.6 for a 10 M☉ BH. No DR3 object with photometric mass > 5 M☉ has A > 0.6, so a BH claim around a massive primary needs A > 0.6, else FAIL. | El-Badry+2023a App. E |
| 4e | M1 sensitivity: recompute M2 with M1 lowered by 35 % (the size of the documented 1.2 → 0.77–0.78 M☉ errors) | If M2 drops below the BH threshold (check 6a) → FLAG | El-Badry+2023a §9.3. The 35 % comes from those two cases. **[REFEREE CHOICE]** |

**[UNSURE]**
- I could not get the numerical A_tr(M1) and A_MS(M1) lookup tables
  (supplementary material). Check 4b therefore needs either the main agent's own
  AMRF class or a reading off the figure. If neither is available, 4a stands in for
  it and 4b is NO-DATA.
- The Gaia Collaboration (Arenou+2023) curve "often underestimates the limiting AMRF
  values" (Shahaf+2023 §2.2). So a class III from the original NSS curve is weaker
  than a Shahaf+2023 class III.

---

## F5. Bad or low-significance parallax

**What it is.**
- **Sensitivity.** fM ∝ (a0/ϖ)³, so the parallax error enters M2 roughly ×3
  (a 10 % parallax error gives about 30 % in fM). The parallax also sets the absolute
  magnitude, and hence M1.
- **Joint fit.** In NSS solutions the parallax is fitted together with the orbit,
  and the two are degenerate near P ≈ 1 yr (F2).
- **Underestimated uncertainties.**
  - Single-star DR3 astrometric uncertainties are underestimated by about 30 %
    (El-Badry+2023a §4.3.2).
  - Gaia NS1 needed the NSS astrometric uncertainties inflated ×3 to agree with its
    RVs (El-Badry+2024a §5.6).
- **Zero point.** EDR3 parallaxes carry a global offset: the median quasar parallax
  is about −17 µas, and the correction depends on magnitude, colour and position
  (Lindegren+2021b). This matters at small ϖ.

| # | Check | Result | Source |
|---|---|---|---|
| 5a | ϖ ≤ 0 | FAIL | (trivial) |
| 5b | NSS ϖ/σϖ < 20000/P | FAIL (it fails the DR3 filter, see 1b) | Halbwachs+2023 Eq. 16 |
| 5c | NSS ϖ/σϖ < 20 | FLAG. Almost all DR3 orbits have ϖ/σϖ ≳ 20. | El-Badry 2024 review §5.1 |
| 5d | Fractional difference between the NSS `parallax` and the single-star `gaia_source.parallax` > 5 % | FLAG | Holl+2023a §5.1.2 (used as an OrbitalAlternative filter) |
| 5e | Uncertainty robustness: propagate σϖ, σa0 (ideally through `corr_vec`) with uncertainties **×3**; check whether M2 − 2σ still exceeds the BH threshold | No → FLAG | Inflation factor: El-Badry+2024a §5.6 |
| 5f | Zero point: recompute M2 with ϖ + 0.017 mas | M2 falls below the BH threshold → FLAG | Lindegren+2021b (−17 µas quasar median) |

**[UNSURE]**
- Lindegren+2021b derives its zero-point functions for **5- and 6-parameter**
  single-star solutions. I found no statement that they apply to NSS orbital
  parallaxes, so 5f uses only the global −17 µas offset as a sensitivity test, not
  as a correction.
- For a massive dark companion, the single-star parallax can be badly perturbed, so
  the 5 % threshold in 5d (set for low-mass companions) may be too strict.

---

## F6. Not a black-hole mass, even if everything above passes

| # | Check | Result | Source |
|---|---|---|---|
| 6a | Dark-companion M2 (with the row's M1) ≥ 2.4 M☉ | Below → FAIL as a *BH* candidate (neutron-star or white-dwarf range) | Shahaf+2023 §6.1 uses 2.4 M☉ for BH candidates ("somewhat arbitrary"). El-Badry+2023b §6.1 uses M2 ≳ 2.5 M☉. |
| 6b | M2 − 2σ ≥ 2.4 M☉ | No → FLAG | **[REFEREE CHOICE]** |

---

## 7. Inputs I need per row

Required:
- `source_id`, `nss_solution_type`, `period`, `eccentricity`, `eccentricity_error`
- a0 and σa0, or the Thiele–Innes A, B, F, G and their errors
- NSS `parallax`, `parallax_error`, `significance`, `goodness_of_fit`
- M1 (and its source), M2 (and its uncertainty), G, BP−RP

Useful:
- `bit_index`, `corr_vec`
- gaia_source: `parallax`, `ruwe`, `ipd_frac_multi_peak`,
  `ipd_gof_harmonic_amplitude`, `ipd_frac_odd_win`, `visibility_periods_used`,
  `duplicated_source`, `phot_bp_rp_excess_factor`, `rv_amplitude_robust`
- binary_masses: `m1_ref`, `combination_method`

If top50.csv lacks a column, I will ask the main agent where it came from (a
factual question) or record NO-DATA.

---

## 8. Source IDs with published verdicts (from the papers I opened)

| Gaia DR3 source_id | Verdict in the literature | Source |
|---|---|---|
| 4373465352415301632 | **Gaia BH1**, confirmed by RVs. P ≈ 186 d. | El-Badry+2023a |
| 5870569352746779008 | **Gaia BH2**, confirmed. AstroSpectroSB1; DR3 P = 1352 d. | El-Badry+2023b |
| 6281177228434199296 | Refuted by RV follow-up; low `rv_amplitude_robust` | El-Badry+2023a App. E; Shahaf+2023 Table 2 |
| 3509370326763016704 | Refuted (El-Badry RV follow-up) | Shahaf+2023 §4.3, Table 2 |
| 6802561484797464832 | Refuted (El-Badry RV follow-up) | Shahaf+2023 §4.3, Table 2 |
| 3640889032890567040 | Ruled out: low `rv_amplitude_robust`, poor GoF, implausible mass | El-Badry+2023a App. E |
| 3664684869697065984 | Ruled out by APOGEE RVs | El-Badry+2023a App. E |
| 4467000291193143808 | P = 1647 d ≫ baseline, implausible mass, poor GoF. Not credible. | El-Badry+2023a App. E |
| 6328149636482597888 | RVs support the orbit, but the star is metal-poor; M2 ≈ 2.2 M☉, so "A BH seems unlikely" | El-Badry+2023a §9.3; El-Badry+2023b §6.1 |
| 5136025521527939072 | Gaia Collaboration NS candidate; M1 overestimated, so M2 ≈ 1.23 M☉ (white dwarf) | El-Badry+2023a §9.3 |
| 6588211521163024640 | P ≈ 943 d with exceptionally high e: "raises suspicions" | Shahaf+2023 §6.1 |
| 3263804373319076480, 6601396177408279040 | Shahaf class-III BH candidates (M2 ≈ 2.75 and 2.57). **[UNSURE]** I found no published follow-up outcome. | Shahaf+2023 Table 2 |
| 4318465066420528000 | **Gaia BH3**, found in *pre-DR4* astrometry. **[UNSURE]** I did not check whether it has a DR3 NSS orbit. | Gaia Collab., Panuzzo+2024 §2.1 |

---

## Sources (all opened and read for the passages cited)

| Short cite | Paper | arXiv |
|---|---|---|
| Halbwachs+2023 | Halbwachs et al., *Gaia DR3. Astrometric binary star processing* | [2206.05726](https://arxiv.org/abs/2206.05726) |
| Holl+2023a | Holl et al., *Gaia DR3 astrometric orbit determination with MCMC and Genetic Algorithms* | [2206.05439](https://arxiv.org/abs/2206.05439) |
| Holl+2023b | Holl et al., *Gaia DR3: Gaia scan-angle-dependent signals and spurious periods* | [2212.11971](https://arxiv.org/abs/2212.11971) |
| Arenou+2023 | Gaia Collaboration, Arenou et al., *Gaia DR3: Stellar multiplicity, a teaser for the hidden treasure* | [2206.05595](https://arxiv.org/abs/2206.05595) |
| Shahaf+2023 | Shahaf et al., *Triage of the Gaia DR3 astrometric orbits. I. A sample of binaries with probable compact companions* | [2209.00828](https://arxiv.org/abs/2209.00828) |
| El-Badry+2023a | El-Badry et al., *A Sun-like star orbiting a black hole* (Gaia BH1) | [2209.06833](https://arxiv.org/abs/2209.06833) |
| El-Badry+2023b | El-Badry et al., *A red giant orbiting a black hole* (Gaia BH2) | [2302.07880](https://arxiv.org/abs/2302.07880) |
| El-Badry+2024a | El-Badry et al., *A 1.9 M☉ neutron star candidate in a 2-year orbit* (Gaia NS1) | [2402.06722](https://arxiv.org/abs/2402.06722) |
| El-Badry 2024 review | El-Badry, *Gaia's binary star renaissance* | [2403.12146](https://arxiv.org/abs/2403.12146) |
| El-Badry+2024b | El-Badry et al., *A generative model for Gaia astrometric orbit catalogs* | [2411.00088](https://arxiv.org/abs/2411.00088) |
| Lindegren+2021a | Lindegren et al., *Gaia EDR3: The astrometric solution* | [2012.03380](https://arxiv.org/abs/2012.03380) |
| Lindegren+2021b | Lindegren et al., *Gaia EDR3: Parallax bias versus magnitude, colour, and position* | [2012.01742](https://arxiv.org/abs/2012.01742) |
| Riello+2021 | Riello et al., *Gaia EDR3: Photometric content and validation* | [2012.01916](https://arxiv.org/abs/2012.01916) |
| Panuzzo+2024 | Gaia Collaboration, Panuzzo et al., *Discovery of a dormant 33 solar-mass black hole in pre-release Gaia astrometry* (only §2.1 read) | [2404.10486](https://arxiv.org/abs/2404.10486) |

**Opened but not cited:** Rybizki+2022, *A classifier for spurious astrometric
solutions in Gaia EDR3* ([2101.11641](https://arxiv.org/abs/2101.11641)). Its
`fidelity_v2` uses ruwe as an input feature. NSS sources have ruwe > 1.4 by
construction, so I suspect a low fidelity would penalise real binaries.
**[UNSURE]** I did not test this, so I do not use fidelity.

**Not used:**
- **Shahaf et al. 2019**, the original AMRF paper. I cite the AMRF only through
  Shahaf+2023 and Arenou+2023, which restate it.
- **Andrews et al. 2022.** Cited only as reported by El-Badry+2023a and Shahaf+2023.

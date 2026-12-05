<!--
DRAFT for Finn. Not submitted, not public. Target: Research Notes of the AAS (RNAAS).

Before anything leaves this repo:
- [ ] Finn decides whether to write at all, where, and under what author line.
- [ ] RNAAS limits, fee, and AI and software policy: confirmed by the helper session? The text below is
      about 1000 words, assuming RNAAS's usual limit of 1000 words and one figure or table.
- [ ] Make viik2k/lodestar public, and/or archive it on Zenodo, so the data statement and the timestamp
      claim in §2 can be checked. Both are Finn's call.
- [ ] The referee's independent DR4 score (RELEASE_DAY.md §4) agrees with the numbers below.
- [ ] Every reference checked against ADS. Those marked [verify] are from memory.
- [ ] The helper session's SIMBAD and literature check on 460498563758448512 is folded into §5.
Every number in §3–§5 is recomputed and asserted by `uv run python -m gaia_dark.note`. The figure is
results/note_fig1.pdf.
-->

# A black-hole triage frozen before Gaia DR4, scored against DPAC's black-hole list

**Finn [SURNAME]**, independent researcher, [CITY, COUNTRY]

## 1. Context

Three dormant black holes in wide binaries are known from Gaia: BH1 and BH2 from DR3, and BH3 from
pre-release DR4 data (El-Badry et al. 2023a, 2023b; Gaia Collaboration, Panuzzo et al. 2024). Searches for more are usually designed after the
data are in hand, which makes their selection effects hard to judge. Before Gaia DR4 (2 December 2026)
I froze a triage method and a test plan. Here I score the frozen method against DPAC's own graded list
of 126 black-hole candidates (Gaia Collaboration, Mazeh et al. 2026).

## 2. Method and record

The triage reads Gaia's non-single-star two-body orbits that have an astrometric component (types Orbital
and AstroSpectroSB1), with parallax above 5σ and astrometric mass function f > 0.5 M☉. That is 21,632
orbits in DR4. It applies three stages:

- **A:** orbit quality cuts on significance, goodness of fit, parallax-over-error and the eccentricity
  error, with thresholds taken unchanged from the DR3 validation of Halbwachs et al. (2023).
- **B:** a companion-mass floor, M2,min > 3 M☉, from a one-sided lower bound on f and a main-sequence
  lower bound on the visible star's mass.
- **C:** consistency with Gaia's own radial-velocity summary.

Eight flags mark known impostor patterns. Among them, flag F7 marks a system bright enough to hide a
stellar companion. A flagged system is kept as "Tier B, needs follow-up". A known-answer arm separately
re-tests Gaia BH1, BH2 and BH3, and the strongest DR3 lead of an earlier run of the same method.

The plan, code and log are in a git repository. GitHub's server-side record shows the plan and code
there on 2026-11-30 at 23:33 UTC, 2.5 days before DR4, byte-identical to the final freeze except for the
plan's status line. The freeze itself, recording sha256 hashes, was committed six minutes before the
release to a private server and reached GitHub three days later. The release-night run stopped on an
input/output error. A logged two-line fix (column-name case, and a DataLink parameter ESA had deprecated)
changed no criterion or threshold, and the run completed on 5 December, when DPAC's list may already have
been public. The fix is the only change to the code after the freeze, so the list could not shape the
selection. The runs were carried out by an AI agent on my workstation, at my direction.

## 3. Results

**Known answers.** Gaia BH1, BH2 and BH3 were all recovered (CONFIRMED). The plan predicted that BH2's
DR4 period would land nearer the spectroscopic 1277 d than DR3's 1352 d. It did: 1276.9 d. The earlier
run's DR3 lead, which the plan predicted would be refuted, has no DR4 orbit (UNTESTABLE).

**The full triage.** It kept 25 systems, all in Tier B. Against DPAC's list:

| DPAC grade | kept by the triage | dropped |
|---|---|---|
| solid (26) | **16** | 9 at the parallax cut, 1 never in the input |
| candidate (29) | 6 | 23 |
| refuted (71) | **0** | 71 |
| not listed | 3 | |

Twenty-two of the 25 are on DPAC's list, and none is refuted. The other three are luminous giants that
the triage itself flagged as able to hide a stellar companion. Figure 1 shows where these systems sit.

## 4. What the triage missed

Ten of DPAC's 26 solid black holes were not kept. One (Gaia BH4, P = 1.9 d) has no astrometric orbit,
so it never entered the input. The other nine fail one cut: parallax-over-error > 20000/P (P in days).
That cut was calibrated on DR3 to remove spurious astrometric orbits. It falls hardest on short periods
and faint stars, and seven of the nine are fainter than G = 15.7. In an exploratory re-run
with only that cut removed, 8 of the 9 are recovered. The ninth (BH17, P = 21.6 d) also fails the
eccentricity-error cut, whose DR3 limit, 0.079 ln P − 0.244, is negative for P < 22 d. Changing either
cut would need a new pre-registered plan. I report them here as lessons, not as corrections.

## 5. No new candidates

I also checked, in exploratory work, whether anything Lodestar flagged is missing from DPAC's list. That
covered the triage, its parallax-relaxed re-run, and a sweep of spectroscopic-only orbits with an RV mass
function of at least 3 M☉. In total, 56 such systems are on no DPAC grade. For only four would a stellar
companion of the mass floor outshine the whole system. Of these, one eclipses and one is a Be star. The
two that remain do not survive closer inspection:

- **Gaia DR4 460498563758448512**, a reddened yellow giant with P = 98.2 d and f(M) = 19.8 ± 2.1 M☉.
  - Its orbit is real: the light curve is ellipsoidal at P/2, and DR3 found the same orbit.
  - But a dark companion would move it by at least 0.27 mas, and Gaia's astrometry shows only 0.05 mas
    of excess noise.
  - Its Gaia spectra look composite: a GSP-Phot metallicity of −2.4, hot RV templates, and an ESP-ELS
    type of B.
  - A luminous hot companion is the likelier explanation.
- **Gaia DR4 3132603018036157696**, a rapidly rotating A star (vbroad 244 km s⁻¹) with 12 RV epochs and
  e = 0.35 at P = 3.5 d. That looks like a poor orbit fit.

## 6. Data and code

The plans, frozen code, release-night outputs, exploratory analyses and the full log are at
https://github.com/viik2k/lodestar [and Zenodo DOI]. Freeze record: commit b71cfb5 (DR4 plan and code)
and 92a2af1 (triage method). Gaia DR4 data are from the ESA archive.

*Acknowledgements.* This work used data from the ESA mission Gaia, processed by DPAC [use the standard
Gaia acknowledgement text]. Analysis code and text were drafted with an AI assistant (Claude, Anthropic)
under the author's direction [wording per the journal's AI policy].

## References [verify every entry against ADS]

- El-Badry, K., Rix, H.-W., Quataert, E., et al. 2023a, MNRAS, 518, 1057 [verify]
- El-Badry, K., Rix, H.-W., Cendes, Y., et al. 2023b, MNRAS, 521, 4323 [verify]
- Gaia Collaboration, Panuzzo, P., et al. 2024, A&A, 686, L2 [verify]
- Gaia Collaboration, Mazeh, T., et al. 2026, arXiv:2612.04279 (A&A, accepted) [exact authors and title]
- Halbwachs, J.-L., Pourbaix, D., Arenou, F., et al. 2023, A&A, 674, A9 [verify]
- Gaia DR4 release paper [find citation]

---

**Figure 1.** Gaia DR4 astrometric orbits that entered the triage (grey; central mass function against
period). Coloured symbols mark DPAC's solid black holes the triage kept (blue circles) and dropped at the
parallax cut (orange triangles), DPAC candidates it kept (green squares), and its three systems not on
DPAC's list (yellow diamonds). Mass functions are central values. For distant systems the uncertainty is
large: for the highest point, Gaia BH15, the triage's lower bound is 36 M☉.

> **Draft, not submitted and not peer reviewed.** Drafted by an AI assistant for Finn to check and rewrite.
> Don't cite or quote it; the numbers are checked, the wording is not final.

<!--
DRAFT for Finn. Not submitted; public in the repo since 2026-12-05. Target: Research Notes of the AAS (RNAAS).

RNAAS rules (journals.aas.org, fetched 2026-12-05 by the helper session): 1,500 words including title,
headers, abstract (required, up to 150), captions, references and acknowledgements; one figure OR one
table, not both; no charge; CC-BY 4.0. AI policy (posted 2026-09-09): disclose the tool and what it did,
at submission and in the paper; "LLMs may not be used to generate any portion of a manuscript
unsupervised"; no fictitious references; an AI-made figure names the tool in its caption. So Finn must
read, check and rewrite this text as his own before it goes anywhere. Not stated on the fetched pages:
facility keywords, and any affiliation or endorsement rule.

Before anything leaves this repo:
- [ ] Finn decides whether to submit at all, and the author line.
- [x] viik2k/lodestar made public 2026-12-05 (Finn). §2's timestamp is checkable without login.
- [ ] Optional: archive a release on Zenodo for a DOI.
- [ ] The referee's independent DR4 score (RELEASE_DAY.md §4) agrees with the numbers below.
- [x] References checked 2026-12-05 against Crossref (each DOI's authors, volume and page) and the arXiv
      source of 2612.04279. No Gaia DR4 summary paper is public yet, so the DR4 NSS documentation is cited.
- [ ] Acknowledgement texts: Gaia's and LAMOST's standard wording, check against their current pages.
- [ ] Optional: DR4's epoch RVs for 460498563758448512 against LAMOST's at the four overlapping
      nights (ESA DataLink reset on 2026-12-05; retry).
Every Gaia number in §3–§5 is recomputed and asserted by `uv run python -m gaia_dark.note`, which also
refits the LAMOST RVs (results/explore_lamost_460498563758448512.tsv). The figure is results/note_fig1.pdf.
-->

# A black-hole triage frozen before Gaia DR4, scored against DPAC's black-hole list

**Finn [SURNAME]**, independent researcher, [CITY, COUNTRY]

**Abstract.** Before Gaia DR4, I froze a triage for dormant black holes in Gaia's astrometric binary
orbits, with a known-answer test and a fixed plan. Run on DR4's 21,632 qualifying orbits, it recovered
Gaia BH1, BH2 and BH3 and kept 25 systems. DPAC's graded list of 126 black-hole candidates rates 16 of
them solid and 6 candidate, and refutes none. The other three are luminous giants the triage itself
flagged. The triage missed 10 of DPAC's 26 solid systems, nine of them at one parallax cut calibrated on
DR3. None of 56 further systems from an exploratory search survived my checks, though two have since
been published by others as candidates. The most striking of the 56, a giant with an apparent mass function of 20 M☉, has LAMOST velocities that imply 2.4 M☉ and an
ultraviolet excess that fits a hot companion.

## 1. Context

Three dormant black holes in wide binaries are known from Gaia: BH1 and BH2 from DR3, and BH3 from
pre-release DR4 data (El-Badry et al. 2023a, 2023b; Gaia Collaboration, Panuzzo et al. 2024). Searches
for more are usually designed after the data are in hand, which makes their selection effects hard to
judge. Before Gaia DR4 (2 December 2026) I froze a triage method and a test plan. Here I score the
frozen method against DPAC's own graded list (Gaia Collaboration, Mazeh et al. 2026).

## 2. Method and record

The triage reads Gaia's two-body orbits (Gaia Collaboration, Prusti et al. 2016; Arenou et al. 2026)
with an astrometric component (Orbital and AstroSpectroSB1),
parallax above 5σ and astrometric mass function f > 0.5 M☉: 21,632 orbits in DR4. It has three stages:

- **A:** orbit-quality cuts on significance, goodness of fit, parallax-over-error and eccentricity error,
  with thresholds unchanged from the DR3 validation of Halbwachs et al. (2023).
- **B:** a companion-mass floor, M2,min > 3 M☉, from a lower bound on f and a main-sequence lower bound
  on the visible star's mass.
- **C:** consistency with Gaia's radial-velocity summary.

Eight flags mark known impostor patterns, such as a system bright enough to hide a stellar companion
(flag F7). A flagged system is kept as "Tier B, needs follow-up". A known-answer arm re-tests Gaia BH1,
BH2 and BH3, and the strongest DR3 lead of an earlier run of the same method.

The plan, code and log are in a git repository. GitHub's server-side record (its public repository
activity API) shows the plan and code there on 2026-11-30 at 23:33 UTC (commit 354c3a4), 1.5 days before DR4, byte-identical to the final freeze except for the
plan's status line. The freeze itself, recording sha256 hashes, was committed six minutes before the
release to a private server and reached GitHub on 5 December. The release-night run stopped on a
column-name mismatch in the archive's output. A logged two-line fix (column-name case, and a DataLink parameter ESA had
deprecated) changed no criterion or threshold, and the run completed on 5 December, when DPAC's list may
already have been public. It is the only code change since the freeze. The runs were carried out by an AI agent on my workstation, at my direction.

## 3. Results

**Known answers.** Gaia BH1, BH2 and BH3 were all recovered. The plan predicted that BH2's DR4 period
would land nearer the spectroscopic 1277 d than DR3's 1352 d; it is 1276.9 d. The earlier run's DR3
lead, which the plan predicted would be refuted, has no DR4 orbit, so it cannot be tested.

**The full triage** kept 25 systems, all in Tier B. DPAC grades 16 of them solid and 6 candidate, and
refutes none (DPAC lists 29 candidates and refutes 71 systems in all).
The three it kept that DPAC does not list are luminous giants the triage flagged as able to hide a
stellar companion. One is a known Cepheid binary whose ground-based orbit gives f(M) = 0.47 M☉
(Shetye et al. 2024), and one is among DPAC's own follow-up targets. Figure 1 shows where these systems sit.

## 4. What the triage missed

Ten of DPAC's 26 solid black holes were not kept. One (Gaia BH4, P = 1.9 d) has no astrometric orbit,
so it never entered the input. The other nine fail one cut: parallax-over-error > 20000/P (P in days).
That cut was calibrated on DR3 to remove spurious astrometric orbits. It falls hardest on short periods
and faint stars, and seven of the nine are fainter than G = 15.7. In an exploratory re-run with only
that cut removed, 8 of the 9 are recovered. The ninth (BH17, P = 21.6 d) also fails the
eccentricity-error cut, whose DR3 limit, 0.079 ln P − 0.244, is negative for P < 22 d. Changing either
cut would need a new pre-registered plan, so I report them as lessons, not corrections.

## 5. Systems not on DPAC's list

In exploratory work I checked whether anything Lodestar flagged is missing from DPAC's list: the
triage, its parallax-relaxed re-run, and a sweep of spectroscopic-only orbits with an RV mass function
of at least 3 M☉. Of 56 such systems, only four are faint enough that a stellar companion of the mass
floor would outshine the whole system. One eclipses and one is a Be star. The other two fail closer
inspection:

- **Gaia DR4 460498563758448512**, a reddened yellow giant with P = 98.2 d, K = 125 ± 4 km s⁻¹ and
  f(M) = 19.8 ± 2.1 M☉ (DR3 found a similar orbit; Jayasinghe et al. 2023 graded it low). Nine nights of
  public LAMOST medium-resolution spectra (2019–2023; Cui et al. 2012; Zhao et al. 2012) recover the period on their own but give
  K = 61.9 ± 0.5 km s⁻¹ at the same systemic velocity, so f(M) = 2.4 M☉. A B6–B8 dwarf of 3.5–5 M☉ at
  its distance could supply both that mass and the star's ultraviolet excess (GALEX NUV, Martin et al. 2005; IGAPS U, Monguió et al. 2020), and
  Gaia's own spectral fits disagree in the way a composite spectrum would make them.
- **Gaia DR4 3132603018036157696**, a rapidly rotating A star (vbroad 244 km s⁻¹) with 12 RV epochs and
  e = 0.35 at P = 3.5 d, which looks like a poor orbit fit.

The luminosity screen only says that a stellar companion cannot be excluded. Two of the systems it removed have
since been published as black-hole candidates from fits to Gaia's epoch astrometry, which I had not made: 5880159842877908352 (P = 63.3 d; Li 2026) and 4266094571682171136 (P = 82.8 d; Liu et al.
2026). I claim neither. Both are DR4 single-lined orbits, and both still need follow-up.

## 6. Data and code

The plans, frozen code, release-night outputs, exploratory analyses and the full log are at
https://github.com/viik2k/lodestar [Zenodo DOI, if archived]. Freeze record: commits b71cfb5 (DR4 plan and code)
and 92a2af1 (triage method).

*Acknowledgements.* This work has made use of data from the European Space Agency (ESA) mission
Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium
(DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the DPAC has been provided by
national institutions, in particular the institutions participating in the Gaia Multilateral Agreement.
Guoshoujing Telescope (LAMOST) is a National Major Scientific Project built by the Chinese Academy of
Sciences, funded by the National Development and Reform Commission, and operated by the National
Astronomical Observatories, Chinese Academy of Sciences. I used an AI assistant (Claude,
Anthropic) to write the analysis code, run the queries and draft this text, all under my direction; I
checked [and rewrote] the text and verified the numbers [wording to match the AAS policy].

*Software:* astroquery (Ginsburg et al. 2019), Astropy (Astropy Collaboration 2022), matplotlib
(Hunter 2007), NumPy (Harris et al. 2020), pandas (pandas development team 2020).

*Facilities:* Gaia, LAMOST, GALEX [verify keywords].

## References

- Arenou, F., et al. 2026, Gaia DR4 Documentation, ch. 11, Non-single stars (ESA/DPAC)
- Astropy Collaboration, Price-Whelan, A. M., et al. 2022, ApJ, 935, 167
- Cui, X.-Q., et al. 2012, RAA, 12, 1197
- El-Badry, K., et al. 2023a, MNRAS, 518, 1057
- El-Badry, K., et al. 2023b, MNRAS, 521, 4323
- Gaia Collaboration, Mazeh, T., et al. 2026, A&A, accepted, arXiv:2612.04279
- Gaia Collaboration, Panuzzo, P., et al. 2024, A&A, 686, L2
- Gaia Collaboration, Prusti, T., et al. 2016, A&A, 595, A1
- Ginsburg, A., et al. 2019, AJ, 157, 98
- Halbwachs, J.-L., et al. 2023, A&A, 674, A9
- Harris, C. R., et al. 2020, Nature, 585, 357
- Hunter, J. D. 2007, CSE, 9, 90
- Jayasinghe, T., et al. 2023, MNRAS, 521, 5927
- Li, Z. 2026, arXiv:2612.23196
- Liu, D., et al. 2026, arXiv:2612.21534
- Martin, D. C., et al. 2005, ApJL, 619, L1
- Monguió, M., et al. 2020, A&A, 638, A18
- pandas development team 2020, pandas, Zenodo, doi:10.5281/zenodo.3509134
- Shetye, S. S., et al. 2024, A&A, 690, A284
- Zhao, G., et al. 2012, RAA, 12, 723

<!-- DOIs, checked on Crossref 2026-12-05: 10.1093/mnras/stac3140, 10.1093/mnras/stad799,
10.1051/0004-6361/202449763, 10.1051/0004-6361/201629272, 10.1051/0004-6361/202243969,
10.1093/mnras/stad909, 10.1051/0004-6361/202450185, 10.1086/426387, 10.1051/0004-6361/201937333,
10.1088/1674-4527/12/9/003, 10.1088/1674-4527/12/7/002, 10.3847/1538-4357/ac7c74,
10.3847/1538-3881/aafc33, 10.1109/mcse.2007.55, 10.1038/s41586-020-2649-2 -->

---

**Figure 1.** Gaia DR4 astrometric orbits that entered the triage (grey; central mass function against
period). Coloured symbols mark DPAC's solid black holes the triage kept (blue circles) and dropped at the
parallax cut (orange triangles), DPAC candidates it kept (green squares), and its three systems not on
DPAC's list (yellow diamonds). Mass functions are central values. For distant systems the uncertainty is
large: for the highest point, Gaia BH15, the triage's lower bound is 36 M☉. Plotted with matplotlib by
code written with an AI assistant (Claude).

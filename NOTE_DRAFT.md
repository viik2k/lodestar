<!--
DRAFT for Finn. Not submitted, not public. Target: Research Notes of the AAS (RNAAS).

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
- [ ] Every reference checked against ADS. [verify] marks those not yet checked.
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
DR3. An exploratory search found no credible candidate missing from DPAC's list. The most striking, a
giant with an apparent mass function of 20 M☉, has LAMOST velocities that imply 2.4 M☉ and an
ultraviolet excess that fits a hot companion.

## 1. Context

Three dormant black holes in wide binaries are known from Gaia: BH1 and BH2 from DR3, and BH3 from
pre-release DR4 data (El-Badry et al. 2023a, 2023b; Gaia Collaboration, Panuzzo et al. 2024). Searches
for more are usually designed after the data are in hand, which makes their selection effects hard to
judge. Before Gaia DR4 (2 December 2026) I froze a triage method and a test plan. Here I score the
frozen method against DPAC's own graded list (Gaia Collaboration, Mazeh et al. 2026).

## 2. Method and record

The triage reads Gaia's two-body orbits with an astrometric component (Orbital and AstroSpectroSB1),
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
activity API) shows the plan and code there on 2026-11-30 at 23:33 UTC (commit 354c3a4), 2.5 days before DR4, byte-identical to the final freeze except for the
plan's status line. The freeze itself, recording sha256 hashes, was committed six minutes before the
release to a private server and reached GitHub three days later. The release-night run stopped on an
input/output error. A logged two-line fix (column-name case, and a DataLink parameter ESA had
deprecated) changed no criterion or threshold, and the run completed on 5 December, when DPAC's list may
already have been public. The fix is the only change to the code after the freeze, so the list could not
shape the selection. The runs were carried out by an AI agent on my workstation, at my direction.

## 3. Results

**Known answers.** Gaia BH1, BH2 and BH3 were all recovered. The plan predicted that BH2's DR4 period
would land nearer the spectroscopic 1277 d than DR3's 1352 d; it is 1276.9 d. The earlier run's DR3
lead, which the plan predicted would be refuted, has no DR4 orbit, so it cannot be tested.

**The full triage** kept 25 systems, all in Tier B. DPAC grades 16 of them solid and 6 candidate, and
refutes none. Of DPAC's 71 refuted systems the triage kept none, and of its 29 candidates it kept 6.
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

## 5. No new candidates

In exploratory work I checked whether anything Lodestar flagged is missing from DPAC's list: the
triage, its parallax-relaxed re-run, and a sweep of spectroscopic-only orbits with an RV mass function
of at least 3 M☉. Of 56 such systems, only four are faint enough that a stellar companion of the mass
floor would outshine the whole system. One eclipses and one is a Be star. The other two fail closer
inspection:

- **Gaia DR4 460498563758448512**, a reddened yellow giant with P = 98.2 d, K = 125 ± 4 km s⁻¹ and
  f(M) = 19.8 ± 2.1 M☉ (DR3 found a similar orbit; Jayasinghe et al. 2023 graded it low). Nine nights of
  public LAMOST medium-resolution spectra (2019–2023) recover the period on their own but give
  K = 61.9 ± 0.5 km s⁻¹ at the same systemic velocity, so f(M) = 2.4 M☉. A B6–B8 dwarf of 3.5–5 M☉ at
  its distance could supply both that mass and the star's ultraviolet excess (GALEX NUV, IGAPS U), and
  Gaia's own spectral fits disagree in the way a composite spectrum would make them.
- **Gaia DR4 3132603018036157696**, a rapidly rotating A star (vbroad 244 km s⁻¹) with 12 RV epochs and
  e = 0.35 at P = 3.5 d, which looks like a poor orbit fit.

## 6. Data and code

The plans, frozen code, release-night outputs, exploratory analyses and the full log are at
https://github.com/viik2k/lodestar [Zenodo DOI, if archived]. Freeze record: commits b71cfb5 (DR4 plan and code)
and 92a2af1 (triage method).

*Acknowledgements.* This work used data from the ESA mission Gaia, processed by DPAC [standard Gaia
acknowledgement text], and from LAMOST [standard LAMOST text]. I used an AI assistant (Claude,
Anthropic) to write the analysis code, run the queries and draft this text, all under my direction; I
checked [and rewrote] the text and verified the numbers [wording to match the AAS policy].

*Software:* astroquery, astropy, matplotlib, numpy, pandas [citations and DOIs].

*Facilities:* Gaia, LAMOST, GALEX [verify keywords].

## References [verify every entry against ADS]

- El-Badry, K., Rix, H.-W., Quataert, E., et al. 2023a, MNRAS, 518, 1057 [verify]
- El-Badry, K., Rix, H.-W., Cendes, Y., et al. 2023b, MNRAS, 521, 4323 [verify]
- Gaia Collaboration, Mazeh, T., et al. 2026, arXiv:2612.04279, A&A, accepted [verify]
- Gaia Collaboration, Panuzzo, P., et al. 2024, A&A, 686, L2 [verify]
- Halbwachs, J.-L., Pourbaix, D., Arenou, F., et al. 2023, A&A, 674, A9 [verify]
- Jayasinghe, T., et al. 2023, MNRAS, 521, 5927 [verify]
- Shetye, S., et al. 2024, A&A, 690, A284 [verify]
- Gaia DR4 release, GALEX, IGAPS and LAMOST papers [find citations]

---

**Figure 1.** Gaia DR4 astrometric orbits that entered the triage (grey; central mass function against
period). Coloured symbols mark DPAC's solid black holes the triage kept (blue circles) and dropped at the
parallax cut (orange triangles), DPAC candidates it kept (green squares), and its three systems not on
DPAC's list (yellow diamonds). Mass functions are central values. For distant systems the uncertainty is
large: for the highest point, Gaia BH15, the triage's lower bound is 36 M☉. Plotted with matplotlib by
code written with an AI assistant (Claude).

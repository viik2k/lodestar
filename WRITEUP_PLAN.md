# Write-up plan (draft, for Finn)

A plan, not a draft paper. Nothing has been sent, posted or submitted. Anything public or in Finn's name
needs Finn's go-ahead (AGENTS.md). That covers a note, an arXiv post, or an email to DPAC or another group.

## 1. Do we have a new candidate? No strong one.

> **Update, 2026-12-23.** Two of the 56 below, 5880159842877908352 and 4266094571682171136, are now published as
> black-hole candidates (arXiv:2612.23196, arXiv:2612.21534). We dropped both on the first screen, which only says a
> stellar companion can't be excluded. The table below is kept as it was run.

`src/gaia_dark/dr4_new.py` pools every system Lodestar flagged in DR4 and drops those on DPAC's list at
any grade (`gaiadr4.bh_two_body_orbit`, arXiv:2612.04279). Output: `results/explore_dr4_new_candidates.csv`.
It is exploratory: the pools and the screens were chosen after seeing DR4. The pools are:

- Arm B's release-night rows: 25, of which 22 are on DPAC's list.
- Arm B re-run without the parallax sub-cut: 19 more, of which 18 are on DPAC's list.
- The SB1 sweep: 60, of which 8 are on DPAC's list.

**That leaves 56 systems on nobody's list.** The screens narrow them as follows:

| screen | left | what fails |
|---|---|---|
| a stellar companion of the mass floor would outshine the system (F7 rule) | 4 | giants and hot stars that can hide a star |
| not eclipsing, not a Be or sdB star | 2 | 4103517930549258624 eclipses; 5546523656584044032 is a Be star |
| survives the Gaia-side checks below | 0 | |

**460498563758448512** (G 12.2, l 139°, b −3°, about 3.3 kpc): a yellow giant on a 98.2-day SB1 orbit with
K 125 ± 4 km/s and f(M) 19.8 ± 2.1 M☉.

- *For:* the orbit is real. The light curve's main period, 49.12 d, is half the orbit's to 0.05%. That
  is the ellipsoidal signal of a tidally stretched star, and it is independent of the RVs. Its 0.03 mag
  amplitude fits a star of about 40 R☉, which logg 2.0 also implies. DR3's orbit agrees: 98.7 ± 0.2 d,
  K 149 ± 17 km/s, 1.4σ from DR4.
- *Against: the light centre barely moves.* A dark companion moves the star 1.13 AU (a₁ sin i). That is
  ≥ 0.27 mas at Gaia's parallax, which should show as roughly 0.13–0.24 mas of extra scatter. The
  astrometric excess noise is 0.05 mas, and no astrometric orbit was found. A luminous companion pulls
  the light centre toward the centre of mass. An overestimated K does the same.
- *Against: the spectrum looks composite.*
  - GSP-Phot gives [M/H] −2.4, implausible for a disc star at b −3°.
  - The RVS pipeline fitted 7000–7500 K templates in both DR3 and DR4, not a 5500 K one.
  - GSP-Spec's ANN gives 6400 K and [M/H] −1.0.
  - ESP-ELS calls it type B, and its Hα sign suggests emission.

  That is what a cool giant diluted by a hot star looks like.
- *Settled by LAMOST* (helper session, 2026-12-05): nine nights of public LAMOST spectra find the same
  period but K = 61.9 ± 0.5 km/s, so f(M) = 2.4 M☉, not 19.8. GALEX NUV and IGAPS U excess fit a
  B6–B8 dwarf of 3.5–5 M☉, which matches that mass. Not a black hole. Details: `EXPLORE_DR4.md`,
  "Six non-DPAC objects". In the note it is the worked impostor.

**3132603018036157696** (A star, P 3.49 d): only 12 RV epochs, vbroad 244 km/s and e 0.35 at 3.5 d.
Rapid rotation makes each RV poor, and an orbit that short should be circular, so this is probably a bad
fit. Its luminosity margin is 0.1 mag in any case.

**The rest of the 56** can hide a stellar companion:

- giants that fail F7: Arm B ranks 64, 67 and 76, and relaxed rank 20;
- the B giant 3401898906303342848, a classic stripped-star impostor;
- the short-period A and F stars;
- the sweep's hot, massive stars.

M2's DR3 rank 19 (DR3 4467000291193143808) is also not on DPAC's list, and DR4 gives it no orbit
(UNTESTABLE).

*Checked by the helper session:* no paper discusses it beyond catalogue tables (Jayasinghe+23 grade D).
Of Arm B's three unlisted giants, 5258280842214814336 is a known Cepheid binary (f(M) 0.47 M☉) and
5609675068989104384 is a DPAC follow-up target.

## 2. What the note would say instead

The result worth writing up is the pre-registered test, not a candidate.

**Central claim (pre-registered).** A triage frozen before DR4 was run on all of DR4's orbits. The
release-night run stopped on an I/O error; after the logged fix it completed on 5 December. It kept
25 systems. DPAC's list grades 22 of them: 16 solid and 6 candidate. It refutes none.

- M2 v2.2 was frozen on 2026-11-29. DR4_PLAN and dr4.py were frozen at 21:54 AEDT on 2026-12-02, before
  the 22:00 release. The sha256s are in `comms/log.md`.
- Arm B's input was 21,632 orbits.
- The known-answer arm confirmed Gaia BH1, BH2 and BH3 on DR4. M2's own DR3 lead (rank 19) has no DR4
  orbit.

**Secondary (exploratory, labelled so).**

- Recall is 16 of 26 solids.
- 9 of the misses fail one sub-cut, ϖ/σ > 20000/P. It was calibrated on DR3 (Halbwachs et al. 2023), and
  DR4's longer baseline makes it too strict.
- Dropping the sub-cut after the fact recovers 8 of the 9. The ninth, BH17, also fails the e_ecc sub-cut,
  whose limit is ≤ 0 for P < 22 d.
- Of the 56 systems Lodestar flagged that DPAC does not list, none survived our checks. Two of them have since been
  published by others as black-hole candidates (`EXPLORE_DR4.md`, "Checked against the later DR4 papers").

**Why it is worth a note.** Black-hole candidate lists are usually built after looking at the data. Here
the method was committed before the data, and an independent team's list scored it. The repo was
private until Finn made it public on 2026-12-05. GitHub's server-side record (activity API) shows the plan
and code on GitHub at 2026-11-30T23:33Z, byte-identical to the freeze apart from DR4_PLAN.md's status
line. The freeze commit b71cfb5 was only on Forgejo until 2026-12-05. Anyone can now check this
without logging in: `curl https://api.github.com/repos/viik2k/lodestar/activity?direction=asc` lists
master's creation at 354c3a4, and the frozen files at that commit hash to the FREEZE values. Draft: `NOTE_DRAFT.md`. The
note can report what a small, open pipeline got right (precision), what it missed and why (recall), and
that its screens dropped two systems others then published, which is itself useful.

**Must disclose:**

- dr4.py changed after the release by a logged two-line I/O fix: column-name case, and a DataLink
  parameter ESA had deprecated. No criterion or cut changed.
- The run was done by an AI agent on Finn's workstation, not by Finn as RELEASE_DAY.md assumed.
- DPAC's list uses the same Gaia orbits, so "precision" means agreement with DPAC's vetting. It is not
  independent ground truth.
- The extent of AI assistance, under the journal's policy.

## 3. Venue and shape

- **Research Notes of the AAS** (ROADMAP.md §5). It is short, screened by an editor rather than peer
  reviewed, and indexed in ADS. Rules (fetched 2026-12-05): 1,500 words all-in, abstract required (≤ 150), one
  figure or one table but not both, no charge. AI use must be disclosed, never unsupervised, and the
  text must be the author's; see the header of `NOTE_DRAFT.md`. Affiliation and endorsement rules were
  not stated on the pages fetched.
- **Alternatives, also Finn's call:**
  - a short email to the DPAC authors with the scorecard, as a courtesy or instead of a note;
  - an arXiv-only post, which may need an endorser;
  - nothing beyond the public repo.

**Outline** (RNAAS-length):

1. Context: Gaia BH1–3 and DR4. Pre-registration (2 to 3 sentences).
2. Method: M2 v2.2 triage, Arm A and Arm B, the freeze and its hashes, the deviation.
3. Result: one table. Arm A verdicts, and Arm B's 25 rows against DPAC's grades.
4. Misses: the parallax sub-cut, and the exploratory relaxed re-run.
5. The 56 systems not on DPAC's list and their screens, including the two others published, with 460498563758448512 as the worked impostor case.
6. Data: repo URL, commit hashes, results files.

**The one figure or table.** Arm B's input as companion mass floor against period. Mark DPAC's
solid, candidate and refuted systems, Arm B's 25, and the 9 parallax-cut misses. Sources:

- `results/explore_dr4_dpac_vs_armB.csv`
- `results/dr4_armB_candidates.csv`
- `results/dr4_verdicts.csv`

## 4. Before drafting

1. **The referee's independent DR4 score** (RELEASE_DAY.md §4) is not in `referee/` yet. The note's
   numbers must match it.
2. ~~**The helper's results**~~: done 2026-12-05 (SIMBAD, literature, LAMOST, RNAAS rules).
3. **DPAC's selection** (paper §2): see whether it says why systems like 460498563758448512 were not
   graded.
4. **Finn decides:**
   - whether to write at all, and where;
   - the author line and affiliation ("independent researcher");
   - whether to tell DPAC first;
   - whether to name 460498563758448512.

## What this means

Nothing Lodestar flagged that the Gaia team missed survived our own checks, but two of those stars have since been
published by others as candidates, so our checks were too quick to say no. The one interesting
survivor, a giant on a 98-day orbit, looks more like it has a bright, hot companion star. The story
worth telling is that a method locked before the data came out picked 25 systems, and the Gaia team's
own list agrees with 22 of them and rejects none. That would make a short note, if you want one.

# Lodestar

A search for dormant black holes in Gaia's binary stars, by Finn Henderson (an enthusiast, not an astronomer).

Formerly gaia-dark. The Python package is still `gaia_dark`: the frozen code (`m1.py`, `m2.py`, `dr4.py`)
imports it by that name, and changing it would break their sha256 freeze.

Gaia measures how stars wobble on the sky. A star that wobbles around a companion too heavy to be an
ordinary star, yet gives off no light, may be orbiting a black hole. This project ranks Gaia's orbits by
how heavy the hidden companion must be, weeds out bad fits with checks written down in advance, and was
tested on Gaia DR4, released 2 December 2026, with a method frozen before the release.

Anything found here is a **candidate for follow-up**, not a discovery. Confirming a black hole takes
spectra from a telescope over months.

**How it's made.** Finn directs the work; AI agents (Claude, by Anthropic) write the code, run the
queries and draft the documents. The "referee" is a separate AI agent session that checks the main
agent's work without reading its code. It is not a professional astronomer, and nothing here has been
peer reviewed.

![How heavy the hidden companions look, for 169,222 DR3 orbits](plots/logf_hist.png)

## Where it stands (13 December 2026)

| Step | What it does | Result |
|---|---|---|
| **M1** | Rank all 169,222 Gaia DR3 astrometric orbits by the mass function *f* | Done. The two known black holes come out at rank 26 (Gaia BH1) and 28 (Gaia BH2), in the top 0.02%. |
| **M2** | Checks fixed in advance (`M2_PLAN.md`), run on every orbit with *f* over 0.5 M☉ | Frozen as v2.2. Of the 361 with a trustworthy orbit fit, 3 pass, all Tier B: rank 19, BH1 and BH2. |
| **DR4 test** | Rerun on Gaia DR4 (`DR4_PLAN.md`): Arm A checks the shortlist and Gaia BH3, Arm B runs the M2 checks on every DR4 orbit | Done (5 December, after one logged two-line fix). BH1, BH2 and BH3 CONFIRMED; rank 19 UNTESTABLE (no DR4 orbit). Arm B kept 25 of 21,632 orbits, all Tier B, including all three known black holes. The referee's independent score is still to come. |
| **Against DPAC's list** | Exploratory: Arm B's 25 against the Gaia team's own graded black-hole list (arXiv:2612.04279) | 16 are DPAC "solid", 6 "candidate", none refuted; the other 3 are giants the triage had flagged. It missed 10 of DPAC's 26 solid ones, 9 at one parallax cut. None of the 56 other systems we flagged survived our checks, but two have since been published by others as candidates. Re-tested on DR4's raw transits: none shown dark, 21 have a shining companion, 35 can't be told either way. See `EXPLORE_DR4.md` and `EXPLORE_DROPPED.md`. |
| **Write-up** | A short research note (`NOTE_DRAFT.md`) | Draft, not submitted. |
| **Watch** | Weekly check for new papers on our stars | Running on a private Forgejo runner. |

The release-night record is in `comms/log.md` (FREEZE DR4, DEVIATION, DR4 RUNS 3–6). For the latest,
open the app (below) on its Overview tab.

## Check the record yourself

Git dates are set by the committer, so they prove nothing alone. GitHub's own push record does:

```bash
gh api 'repos/viik2k/lodestar/activity?direction=asc' --jq '.[] | [.timestamp, .ref, .after[0:7]] | @tsv'
```

| When (UTC) | Commit | What |
|---|---|---|
| 2026-11-29 02:58 | `92a2af1` | M2 method frozen (v2.2) |
| 2026-11-30 23:33 | `354c3a4` | First push to GitHub, per GitHub's record. Holds the M2 method and the DR4 plan and code as later frozen, apart from `DR4_PLAN.md`'s status line (`git diff 354c3a4 b71cfb5`). |
| 2026-12-02 10:54 | `b71cfb5` | DR4 freeze, with sha256s, six minutes before the release, on a private server. Reached GitHub on 5 December. |
| 2026-12-02 11:09 | `3826d3c` | First run stopped: the archive named a column `SOURCE_ID`, not `source_id`. Its record was committed on 5 December. |
| 2026-12-05 00:31 | `a13349f` | The only code change since the freeze, logged as a DEVIATION: two lines, no criterion changed. |
| 2026-12-05 01:14 | `9da5e50` | Final outputs (run 6) and their sha256s. |

Every frozen file and release-night output should match the sha256 logged for it:

```bash
sha256sum M2_PLAN.md DR4_PLAN.md RELEASE_DAY.md src/gaia_dark/{m1,m2,dr4}.py results/dr4_{verdicts,neighbourhood,armB_candidates,nss_masses,nss_raw}.csv results/dr4_run.log
```

Then compare with the FREEZE, DEVIATION and DR4 RUNS 3–6 entries in `comms/log.md`.

## Quick start

You need [uv](https://docs.astral.sh/uv/). It installs Python 3.14 and the dependencies for you.

```bash
uv run --extra tui lodestar
```

That opens the terminal app. The M1 tables and charts need `results/ranked.csv`, which is too big for
git. Make it once with:

```bash
uv run python -m gaia_dark.m1
```

Everything else the app shows is already in the repo, apart from the watch (branch `origin/watch`,
fetched from the app's Run tab) and the colour-brightness reference line (`data/gcns_50pc_cmd.csv`,
which `m2` downloads).

## The terminal app

It only reads the record. It never runs the DR4 test or changes a results file, and it writes only to
`exports/` (gitignored).

| Tab | What's on it |
|---|---|
| **1 Overview** | Where each step stands, the shortlist and why each star needs a closer look, the DR4 verdicts, a check that frozen files still match their logged fingerprints, the latest from the watch, and a glossary. |
| **2 Tables** | Every CSV, with the main ones first. Click a column name to sort, type a filter such as `tier == "B"`, and press Enter on a row to open that star. |
| **3 Star** | Type BH1, BH2, BH3, rank 19 or a Gaia source_id. You get a short summary of what the project says about that star, then every row that mentions it. |
| **4 Charts** | Eight charts, each with a note on how to read it. |
| **5 Docs** | The plans, the notebook and the referee's reviews. |
| **6 Run** | Two safe jobs: check the code (the self-checks, offline) and update the watch (`git fetch`). |

Keys: **1–6** switch tabs, **e** saves what's on screen to `exports/` (a CSV or PNG plus Markdown),
**c** copies it as Markdown, **r** reloads, **/** jumps to the table filter, **Esc** leaves a text box,
and **q** quits. A filtered table saved from the app is labelled exploratory, because the filter was
chosen after looking.

The app's own check: `uv run --extra tui python -m gaia_dark.tui --selfcheck`. Make `results/ranked.csv` first
(Quick start), or it stops at the missing table.

## Commands

Each module runs its self-check first. Downloads are cached in `data/` (gitignored) and are not fetched
again; delete a file to refresh it. VizieR, SIMBAD and ESA's archive sometimes go down, so if a fetch
fails, try again later.

| Command | What it does |
|---|---|
| `uv run python -m gaia_dark.m1` | M1: rank DR3 orbits by *f*. Writes `results/ranked.csv`, `results/top50.csv`, `plots/logf_hist.png`. |
| `uv run python -m gaia_dark.m2` | M2: the frozen v2.2 checks. Writes `results/m2_*.csv`. |
| `uv run python -m gaia_dark.dr4 dr3` | The DR4 test rehearsed on DR3 data. Rewrites `results/dr4_rehearsal_dr3*.csv`. |
| `uv run python -m gaia_dark.dr4 preflight` | Release night: checks that DR4's tables and columns are what the code expects. |
| `uv run python -m gaia_dark.dr4` | The real DR4 run, already done (`RELEASE_DAY.md`). Running it again overwrites the release-night records in `results/`; restore them with `git checkout results/`. |
| `uv run python -m gaia_dark.dr4_explore` | Exploratory follow-up on DR4 (`EXPLORE_DR4.md`). Also `dr4_dpac`, `dr4_new`, `dr4_lead`. |
| `uv run python -m gaia_dark.note` | Recomputes and asserts every number in `NOTE_DRAFT.md`, and draws its figure. In a fresh clone it first fetches the 21,632 DR4 orbits Arm B judged, which can sit in ESA's queue. |
| `uv run python -m gaia_dark.watch` | The watch's self-check. With a file (`watch STATE.csv`) it fetches new papers. |
| `python3 -I referee/score.py …` | The referee's independent checks (stdlib only). See each script's header. |

## How the search works

1. **M1, a known-answer test.** For every DR3 orbit, the size of the wobble and the orbit's period give
   the mass function *f*: the hidden companion weighs at least *f* solar masses. If the method works, the
   two black holes already known from Gaia DR3 (BH1 and BH2) should rank near the top. They do. Most
   orbits above them turn out to be bad fits. See `NOTES.md` and `referee/REVIEW.md`.
2. **M2, a shortlist from checks fixed in advance.** `M2_PLAN.md` was written and frozen before it was
   run:
   - **Stage A:** is the orbit fit trustworthy?
   - **Stage B:** is the hidden mass surely above 3 M☉, too heavy for a neutron star?
   - **Stage C:** do Gaia's own velocity measurements agree with the orbit?

   Stars that pass every check but carry a warning flag (a period longer than the data, a giant star, a
   poor fit, …) are Tier B. A clean pass would be Tier A, and none is clean yet.
3. **The DR4 test.** DR4 covers 66 months of data where DR3 covered 34. Arm A gives each shortlisted star,
   plus Gaia BH3, a verdict: CONFIRMED, REFUTED or UNTESTABLE. CONFIRMED means DR4 shows the same orbit
   with a companion over 3 M☉. It is not proof, since DR4 includes DR3's data. Arm B runs the frozen M2
   checks on every DR4 orbit. BH3 was never used to tune anything, so finding it there is an
   out-of-sample check, though an easy one: Gaia's team found BH3 in this same data.
4. **The watch.** `src/gaia_dark/watch.py` runs weekly (`.forgejo/workflows/watch.yml`). It checks SIMBAD
   for new papers on our stars, and arXiv for new Gaia dark-companion papers, and opens an issue in a
   private tracker (`arche/Tasks`) when something is new. It also reads each new paper for the Gaia ids in
   `results/` and says which of our stars it names (`paper_ids.py`). Its state lives on branch `watch`.

What comes after DR4 is in `ROADMAP.md`.

## Rules of the record

- **Pre-register, then look.** A result counts only if its method was committed before it touched the
  data it's judged on. Everything else is labelled exploratory.
- **Frozen means byte-identical.** Each frozen file's sha256 is logged in `comms/log.md` under a FREEZE
  entry, and the referee checks it. The app's Overview shows whether each file still matches.
- **A referee works separately.** `referee/` holds the checks and scores of a separate AI agent session
  that reviews the plans and recomputes results with its own stdlib-only scripts. Only the referee writes
  there. It is a second pair of eyes, not peer review.
- `comms/log.md` is append-only: decisions, freezes and deviations, in order.

## What's where

| Path | What |
|---|---|
| `src/gaia_dark/` | `m1.py`, `m2.py`, `dr4.py` (frozen), `watch.py`, `tui.py` (the app), and the exploratory `dr4_*.py` and `note.py` |
| `results/` | Outputs: the shortlist, the M2 triage, the DR4 rehearsal and release-night run (`dr4_*`), exploratory tables (`explore_*`), the note's figure |
| `M2_PLAN.md`, `DR4_PLAN.md` | The pre-registered methods |
| `RELEASE_DAY.md` | Release night, step by step |
| `EXPLORE_DR4.md`, `EXPLORE_ROW23.md` | Exploratory work after the DR4 run, including the comparison with DPAC's list |
| `NOTE_DRAFT.md`, `WRITEUP_PLAN.md` | The draft research note (not submitted) and its plan |
| `NOTES.md` | The lab notebook: what was done, what surprised us |
| `ROADMAP.md` | The work after DR4 |
| `comms/` | The decision log and notes to the referee |
| `referee/` | The referee's reviews, vetting checklist and independent scripts |
| `AGENTS.md` | Rules for the AI agents working here |
| `data/`, `exports/` | Download cache and app exports (both gitignored) |

## Words used here

- **M☉:** one solar mass, the mass of the Sun.
- **f (mass function):** worked out from the orbit. The hidden companion weighs at least this much.
- **f_lo / M2_min:** a cautious low-end mass that allows for the orbit's error bars. Above 3 M☉ is too
  heavy for a neutron star.
- **DR3 / DR4:** Gaia's third and fourth data releases (2022 and 2026).
- **Tier A / Tier B:** passed every M2 check. Tier B also carries a flag that needs a closer look.

## Licence

The code and docs are MIT: see [LICENSE](LICENSE). The data isn't covered. Gaia data, including the
tables in `results/` and `referee/data/` made from it, keeps ESA's
[Gaia data licence](https://www.cosmos.esa.int/web/gaia-users/license) (CC BY-NC 3.0 IGO). Tables
copied from papers, such as `results/s3_elbadry2024b_table1.csv`, keep their authors' terms.

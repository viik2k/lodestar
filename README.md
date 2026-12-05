# Lodestar

A search for dormant black holes in Gaia's binary stars, by Finn Henderson (an enthusiast, not an astronomer).

Formerly gaia-dark. The Python package is still `gaia_dark`: the frozen code (`m1.py`, `m2.py`, `dr4.py`)
imports it by that name, and changing it would break their sha256 freeze.

Gaia measures how stars wobble on the sky. A star that wobbles around a companion too heavy to be an
ordinary star, yet gives off no light, may be orbiting a black hole. This project ranks Gaia's orbits by
how heavy the hidden companion must be, weeds out bad fits with checks written down in advance, and tests
the shortlist against Gaia DR4 on release night (2 December 2026, 22:00 AEDT).

Anything found here is a **candidate for follow-up**, not a discovery. Confirming a black hole takes
spectra from a telescope over months.

![How heavy the hidden companions look, for 169,222 DR3 orbits](plots/logf_hist.png)

## Where it stands (1 December 2026)

| Step | What it does | Result |
|---|---|---|
| **M1** | Rank all 169,222 Gaia DR3 astrometric orbits by the mass function *f* | Done. The two known black holes come out at rank 26 (Gaia BH1) and 28 (Gaia BH2), in the top 0.02%. |
| **M2** | Checks fixed in advance (`M2_PLAN.md`), run on every orbit with *f* over 0.5 M☉ | Frozen as v2.2. Of the 361 with a trustworthy orbit fit, 3 pass, all Tier B: rank 19, BH1 and BH2. |
| **DR4 test** | Rerun on Gaia DR4 (`DR4_PLAN.md`): Arm A checks the shortlist and Gaia BH3, Arm B runs the M2 checks on every DR4 orbit | Rehearsed on DR3. The real run is on release night. |
| **Watch** | Weekly check for new papers on our stars | Running on the Forgejo runner. |

For the latest, open the app (below) on its Overview tab, or read `NOTES.md`.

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

The app's own check: `uv run --extra tui python -m gaia_dark.tui --selfcheck`.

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
| `uv run python -m gaia_dark.dr4` | Release night: the real DR4 run. Follow `RELEASE_DAY.md`, step by step. |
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
   checks on every DR4 orbit. BH3 was never used to tune anything, so finding it there is the real test.
4. **The watch.** `src/gaia_dark/watch.py` runs weekly (`.forgejo/workflows/watch.yml`). It checks SIMBAD
   for new papers on our stars, and arXiv for new Gaia dark-companion papers, and opens an `arche/Tasks`
   issue when something is new. Its state lives on branch `watch`.

What comes after DR4 is in `ROADMAP.md`.

## Rules of the record

- **Pre-register, then look.** A result counts only if its method was committed before it touched the
  data it's judged on. Everything else is labelled exploratory.
- **Frozen means byte-identical.** Each frozen file's sha256 is logged in `comms/log.md` under a FREEZE
  entry, and the referee checks it. The app's Overview shows whether each file still matches.
- **A referee works separately.** `referee/` holds an independent reviewer's checks and scores. Only the
  referee writes there.
- `comms/log.md` is append-only: decisions, freezes and deviations, in order.

## What's where

| Path | What |
|---|---|
| `src/gaia_dark/` | `m1.py`, `m2.py` (frozen), `dr4.py`, `watch.py`, and `tui.py` (the app) |
| `results/` | Outputs: the shortlist, the M2 triage, the DR4 rehearsal, the neutron-star check (S3) |
| `M2_PLAN.md`, `DR4_PLAN.md` | The pre-registered methods |
| `RELEASE_DAY.md` | Release night, step by step |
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

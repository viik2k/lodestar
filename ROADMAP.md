# After DR4: roadmap

This is a working plan, not a pre-registered one. The DR4 test is `DR4_PLAN.md` and runs once, by
`RELEASE_DAY.md`; nothing here changes it. Every step below that produces a result gets its own plan,
frozen before it touches the data it is judged on, as M2 and DR4 were.

## 0. Release night (2 December 2026, 22:00 AEDT): done

Run once by `RELEASE_DAY.md`; it completed on 5 December after one logged two-line fix. Verdicts and
sha256s are in `comms/log.md` (DR4 RUNS 3–6). Still open: the referee's independent score (§4 there).

It is a one-off by design. DR4 is a fixed catalogue until DR5 (about 2030), so the same code on the same
data gives the same output. What changes over time is outside Gaia: papers on our stars, other surveys'
data, and our own deeper use of DR4. Steps 2 to 5 are about those.

## 1. Read the outcome (first week): done

Read by `DR4_PLAN.md` "How to read the outcome": BH1 and BH2 CONFIRMED and S1 passes, so the
known-answer check holds. `results/dr4_armB_candidates.csv` is committed, so the watch follows its 25
stars. The comparison with DPAC's own black-hole list is exploratory (`EXPLORE_DR4.md`).

## 2. Candidate watch (runs on its own)

`src/gaia_dark/watch.py`, weekly on the Forgejo runner (`.forgejo/workflows/watch.yml`).

- **Stars:** the DR3 shortlist (`results/m2_candidates.csv`), Gaia BH3, and every Tier A/B row of
  `results/dr4_armB_candidates.csv` once it is committed.
- **Sources:** SIMBAD's reference list for each star (a new bibcode means someone published on it) and
  arXiv's newest papers matching Gaia + "black hole" or "dark companion".
- **State:** `seen.csv` on the `watch` branch, append-only, so `git log watch` is the history and master
  never gets a bot commit. A source that is down keeps its old rows, so nothing reads as new.
- **Where to read it:**
  - **`arche/Tasks` issues** titled "Lodestar watch *date*", one for each week with something new
    (opened with the repo secret `TASK_TOKEN`). They are labelled `claude`, so Bronson reads the
    papers and says in the issue whether any changes a candidate's status. A paper that refutes or
    confirms one of our stars is the main event to wait for.
  - **Actions → watch → a run → the Watch step:** that week's new items, and one line per source
    (rows fetched, or why it failed). A red run means a source failed and its old state was kept.
  - **`seen.csv` on branch `watch`:** everything seen so far. Each weekly commit's diff is that week's
    additions. The first fetch of each source is recorded without being reported.
- **Not yet:** other surveys' radial velocities (LAMOST, APOGEE / SDSS-V) and TESS light curves. Each is a
  cross-match per star; add one when a candidate needs it, not before.

## 3. Which DR3 orbits survive DR4 (weeks to months, exploratory)

DR4 refits every star DR3 had an orbit for: 168,065 astrometric orbits (134,598 Orbital and 33,467
AstroSpectroSB1, in `data/I_357_*`). Whether each one comes back, with a period that agrees (Arm A
criterion 2), is a label we get for free.

- **First, just count:** the survival rate against DR3's own quality numbers (significance, goodness of
  fit, P against the 1038 d span, a0 significance, RUWE). That alone says how much to trust a DR3-only
  orbit, and it puts a number on Arm B's expected false-positive rate.
- **Then, if the counts show structure:** a classifier on DR3-only features predicting survival, to rank
  candidates by how likely their orbit is real. Fix the train/test split and the metric before training.
  Applied to DR4 orbits it predicts DR5 survival only roughly, since DR4 has about twice the epochs.
- **Needs:** DR4 orbits for all 168,065 sources, more than ARI's 100,000-row async cap, so ESA's archive
  with a login, or a split query. A few hundred MB; the workstation is enough.

## 4. Search DR4's raw measurements (months, the ML step)

DR4 is the first release to publish every individual measurement (epoch astrometry and RVs) for every
star, not just the orbits Gaia fitted. The current pipeline only sees stars that already have a fitted
orbit. Systems Gaia did not fit (periods longer than DR4's 66 months, like BH3's 11.6 years, or failed
fits) leave other traces: excess RUWE, a proper motion that changed between DR3 and DR4, and residuals in
the epoch positions.

1. **Cheap screen:** RUWE and the DR3 → DR4 proper-motion change over the whole catalogue, a TAP query.
2. **ML screener:** with only three known Gaia black holes there is nothing to train on, so train on
   simulated ones. Inject binaries with dark companions into Gaia's real scanning pattern, train a model to
   spot their signature in epoch data, and measure how many simulated systems it recovers before it sees a
   real star. Freeze the model and its threshold before applying it to DR4.
3. **Full orbit fit** for the few hundred stars the screener ranks highest, then the same mass-function
   and RV checks as Arm B.

**Others are on the same path (noted 2026-12-23).** Çetin (arXiv:2612.02630, archived before DR4) puts a lower limit on a
dark companion's mass from a partial orbit, minimised over period and eccentricity, uses the DR3 → DR4 proper-motion
mismatch as the prefilter, and plans a candidates paper. OpenOrbit (arXiv:2612.30798) searches epoch astrometry to 10,000 d and
flags poorly constrained long orbits; Gaia's Eleven (arXiv:2612.33435) covers G < 16. Compare the screener with these
before freezing it, and say what it can still find that they won't.

The epoch data is far too large to download whole; it is read per star through DataLink. Training and
fitting are heavy compute, so they belong on CT123 `ai-lab` (16 GB, `/lab` 200 GB, parked since
2026-10-09; restarting it is Finn's call), one heavy job at a time on alduin.

## 5. A candidate that survives

"Follow-up" means spectra over months to measure the star's orbit directly. We can't take them. What we
can do: check the public surveys for existing spectra (step 2's "not yet"), write the candidate up as a
short note (Research Notes of the AAS), or send it to a group that does this work. Each of these is
public or speaks for Finn, so each needs Finn's go-ahead.

## 6. DR5 (about 2030)

The full 10.5-year mission. The same pattern again: plan, freeze, run once, referee.

## Where each part runs

| Part | Where | Who starts it |
|---|---|---|
| Release-night run | Workstation | Finn, by `RELEASE_DAY.md` |
| Candidate watch | Forgejo runner on CT101, weekly | The schedule; also *Run workflow* in Forgejo |
| Reading the watch's papers | Bronson on CT124 | The watch, by labelling its issue `claude` |
| Agent work on steps 3 and 4 | Bronson on CT124, from an `arche/Tasks` issue | Finn adds the `claude` label |
| Training and big fits (step 4) | CT123 `ai-lab`, once restarted | Finn |

Agents follow `AGENTS.md` in this repo.

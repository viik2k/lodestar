# Gaia DR4 release day: runbook

Gaia DR4 is released 2 December 2026 at about 12:00 CET (22:00 AEDT). The test is fixed in
`DR4_PLAN.md`; this file only says what to run and in which order. Nothing here changes the method.

## 0. Before the release (user's call)

The freeze happens when the user says so, before 12:00 CET (22:00 AEDT) on 2 December:

```bash
sha256sum DR4_PLAN.md src/gaia_dark/dr4.py src/gaia_dark/m2.py
```

The hashes are logged in comms/log.md as FREEZE DR4, committed, and sent to the referee. No `gaiadr4`
query and no DR4 number (including Gaia's BH3 pre-release values) is read before that commit.

Last dry check, on DR3 only (self-checks, then the full rehearsal):

```bash
uv run python -m gaia_dark.dr4 dr3
```

## 1. Is the archive up?

ESA served an HTML "Archive down for maintenance" page with HTTP 200 on 29 Nov 2026, so a 200 code
alone proves nothing. The archive is up only when this prints a VOTable, not HTML:

```bash
curl -s "https://gea.esac.esa.int/tap-server/tap/sync?REQUEST=doQuery&LANG=ADQL&QUERY=SELECT+TOP+1+source_id+FROM+gaiadr4.gaia_source" | head -5
```

Expect it to be slow or overloaded for hours after the release. If a mirror serves `gaiadr4` (ARI
Heidelberg did for DR3), point the script at it with the `DR4_TAP` environment variable and log that
as a deviation. The script prints the TAP it used. The epoch RVs always come from ESA's DataLink.
A mirror may not finish Arm B. Arm B's big query runs async, and on 29 Nov ARI's anonymous async queue
was stuck: a 5-row job sat QUEUED. ARI also caps async results at 100,000 rows.

## 2. Preflight: do the tables and columns exist?

```bash
uv run python -m gaia_dark.dr4 preflight
```

This checks every table and column `dr4.py` reads against the released `TAP_SCHEMA`; it prints how
many schema rows came back, and 0 means the service names tables differently, not that everything was
renamed. Then, for Orbital and AstroSpectroSB1 separately (20 rows each), it checks that `correlations`
parses to the documented size with ρ(ϖ, a0) ≠ 0, that `semi_major_axis` is filled, and that
`a_thiele_innes` is empty. A Thiele–Innes Orbital vector has the same 66 entries, so only that last check
tells the two layouts apart. It reads no results, and it ends with PREFLIGHT PASS or FAIL.

On FAIL:
- **A renamed column or table:** find the new name in the released data model. Edit only that name
  in `NSS`, `SRC` or `JOINS` in dr4.py. Log the old name, the new name and the source in comms/log.md
  as a DEVIATION **before** the real run, then re-run the preflight.
- **Content that is really gone** (not just renamed): don't improvise. Log it, and decide with the
  referee how the plan's affected criterion reads. Under the plan, that criterion is then untestable.
- **correlations doesn't parse** (a different layout or size): the plan's fallback applies. f_lo uses
  diagonal errors (`f_lo_diag`). Log it.
- **a_thiele_innes is filled:** DR4 shipped Thiele–Innes after all. The plan's Thiele–Innes fallback
  (`dr3_as_dr4`) applies, as a logged deviation.

One check by hand, because the epoch-RV table is DataLink-only and the preflight can't see it. In the
released data model, read the `outlier_status` table (§17.2 in the draft) and the `rv_amplitude_robust`
entry. The draft's statuses with an RV outlier are {1, 4, 5, 6, 9, 11, 13, 15}. Its rows 1–7 are not in
binary order, so a "fixed" binary layout would give {1, 3, 5, 7, 9, 11, 13, 15}. If the released set
differs, edit only `OUTLIER` in dr4.py to the released RV set. Log the old set, the new set and the
source as a DEVIATION **before** the run.

## 3. The run

```bash
uv run python -m gaia_dark.dr4 2>&1 | tee results/dr4_run.log
```

It writes:

| File | What |
|---|---|
| `results/dr4_verdicts.csv` | Arm A: CONFIRMED / REFUTED / UNTESTABLE for BH1, BH2, BH3, rank 19 |
| `results/dr4_neighbourhood.csv` | the DR3 → DR4 match rows |
| `results/dr4_armB_candidates.csv` | Arm B: the frozen triage over every DR4 orbit |
| `results/dr4_nss_masses.csv` | Gaia's own masses (reported, not used) |
| `data/gaiadr4_armB.csv`, `data/dr4_rvs_epochs.csv`, `data/dr4_armB_rvs_epochs.csv` | download caches |

Every `DEVIATION:` line in the log is copied into comms/log.md. That includes the count of orbit rows
whose `correlations` vector was the wrong size, so their f_lo was computed without correlations. The main one to expect is that the
epoch-RV fetch fails (ESA DataLink overloaded). That makes criterion 5 untestable for Orbital rows,
and the plan says it must never be silent. Two others are pre-registered. "no outlier_status column" means the
epoch filter used `rv_validity_flag` alone, as the plan allows (the draft defines `outlier_status` in
§17.2, so this is only a guard). "row count … is round" means the Arm B fetch may have been cut off at a server row cap.

**Arm B waits.** The line "Arm B: async query …" means the big query is queued at the archive. It
prints nothing until it finishes, which can take hours on release day. Arm A's verdicts are already
in `results/dr4_verdicts.csv` by then. Ctrl-C is safe; re-running repeats Arm A's small queries and
resubmits Arm B. The log then gives the row count (DR3's equivalent cut gave 371 rows).

**Re-runs** reuse the caches in `data/`. To fetch again (e.g. after a failed epoch fetch), delete
only that cache file and re-run. A re-run with no code change is not a deviation. A re-run after a
code change is logged with the diff and its reason.

## 4. Hand-off and scoring

1. Log in comms/log.md: the sha256 of each output file, the deviations, and the verdict table.
2. Send the referee the sha256s. The referee fetches and scores independently, not from our files:

   ```bash
   python3 -I referee/dr4_fetch.py referee/data/dr4
   ```

   ```bash
   python3 -I referee/dr4_score.py referee/data/dr4
   ```

   The referee also builds its own criterion 5 (the RV-curve check) after the freeze.
3. Any disagreement between the two verdict tables is reported as it is. Neither side edits to agree.
4. The outcome is read by DR4_PLAN.md's "How to read the outcome", not reinterpreted afterwards.

## Not exercised before the release

These were built from the draft data model but have never touched real DR4 data:
- the DR3 → DR4 match (`dr3_neighbourhood`);
- DR4's real `correlations` arrays (the preflight checks they parse; the padding TAP adds is handled);
- the DataLink epoch-RV download (ESA was down for the rehearsal; astroquery 0.4.11 lists
  `EPOCH_PARAMETERS_RVS_SINGLE` as valid), and whether its table has `outlier_status`;
- Arm B's async fetch (ESA was down and ARI's async queue was stuck; its WHERE clause can't be
  tried on DR3, which has no `semi_major_axis`);
- the Orbital epoch-RV fit on real epochs.

The preflight and the `DEVIATION:` lines are there so a surprise in any of these shows up, not passes.

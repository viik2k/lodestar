"""Terminal UI for gaia-dark: where the project stands, the tables, one star, charts, the docs, and two
safe jobs. Exploratory tooling: it reads the record and never changes it.

    uv run --extra tui gaia-dark                                   # the app
    uv run --extra tui python -m gaia_dark.tui --selfcheck         # headless check

It reads results/, referee/, data/, comms/ and the `watch` branch, and writes only to exports/
(gitignored): `e` saves what is on screen there, `c` copies it as Markdown. The DR3 rehearsal, the DR4
preflight and the DR4 run stay on the command line (RELEASE_DAY.md).
"""
import asyncio
import functools
import hashlib
import io
import math
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from rich.text import Text
from textual import work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import (Button, Collapsible, DataTable, Footer, Header, Input, Label, ListItem, ListView, Log,
                             Markdown, MarkdownViewer, Static, TabbedContent, TabPane)
from textual_plotext import PlotextPlot

from gaia_dark.dr4 import NAMES, T_DR4
from gaia_dark.m1 import BH1, BH2, DATA, RESULTS, ROOT
from gaia_dark.m2 import RIDGE, T_BASE, ms_ridge
from gaia_dark.watch import SEED, clean

EXPORTS = ROOT / "exports"
RELEASE = datetime(2026, 12, 2, 11, 0, tzinfo=timezone.utc)  # 12:00 CET = 22:00 AEDT (RELEASE_DAY.md)
WATCH = "watch:seen.csv"  # the watch's state, read from branch origin/watch
ID_COLS = ["source_id", "dr3_source_id", "Source", "star"]  # read as text: 19-digit ids don't survive float64
LIMIT, CLIP_ROWS = 1000, 100  # rows drawn in a table; rows copied to the clipboard
FROZEN = ["M2_PLAN.md", "src/gaia_dark/m2.py", "results/m2_candidates.csv", "DR4_PLAN.md", "src/gaia_dark/dr4.py",
          "src/gaia_dark/m1.py", "RELEASE_DAY.md", "results/dr4_verdicts.csv", "results/dr4_neighbourhood.csv",
          "results/dr4_armB_candidates.csv", "results/dr4_nss_masses.csv"]
TABLES = {  # the tables to start from: (list label, what it is). Every other CSV is listed after these.
    "results/dr4_verdicts.csv": ("DR4 Arm A: verdicts", "the DR4 test's verdict for each shortlisted star"),
    "results/dr4_armB_candidates.csv": ("DR4 Arm B: candidates", "candidates from the search of every DR4 orbit"),
    "results/m2_candidates.csv": ("The shortlist", "the stars that passed every M2 check"),
    "results/m2_triage.csv": ("M2: every orbit checked", "each heavy-looking DR3 orbit, and the check it stopped at"),
    "results/dr4_rehearsal_dr3.csv": ("DR4 Arm A: rehearsal", "Arm A run on DR3 data to test the code"),
    "results/dr4_rehearsal_dr3_armB_candidates.csv": ("DR4 Arm B: rehearsal", "Arm B run on DR3 data to test the code"),
    "results/top50.csv": ("M1: top 50", "the 50 DR3 orbits with the largest f"),
    "results/ranked.csv": ("M1: every orbit", "all DR3 orbits with a good parallax, ranked by f"),
    "results/m2_s3.csv": ("S3: neutron-star check", "our lower mass limit against 21 published neutron-star masses"),
    WATCH: ("Watch: everything seen", "papers the watch has found (branch origin/watch)"),
}
DOCS = {"README.md": "Start here (README)",
        "ROADMAP.md": "Roadmap: after DR4", "RELEASE_DAY.md": "Release night, step by step", "DR4_PLAN.md": "DR4 test plan",
        "M2_PLAN.md": "M2 plan (frozen)", "NOTES.md": "Lab notebook", "AGENTS.md": "Rules for the agents",
        "comms/log.md": "Log of decisions", "comms/to-referee.md": "Notes to the referee",
        "referee/REVIEW.md": "Referee: review of M1", "referee/M2_PLAN_REVIEW.md": "Referee: M2 plan review",
        "referee/M2_SCORE.md": "Referee: M2 score", "referee/DR4_PLAN_REVIEW.md": "Referee: DR4 plan review",
        "referee/VETTING.md": "Referee: vetting checklist"}
FAILS = {"A1": "not a usable kind of orbit", "A2": "the orbit failed the quality cuts",
         "B1": "the hidden mass is not surely above 3 M☉", "C1": "Gaia's own RVs disagree with the orbit"}  # M2_PLAN.md
FLAGS = {"F1": "period near a Gaia scanning pattern", "F2": "period longer than the data span",
         "F3": "two parallaxes disagree", "F4": "the visible star is a giant", "F5": "may be two sources blended",
         "F6": "the orbit fits the data poorly", "F7": "the companion could be an ordinary star",
         "F8": "Gaia's RVs can't test it"}  # M2_PLAN.md, Flags
GLOSSARY = """## Words used here

- **M☉**: one solar mass, the mass of the Sun.
- **f (mass function)**: worked out from the orbit. The hidden companion weighs at least f, so a big f means a heavy companion.
- **f_lo** is a cautious low-end f, allowing for the orbit's error bars. **M2_min** is the least the companion could weigh; above 3 M☉ is too heavy for a neutron star.
- **Tier A / Tier B**: passed every check. Tier B also has a flag: something that needs a closer look.
- **CONFIRMED / REFUTED / UNTESTABLE**: the DR4 test's verdict on a star. CONFIRMED means DR4 shows the same orbit and a companion over 3 M☉. It is not proof of a black hole.
- **Candidate**: worth following up. Confirming a black hole takes spectra over months.
"""
SELFCHECKS = ("from gaia_dark import m1, m2, dr4, watch; m1._selfcheck(); m2._selfcheck(); dr4._selfcheck(); "
              "watch._selfcheck(); print('m1, m2, dr4 and watch self-checks pass')")
RUNS = [("Check the code", "Runs each module's built-in test. Offline, about a minute, changes no files.",
         [sys.executable, "-c", SELFCHECKS], "All self-checks passed."),
        ("Update the watch", "Fetches the watch's latest finds from Forgejo (git fetch). Changes none of your files.",
         ["git", "fetch", "origin", "watch"], "Watch updated. The Overview and the Watch table show the latest.")]


# ---- data ----------------------------------------------------------------------------------------------

def tables() -> list[str]:
    """Every CSV the project made or reads (repo-relative), plus the watch state: TABLES first."""
    every = [p.relative_to(ROOT).as_posix() for d in (RESULTS, ROOT / "referee" / "data", DATA)
             for p in sorted(d.rglob("*.csv")) if "old-" not in p.as_posix()] + [WATCH]
    return [t for t in TABLES if t in every] + [t for t in every if t not in TABLES]


@functools.cache
def load(name: str) -> pd.DataFrame:
    if name == WATCH:
        p = subprocess.run(["git", "show", f"origin/{WATCH}"], cwd=ROOT, capture_output=True, text=True)
        if p.returncode:
            raise FileNotFoundError(p.stderr.strip() or "no origin/watch branch")
        return pd.read_csv(io.StringIO(p.stdout), dtype=str, keep_default_na=False)
    return pd.read_csv(ROOT / name, dtype=dict.fromkeys(ID_COLS, str), low_memory=False)


def first(*names: str) -> str:
    """The first of these results files that exists (the real DR4 output before its rehearsal)."""
    return next((n for n in names if (ROOT / n).exists()), names[-1])


def fmt(v) -> str:
    if isinstance(v, float):
        return "" if np.isnan(v) else f"{v:.4g}"
    return str(v)


def md_table(df: pd.DataFrame) -> str:
    """Markdown table. Cells go through watch.clean: one line, no link syntax, no @-mentions."""
    row = lambda xs: "| " + " | ".join(clean(fmt(x)).replace("|", "\\|") for x in xs) + " |"  # noqa: E731
    return "\n".join([row(df.columns), "|" + "---|" * len(df.columns)] + [row(r) for r in df.itertuples(index=False)]) + "\n"


def explain_flags(flags) -> str:
    """'F1_scanlaw;F8_rv_untested' -> plain words."""
    return "; ".join(FLAGS.get(f[:2], f) for f in str(flags).split(";")) if isinstance(flags, str) and flags else ""


def countdown(now: datetime | None = None) -> str:
    s = (RELEASE - (now or datetime.now(timezone.utc))).total_seconds()
    if s <= 0:
        return "Gaia DR4 released 2 Dec 2026"
    return f"Gaia DR4 in {int(s // 86400)} d {int(s % 86400 // 3600)} h {int(s % 3600 // 60)} min (2 Dec, 22:00 AEDT)"


def integrity() -> pd.DataFrame:
    """Each frozen (or to-be-frozen) file's sha256 now, and where comms/log.md gives that exact hash, in full
    or as `abcd1234…ef`. state: frozen (under a FREEZE heading), logged (elsewhere), or "" (not in the log)."""
    log = (ROOT / "comms" / "log.md").read_text().splitlines()
    heads = [""] * len(log)
    for i, line in enumerate(log):
        heads[i] = line.lstrip("# ") if line.startswith("#") else heads[i - 1] if i else ""
    rows = []
    for f in FROZEN:
        if not (ROOT / f).exists():
            continue
        h = hashlib.sha256((ROOT / f).read_bytes()).hexdigest()
        hits = [i for i, line in enumerate(log) if h in line or any(
            h.startswith(a) and h.endswith(b) for a, b in re.findall(r"([0-9a-f]{6,})…([0-9a-f]{2,})", line))]
        frz = [i for i in hits if re.search(r"\bFREEZE\b", heads[i])]
        i = (frz or hits or [None])[-1]
        rows.append([f, h, "frozen" if frz else "logged" if hits else "",
                     "" if i is None else f"line {i + 1}", "" if i is None else heads[i]])
    return pd.DataFrame(rows, columns=["file", "sha256", "state", "logged at", "under"])


def plan_state(plan: str) -> str:
    """The start of a plan's own Status line: 'frozen as v2.2 on …' or 'draft, not frozen'."""
    line = next((x for x in (ROOT / plan).read_text().splitlines() if x.startswith("Status:")), "Status: unknown")
    return re.split(r" \(|\. ", line.removeprefix("Status:").replace("*", "").strip())[0].rstrip(".")


def named(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(name=df.source_id.map(lambda s: NAMES.get(int(s), "") if str(s).isdigit() else ""))


def _safe(fn) -> list[str]:
    try:
        return fn()
    except FileNotFoundError as e:
        return [f"_missing: {e.filename or e}_"]
    except Exception as e:  # noqa: BLE001  a file with other columns (say, DR4's) mustn't take the app down
        return [f"_could not build: {type(e).__name__}: {e}_"]


def _m1():
    r = load("results/ranked.csv")
    ranks = [f"{n} is rank {h['rank'].iloc[0]}" for s, n in ((BH1, "Gaia BH1"), (BH2, "Gaia BH2"))
             if len(h := r[r.source_id == str(s)])]
    return [f"- **M1, done.** Ranked {len(r):,} DR3 orbits by f. The two known black holes come out near the top: "
            f"{' and '.join(ranks) or 'neither found'}."]


def _m2():
    t = load("results/m2_triage.csv")
    return [f"- **M2, {plan_state('M2_PLAN.md')}.** Of the {len(t)} orbits with f over 0.5 M☉ and a usable orbit, "
            f"{(t.tier != 'fail').sum()} passed every check: the shortlist."]


def _shortlist():
    c = named(load("results/m2_candidates.csv"))
    rows = pd.DataFrame({"star": c.name.where(c.name != "", c.source_id), "tier": c.tier,
                         "period (days)": c.period_d.round(0), "f_lo (M☉)": c.f_lo, "M2_min (M☉)": c.m2_min,
                         "needs a closer look because": c["flags"].map(explain_flags)})
    return [md_table(rows)]


def _dr4():
    a = first("results/dr4_verdicts.csv", "results/dr4_rehearsal_dr3.csv")
    b = first("results/dr4_armB_candidates.csv", "results/dr4_rehearsal_dr3_armB_candidates.csv")
    v, c = load(a), load(b)
    tiers = ", ".join(f"Tier {k}: {n}" for k, n in c.tier.value_counts().items()) or "none"
    return [("**Not run yet.** Below is the rehearsal on DR3 data, run to test the code; the real run is on release night."
             if "rehearsal" in a else f"From the release-night run (`{a}`)."), "",
            "**Arm A**, the verdict for each star:", "",
            *(f"- {r.name}: **{r.verdict}**" + (f" ({r.note})" if isinstance(r.note, str) and r.note else "")
              for r in v.itertuples()), "",
            f"**Arm B**, the same checks on every orbit: {tiers}."]


def _record():
    word = {"frozen": "✓ frozen, matches its FREEZE entry", "logged": "logged, but not in a FREEZE entry",
            "": "not in the log"}
    return ["Each file's fingerprint (sha256) now, checked against `comms/log.md`:", "",
            *(f"- `{r.file}`: {word[r.state]}" for r in integrity().itertuples())]


def _watch():
    w = load(WATCH)
    new = w[w.key != SEED].sort_values("date", ascending=False)
    return [f"{len(new)} items so far. Newest:", "",
            *(f"- {clean(r.title)} ({r.date})" for r in new.head(5).itertuples())]


def overview() -> str:
    out = [f"# {countdown()}", "",
           "gaia-dark looks for black holes hiding in Gaia's binary stars: a star that wobbles around a companion "
           "too heavy to be an ordinary star, which seems to give off no light. Anything found here is a candidate "
           "for follow-up, not a discovery.", "",
           "## Where things stand", "", *_safe(_m1), *_safe(_m2),
           f"- **DR4 test, {plan_state('DR4_PLAN.md')}.** On release night it checks the shortlist against DR4 "
           "(Arm A) and runs the same checks on every DR4 orbit (Arm B).", ""]
    for title, fn in (("The shortlist", _shortlist), ("DR4 test", _dr4), ("Record check", _record),
                      ("Latest from the watch", _watch)):
        out += [f"## {title}", "", *_safe(fn), ""]
    return "\n".join(out + [GLOSSARY])


def resolve(q: str) -> str | None:
    """A source_id from what was typed: digits anywhere, or a name (BH1, Gaia BH2, rank 19)."""
    k = q.strip().lower()
    for sid, name in NAMES.items():
        if k in (name.lower(), name.lower().removeprefix("gaia ")):
            return str(sid)
    m = re.search(r"\d{6,}", q)
    return m.group() if m else None


def _story(found: dict) -> list[str]:
    """What the main tables say about one star, in a few lines."""
    out = []
    if (r := found.get("results/ranked.csv")) is not None:
        out.append(f"- **M1**: rank {r['rank'].iloc[0]:,} by f, with f = {r.f_Msun.iloc[0]:.2f} M☉ "
                   "(the hidden companion weighs at least this).")
    if (t := found.get("results/m2_triage.csv")) is not None:
        x = t.iloc[0]
        out.append(f"- **M2**: stopped at check {x.fail}: {FAILS.get(x.fail, x.fail)}." if isinstance(x.fail, str) else
                   f"- **M2**: passed every check, Tier {x.tier}." +
                   (f" Flags: {explain_flags(x['flags'])}." if explain_flags(x['flags']) else ""))
    elif r is not None:
        out.append("- **M2**: not checked (f under 0.5 M☉, or not a usable orbit).")
    for key in ("results/dr4_verdicts.csv", "results/dr4_rehearsal_dr3.csv"):
        if (v := found.get(key)) is not None:
            out.append(f"- **DR4 test{' (rehearsal on DR3)' if 'rehearsal' in key else ''}**: {v.verdict.iloc[0]}.")
            break
    return out or ["- In none of the main tables."]


def star(sid: str) -> str:
    """What the project says about one source, then every row of every table that holds it, as Markdown."""
    name = NAMES.get(int(sid), "")
    found = {}
    for t in tables():
        try:
            df = load(t)
        except Exception:  # noqa: BLE001  a missing or unreadable table just isn't searched
            continue
        col = next((c for c in ID_COLS if c in df and (df[c] == sid).any()), None)
        if col is not None:
            found[t] = df[df[col] == sid].reset_index(drop=True)
    out = [f"# {name or 'Gaia DR3 ' + sid}", "",
           f"Gaia DR3 {sid} · [SIMBAD](https://simbad.cds.unistra.fr/simbad/sim-id?Ident=Gaia+DR3+{sid}) · "
           f"[Gaia archive](https://gea.esac.esa.int/archive/)", "", "## In this project", "", *_story(found), ""]
    if found:
        out += ["## All the numbers", ""]
    for t, rows in found.items():
        tr = rows.T
        tr.columns = ["value"] if len(rows) == 1 else [f"row {i + 1}" for i in range(len(rows))]
        tr.insert(0, "field", tr.index)
        out += [f"### {TABLES[t][0] + ' · ' if t in TABLES else ''}{t}", "", md_table(tr), ""]
    return "\n".join(out)


# ---- charts: one spec, drawn by plotext in the terminal and by matplotlib for PNG -------------------------

def chart(title, xlabel, ylabel, series, logx=False, logy=False, yrev=False, note=""):
    """series: [(kind, label, x, y)], kind in scatter | line | bar. note: how to read it, in plain words."""
    return dict(title=title, xlabel=xlabel, ylabel=ylabel, series=series, logx=logx, logy=logy, yrev=yrev, note=note)


def _by_tier(d: pd.DataFrame, x: str, y: str) -> list:
    return [("scatter", lab, g[x], g[y]) for lab, g in
            (("failed", d[d.tier == "fail"]), ("Tier B", d[d.tier == "B"]), ("Tier A", d[d.tier == "A"])) if len(g)]


def c_logf():
    r = load("results/ranked.csv")
    lf = np.log10(r.f_Msun[r.f_Msun > 0])
    n, e = np.histogram(lf, bins=200)
    s = [("line", f"{len(r):,} orbits", ((e[:-1] + e[1:]) / 2)[n > 0], n[n > 0])]
    for sid, name in ((BH1, "Gaia BH1"), (BH2, "Gaia BH2")):
        f = r.f_Msun[r.source_id == str(sid)]
        if len(f):
            s.append(("line", f"{name}  f = {f.iloc[0]:.1f}", [np.log10(f.iloc[0])] * 2, [1, n.max()]))
    return chart("M1: how heavy the hidden companions look", "log10 f [Msun]", "orbits", s, logy=True,
                 note="How many DR3 orbits have each value of f (results/ranked.csv). Most companions are light, on "
                      "the left. The two known black holes are the upright lines. The far-right tail is mostly bad "
                      "orbit fits, not black holes (referee/REVIEW.md).")


def c_stages():
    t = load("results/m2_triage.csv")
    k = t.fail.map(lambda x: f"fail {x}", na_action="ignore").fillna("Tier " + t.tier.astype(str)).value_counts()
    return chart("M2: where the orbits stop", "", "orbits", [("bar", "orbits", list(k.index), list(k))],
                 note="Each heavy-looking orbit goes through the checks in turn (results/m2_triage.csv). "
                      + " ".join(f"{a[5:]}: {FAILS[a[5:]]}." for a in k.index if a[5:] in FAILS)
                      + " Tier B passed everything, with a flag.")


def c_cmd():
    d = load("results/m2_triage.csv")
    s = _by_tier(d, "bp_rp", "M_G")
    if RIDGE.exists():  # never downloads from here
        x, y = ms_ridge()
        s.insert(0, ("line", "ordinary nearby stars", x, y))
    return chart("M2: colour and brightness", "colour BP-RP (redder ->)", "brightness M_G (brighter up)", s, yrev=True,
                 note="Each star's colour against how bright it really is (results/m2_triage.csv). Ordinary nearby "
                      "stars lie along the line (data/gcns_50pc_cmd.csv). A star well above the line is not an "
                      "ordinary dwarf: it may be a giant, or have a bright companion.")


def c_pf():
    d = load("results/m2_triage.csv")
    s = _by_tier(d, "period_d", "f_Msun")
    s.append(("line", f"DR3 span {T_BASE:.0f} d", [T_BASE] * 2, [d.f_Msun.min(), d.f_Msun.max()]))
    return chart("M2: orbit period against f", "period [d]", "f [Msun]", s, logx=True, logy=True,
                 note=f"How long each orbit takes against f (results/m2_triage.csv). The upright line is how long "
                      f"DR3 watched ({T_BASE:.0f} days): an orbit longer than that was not seen all the way round, so "
                      "it is less certain.")


def c_s3():
    d = load("results/m2_s3.csv").dropna(subset=["m2_min", "M2_pub"])
    bad = d.bound_violated.astype(str).eq("True")
    hi = max(d.m2_min.max(), d.M2_pub.max())
    s = [("scatter", "below the line", d.M2_pub[~bad], d.m2_min[~bad]),
         ("scatter", "above the line", d.M2_pub[bad], d.m2_min[bad]), ("line", "y = x", [0, hi], [0, hi])]
    return chart("S3: testing our lower mass limit", "published mass [Msun]", "our M2_min [Msun]", s,
                 note=f"For {len(d)} known neutron-star binaries (El-Badry+2024b), our least possible companion mass "
                      "against the published mass (results/m2_s3.csv). A lower limit should never sit above the line.")


def c_periods():
    a = first("results/dr4_verdicts.csv", "results/dr4_rehearsal_dr3.csv")
    v = load(a).dropna(subset=["P3", "P4"])
    s = [("scatter", r.name, [r.P3], [r.P4]) for r in v.itertuples()]
    lo, hi = v[["P3", "P4"]].min().min() * 0.8, v[["P3", "P4"]].max().max() * 1.2
    s.append(("line", "same period", [lo, hi], [lo, hi]))
    rehearsal = "rehearsal" in a
    return chart("DR4 Arm A: the period, DR3 and DR4" + (" (rehearsal)" if rehearsal else ""),
                 "DR3 period [d]", "DR4 period [d]", s, logx=True, logy=True,
                 note=f"Each star's period in DR3 against DR4 ({a}). On the line means DR4 found the same orbit."
                      + (" This is the rehearsal, DR3 against itself, so every point is on the line." if rehearsal else ""))


def c_armb():
    b = first("results/dr4_armB_candidates.csv", "results/dr4_rehearsal_dr3_armB_candidates.csv")
    d = load(b)
    T = T_BASE if "rehearsal" in b else T_DR4
    s = _by_tier(d, "period_d", "f_lo") + [("line", f"span {T:.0f} d", [T] * 2, [d.f_lo.min(), d.f_lo.max()])]
    return chart("DR4 Arm B: candidates" + (" (rehearsal)" if "rehearsal" in b else ""), "period [d]",
                 "f_lo [Msun]", s, logx=True, logy=True,
                 note=f"Candidates from the search of every orbit ({b}): period against the cautious f_lo. The "
                      "upright line is how long the data covers.")


def c_watch():
    w = load(WATCH)
    k = w[(w.key != SEED) & (w.date != "")].date.str[:7].value_counts().sort_index()
    return chart("Watch: finds by month", "", "papers", [("bar", "papers", list(k.index), list(k))],
                 note="How many papers the watch has found, by the month they came out (branch origin/watch).")


CHARTS = {"logf": ("M1: f for every orbit", c_logf), "stages": ("M2: where orbits stop", c_stages),
          "cmd": ("M2: colour and brightness", c_cmd), "pf": ("M2: period against f", c_pf),
          "s3": ("S3: neutron-star check", c_s3), "periods": ("DR4 A: periods", c_periods),
          "armb": ("DR4 B: candidates", c_armb), "watch": ("Watch: finds by month", c_watch)}


def draw(plt, c) -> None:
    """Onto a plotext figure (textual-plotext's `plt`)."""
    # Log axes are drawn as log10 of the data: plotext's own log scale rewrites the stored data on every
    # build(), so a second build (a redraw, or c copying the chart) takes the log twice.
    plt.clear_figure()
    plt.yreverse(c["yrev"])
    lx, ly = c["logx"], c["logy"]
    for kind, label, x, y in c["series"]:
        pts = [(u if kind == "bar" else float(u), float(v)) for u, v in zip(x, y)]
        pts = [(u if kind == "bar" or not lx else math.log10(u), math.log10(v) if ly else v) for u, v in pts
               if (kind == "bar" or not lx or u > 0) and (not ly or v > 0)]
        if pts:  # plotext fails on an empty series
            {"scatter": plt.scatter, "line": plt.plot, "bar": plt.bar}[kind](*map(list, zip(*pts)), label=label)
    plt.title(c["title"])
    plt.xlabel(("log10 " if lx else "") + c["xlabel"])
    plt.ylabel(("log10 " if ly else "") + c["ylabel"])


def save_png(c, path: Path) -> None:
    import matplotlib.pyplot as mpl  # Agg, set by gaia_dark.m1
    fig, ax = mpl.subplots(figsize=(9, 5))
    for kind, label, x, y in c["series"]:
        if kind == "scatter":
            ax.scatter(x, y, s=12, label=label)
        elif kind == "line":
            ax.plot(x, y, label=label)
        else:
            ax.bar(x, y, label=label)
    ax.set(title=c["title"], xlabel=c["xlabel"], ylabel=c["ylabel"], xscale="log" if c["logx"] else "linear",
           yscale="log" if c["logy"] else "linear")
    if c["yrev"]:
        ax.invert_yaxis()
    ax.legend(fontsize=8)
    fig.text(0.01, 0.01, c["note"], fontsize=6, color="0.4", wrap=True)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(path, dpi=150)
    mpl.close(fig)


def chart_data(c) -> pd.DataFrame:
    return pd.concat([pd.DataFrame(dict(series=label, x=list(x), y=list(y))) for _, label, x, y in c["series"]])


class Plot(PlotextPlot):
    def render(self):
        try:
            return super().render()
        except Exception as e:  # noqa: BLE001  a chart that won't draw says why, instead of closing the app
            return Text(f"This chart could not be drawn: {type(e).__name__}: {e}")


# ---- app -------------------------------------------------------------------------------------------------

FOCUS = dict(overview="ovscroll", tables="table", star="sid", charts="clist", docs="dlist", run="run0")  # per tab


def slug(s: str) -> str:
    return re.sub(r"[^\w-]+", "_", s).strip("_")


class GaiaDark(App):
    TITLE = "gaia-dark"
    CSS = """
    .side { width: 32; border-right: solid $primary-darken-2; }
    .info, #tinfo, #cinfo { height: auto; color: $text-muted; padding: 0 1; }
    DataTable, Plot { height: 1fr; }
    .job { height: auto; margin: 1 0 0 0; }
    .job Button { width: 22; }
    .job Static { width: 1fr; padding: 1 1; color: $text-muted; }
    #runstatus { height: auto; padding: 1 1; text-style: bold; }
    #runlog { height: 20; }
    """
    BINDINGS = [*(Binding(str(i), f"tab('{t}')", t, show=False) for i, t in
                  enumerate(("overview", "tables", "star", "charts", "docs", "run"), 1)),
                Binding("e", "export", "Save"), Binding("c", "copy", "Copy"), Binding("r", "reload", "Reload"),
                Binding("slash", "focus_filter", "Filter"), Binding("escape", "leave", "Leave box", show=False),
                Binding("q", "quit", "Quit")]

    tname, df, view, filter, sort, ov_md, star_md, chart_key, chart, doc = "", None, None, "", None, "", "", "logf", None, ""
    running = False

    def compose(self) -> ComposeResult:
        yield Header()
        with TabbedContent(initial="overview"):
            with TabPane("1 Overview", id="overview"), VerticalScroll(id="ovscroll"):
                yield Markdown("Loading…", id="ov")
            with TabPane("2 Tables", id="tables"), Horizontal():
                yield ListView(id="tlist", classes="side")
                with Vertical():
                    yield Input(placeholder='Filter rows, e.g.  tier == "B"   (Enter applies, empty clears, Esc leaves)',
                                id="filter")
                    yield Static(id="tinfo", markup=False)
                    yield DataTable(id="table", zebra_stripes=True, cursor_type="row")
            with TabPane("3 Star", id="star"):
                yield Input(placeholder="Type a name (BH1, BH2, BH3, rank 19) or a Gaia source_id, then Enter",
                            id="sid")
                with VerticalScroll(id="starscroll"):
                    yield Markdown("Or press Enter on a row in Tables to open that star here.", id="starmd")
            with TabPane("4 Charts", id="charts"), Horizontal():
                yield ListView(*(ListItem(Label(t), name=k) for k, (t, _) in CHARTS.items()), id="clist", classes="side")
                with Vertical():
                    yield Plot(id="plot")
                    yield Static(id="cinfo", markup=False)
            with TabPane("5 Docs", id="docs"), Horizontal():
                yield ListView(*(ListItem(Label(t), name=d) for d, t in DOCS.items() if (ROOT / d).exists()),
                               id="dlist", classes="side")
                yield MarkdownViewer(id="doc", show_table_of_contents=False)
            with TabPane("6 Run", id="run"), VerticalScroll():
                yield Static("Two safe jobs. Neither touches the frozen record. The DR4 run itself is not here: it "
                             "stays on the command line for release night (RELEASE_DAY.md).", classes="info")
                for i, (label, what, _, _) in enumerate(RUNS):
                    with Horizontal(classes="job"):
                        yield Button(label, id=f"run{i}")
                        yield Static(what)
                yield Static("", id="runstatus", markup=False)
                with Collapsible(title="Full output", collapsed=True):
                    yield Log(id="runlog")
        yield Footer()

    def on_mount(self) -> None:
        self.sub_title = countdown()
        self.set_interval(60, lambda: setattr(self, "sub_title", countdown()))
        self.fill_tables_list()
        self.refresh_overview()
        self.show_table("results/m2_candidates.csv")
        self.draw_chart()

    # -- overview
    @work(thread=True, exclusive=True, group="overview")
    def refresh_overview(self) -> None:
        self.ov_md = overview()
        self.call_from_thread(self.query_one("#ov", Markdown).update, self.ov_md)

    # -- tables
    def fill_tables_list(self) -> None:
        ts = tables()
        lv = self.query_one("#tlist", ListView)
        lv.clear()
        lv.extend([*(ListItem(Label(TABLES[t][0]), name=t) for t in ts if t in TABLES),
                   ListItem(Label("── other files ──"), disabled=True),
                   *(ListItem(Label(t, markup=False), name=t) for t in ts if t not in TABLES)])

    def show_table(self, name: str) -> None:
        try:
            self.df = load(name)
        except FileNotFoundError as e:
            self.notify(f"{name}: {e}", severity="error")
            return
        if name != self.tname:
            self.tname, self.filter, self.sort = name, "", None
            self.query_one("#filter", Input).value = ""
        self.apply()

    def apply(self) -> None:
        v = self.df
        try:
            if self.filter:
                v = v.query(self.filter)
            if self.sort:
                v = v.sort_values(self.sort[0], ascending=self.sort[1], na_position="last", kind="stable")
        except Exception as e:  # noqa: BLE001  a typo in a filter is the user's to fix, not a crash
            self.notify(f"That filter didn't work: {type(e).__name__}: {e}", severity="error")
            self.filter, self.sort = "", None
            return
        self.view = v
        t = self.query_one("#table", DataTable)
        t.clear(columns=True)
        t.add_columns(*map(str, v.columns))
        for i, r in enumerate(v.head(LIMIT).itertuples(index=False)):
            t.add_row(*(Text(fmt(x)) for x in r), key=str(i))
        what = f"{TABLES[self.tname][1][0].upper() + TABLES[self.tname][1][1:]}. " if self.tname in TABLES else ""
        shown = f", first {LIMIT:,} shown" if len(v) > LIMIT else ""
        sort = f", sorted by {self.sort[0]} {'↑' if self.sort[1] else '↓'}" if self.sort else ""
        self.query_one("#tinfo", Static).update(
            f"{what}{self.tname}: {len(v):,} of {len(self.df):,} rows{shown}{sort}.\n"
            "Click a column name to sort. Enter on a row opens that star.")

    def provenance(self) -> str:
        cut = f", filter `{self.filter}`" if self.filter else ""
        srt = f", sorted by {self.sort[0]}" if self.sort else ""
        note = " The filter was chosen here, so this view is exploratory." if self.filter else ""
        return (f"_gaia-dark export of `{self.tname}`{cut}{srt}: {len(self.view):,} of {len(self.df):,} rows, "
                f"{datetime.now():%Y-%m-%d %H:%M}.{note}_\n\n")

    def on_input_submitted(self, ev: Input.Submitted) -> None:
        # leave the box afterwards: in a box the number keys type instead of switching tabs
        if ev.input.id == "filter" and self.df is not None:
            self.filter = ev.value.strip()
            self.apply()
            self.query_one("#table").focus()
        elif ev.input.id == "sid":
            self.lookup(ev.value)
            self.query_one("#starscroll").focus()

    def on_data_table_header_selected(self, ev: DataTable.HeaderSelected) -> None:
        col = self.view.columns[ev.column_index]
        self.sort = (col, not self.sort[1]) if self.sort and self.sort[0] == col else (col, False)
        self.apply()

    def on_data_table_row_selected(self, ev: DataTable.RowSelected) -> None:
        r = self.view.iloc[int(ev.row_key.value)]
        sid = next((str(r[c]) for c in ID_COLS if c in r and str(r[c]).isdigit()), None)
        if sid:
            self.query_one("#sid", Input).value = sid
            self.action_tab("star")
            self.query_one("#starscroll").focus()
            self.lookup(sid)

    # -- star
    @work(thread=True, exclusive=True, group="star")
    def lookup(self, q: str) -> None:
        sid = resolve(q)
        self.star_md = star(sid) if sid else f"No star called {q!r}. Try BH1, BH2, BH3, rank 19, or a source_id."
        self.call_from_thread(self.query_one("#starmd", Markdown).update, self.star_md)

    # -- charts and docs
    async def on_list_view_selected(self, ev: ListView.Selected) -> None:
        if ev.list_view.id == "tlist" and ev.item and ev.item.name:
            self.show_table(ev.item.name)

    async def on_list_view_highlighted(self, ev: ListView.Highlighted) -> None:
        if ev.item is None:
            return
        if ev.list_view.id == "clist":
            self.chart_key = ev.item.name
            self.draw_chart()
        elif ev.list_view.id == "dlist":
            self.doc = ev.item.name
            await self.query_one("#doc", MarkdownViewer).go(ROOT / self.doc)

    def draw_chart(self) -> None:
        plot, info = self.query_one("#plot", Plot), self.query_one("#cinfo", Static)
        try:
            self.chart = CHARTS[self.chart_key][1]()
            draw(plot.plt, self.chart)
        except Exception as e:  # noqa: BLE001  missing input, or a file with other columns
            self.chart = None
            plot.plt.clear_figure()
            info.update(f"Can't draw this yet, missing {e.filename or e}" if isinstance(e, FileNotFoundError)
                        else f"Can't draw this: {type(e).__name__}: {e}")
        else:
            info.update(self.chart["note"] + "\ne saves it as a PNG with its data. c copies it as text.")
        plot.refresh()

    # -- run
    async def on_button_pressed(self, ev: Button.Pressed) -> None:
        if ev.button.id and ev.button.id.startswith("run"):
            self.run_cmd(int(ev.button.id[3:]))

    @work(exclusive=False, group="run")
    async def run_cmd(self, i: int) -> None:
        if self.running:
            self.notify("A job is already running.", severity="warning")
            return
        self.running = True
        label, _, cmd, done = RUNS[i]
        log, st, t0, last, rc = self.query_one("#runlog", Log), self.query_one("#runstatus", Static), time.monotonic(), "", None
        st.update(f"… {label}: running")
        log.write_line(f"$ {' '.join(cmd)}")
        env = {**os.environ, "PYTHONUNBUFFERED": "1", "GIT_TERMINAL_PROMPT": "0", "GIT_SSH_COMMAND": "ssh -o BatchMode=yes"}
        p = await asyncio.create_subprocess_exec(*cmd, cwd=ROOT, env=env, stdin=asyncio.subprocess.DEVNULL,
                                                 stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
        try:
            async for line in p.stdout:
                log.write_line(s := line.decode(errors="replace").rstrip())
                last = s.strip() or last
            rc = await p.wait()
        finally:
            if p.returncode is None:
                p.kill()
            self.running = False
        secs = time.monotonic() - t0
        log.write_line(f"[{label}: exit {rc}, {secs:.0f} s]")
        st.update(f"✓ {done} ({secs:.0f} s)" if rc == 0 else
                  f"✗ {label} failed. Its last line was:\n  {last}\nOpen Full output below for the rest.")
        self.action_reload()

    # -- actions
    def action_tab(self, tab: str) -> None:
        self.query_one(TabbedContent).active = tab
        # focus left in the old pane would switch TabbedContent straight back to it
        self.set_focus(self.query_one(f"#{FOCUS[tab]}"))

    def action_leave(self) -> None:
        """Esc: out of a text box, so the number keys switch tabs again."""
        if isinstance(self.focused, Input):
            self.set_focus(self.query_one("#table" if self.focused.id == "filter" else "#starscroll"))

    def action_focus_filter(self) -> None:
        self.action_tab("tables")
        self.query_one("#filter", Input).focus()

    def action_reload(self) -> None:
        load.cache_clear()
        self.fill_tables_list()
        self.refresh_overview()
        if self.tname:
            self.show_table(self.tname)  # same name: keeps the filter and sort
        self.draw_chart()

    def _tab(self) -> str:
        return self.query_one(TabbedContent).active

    def action_export(self) -> None:
        tab, stamp = self._tab(), f"{datetime.now():%Y%m%d-%H%M%S}"
        base = EXPORTS / f"{slug({'tables': self.tname, 'charts': self.chart_key, 'star': 'star'}.get(tab, tab))}-{stamp}"
        try:
            EXPORTS.mkdir(exist_ok=True)
            if tab == "tables" and self.view is not None:
                out = [base.with_suffix(".csv"), base.with_suffix(".md")]
                self.view.to_csv(out[0], index=False)
                out[1].write_text(self.provenance() + md_table(self.view.head(LIMIT)))
            elif tab == "charts" and self.chart:
                out = [base.with_suffix(".png"), base.with_suffix(".csv")]
                save_png(self.chart, out[0])
                chart_data(self.chart).to_csv(out[1], index=False)
            elif tab == "run":
                out = [base.with_suffix(".log")]
                out[0].write_text("\n".join(self.query_one("#runlog", Log).lines) + "\n")
            elif tab in ("overview", "star"):
                out = [base.with_suffix(".md")]
                out[0].write_text(self.ov_md if tab == "overview" else self.star_md)
            else:
                self.notify(f"{self.doc} is already a file in the repo. c copies its text.")
                return
        except Exception as e:  # noqa: BLE001  a failed save is reported, not a crash
            self.notify(f"Couldn't save: {type(e).__name__}: {e}", severity="error")
            return
        self.notify("Saved " + ", ".join(p.name for p in out) + f" in {EXPORTS.name}/")

    def action_copy(self) -> None:
        tab = self._tab()
        try:
            if tab == "tables" and self.view is not None:
                text = self.provenance() + md_table(self.view.head(CLIP_ROWS))
            elif tab == "charts" and self.chart:
                text = f"```\n{Text.from_ansi(self.query_one('#plot', Plot).plt.build()).plain}\n```\n{self.chart['note']}\n"
            elif tab == "run":
                text = "\n".join(self.query_one("#runlog", Log).lines)
            elif tab == "docs" and self.doc:
                text = (ROOT / self.doc).read_text()
            else:
                text = self.ov_md if tab == "overview" else self.star_md
            self.copy_to_clipboard(text)
        except Exception as e:  # noqa: BLE001
            self.notify(f"Couldn't copy: {type(e).__name__}: {e}", severity="error")
            return
        rows = f" (first {CLIP_ROWS} rows)" if tab == "tables" and len(self.view) > CLIP_ROWS else ""
        self.notify(f"Copied {len(text):,} characters{rows}.")


def run() -> None:
    GaiaDark().run()


async def _selfcheck() -> None:
    """Headless: every table loads, every chart builds and renders both ways, every tab shares, keys work."""
    import tempfile
    global EXPORTS
    assert md_table(pd.DataFrame({"a": [1.23456, np.nan], "b": ["x|y", "[l](u) @me"]})) == \
        "| a | b |\n|---|---|\n| 1.235 | x\\|y |\n|  | (l)(u) @​me |\n"
    assert resolve("BH1") == str(BH1) and resolve("gaia bh2") == str(BH2) and resolve("Gaia DR3 123456789") == "123456789"
    assert countdown(datetime(2026, 12, 1, 10, 59, tzinfo=timezone.utc)).startswith("Gaia DR4 in 1 d 0 h 1 min")
    assert countdown(RELEASE).startswith("Gaia DR4 released")
    assert explain_flags("F1_scanlaw;F8_rv_untested") == f"{FLAGS['F1']}; {FLAGS['F8']}" and explain_flags(np.nan) == ""
    assert plan_state("M2_PLAN.md").startswith("frozen"), plan_state("M2_PLAN.md")
    ig = integrity().set_index("file")
    assert ig.loc["M2_PLAN.md", "state"] == "frozen", f"M2_PLAN.md no longer matches its FREEZE hash: {ig.loc['M2_PLAN.md'].to_dict()}"
    s = star(str(BH1))
    assert "# Gaia BH1" in s and f"passed every check, Tier B. Flags: {FLAGS['F1']}" in s and "### The shortlist · results/m2_candidates.csv" in s, s[:800]
    with tempfile.TemporaryDirectory() as td:
        EXPORTS = Path(td)
        for k, (_, fn) in CHARTS.items():
            try:
                save_png(fn(), Path(td) / f"{k}.png")
            except FileNotFoundError:
                pass  # a chart whose input isn't made yet (ranked.csv is gitignored; watch needs the branch)
        app = GaiaDark()
        async with app.run_test(size=(140, 40)) as pilot:
            await app.workers.wait_for_complete()
            await pilot.pause()
            assert "Where things stand" in app.ov_md and FLAGS["F1"] in app.ov_md, app.ov_md[:1500]
            assert "could not build" not in app.ov_md and "_missing" not in app.ov_md, app.ov_md
            assert len(app.view) == 3, app.view
            app.filter = 'tier == "B" and f_lo > 10'
            app.apply()
            assert len(app.view) == 1 and "exploratory" in app.provenance()
            app.sort = ("f_lo", True)
            app.apply()
            for name in tables():
                app.show_table(name)
                await pilot.pause()
            # typing in a box, then Enter or Esc, must hand the number keys back
            await pilot.press("3", *"BH1", "enter")
            await app.workers.wait_for_complete()
            await pilot.press("4")
            await pilot.pause()
            assert app._tab() == "charts" and "Gaia BH1" in app.star_md, (app._tab(), app.star_md[:200])
            await pilot.press("slash", *"tier", "escape", "1")
            await pilot.pause()
            assert app._tab() == "overview", app._tab()
            app.action_tab("tables")
            app.show_table("results/m2_candidates.csv")
            await pilot.pause()
            await pilot.press("enter")
            await pilot.pause()
            await app.workers.wait_for_complete()
            assert app._tab() == "star" and "## In this project" in app.star_md
            for tab in ("overview", "star", "tables", "run"):
                app.action_tab(tab)
                await pilot.pause()
                app.action_export()
                app.action_copy()
            app.action_tab("charts")
            for k in CHARTS:
                app.chart_key = k
                app.draw_chart()
                await pilot.pause()
                if app.chart:
                    app.action_export()
                    app.action_copy()
            app.action_tab("docs")
            await pilot.pause()
            app.action_copy()
            await pilot.press("6")
            await pilot.click("#run0")
            await pilot.pause()
            await app.workers.wait_for_complete()
            st = str(app.query_one("#runstatus", Static).render())
            assert st.startswith("✓ All self-checks passed"), (st, app.query_one("#runlog", Log).lines[-5:])
        made = sorted(p.suffix for p in Path(td).iterdir())
        assert {".csv", ".md", ".png", ".log"} <= set(made), made
    print("tui self-check passed")


if __name__ == "__main__":
    asyncio.run(_selfcheck()) if "--selfcheck" in sys.argv else run()

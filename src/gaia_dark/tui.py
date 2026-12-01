"""Terminal UI over everything this repo makes: overview, every table, one star across all of them,
charts, the docs and log, and the safe runs. Exploratory tooling: it reads the record, never changes it.

    uv run --extra tui gaia-dark                                   # the app
    uv run --extra tui python -m gaia_dark.tui --selfcheck         # headless check

It reads results/, referee/, data/, comms/ and the `watch` branch, and writes only to exports/
(gitignored): tables as CSV + Markdown, charts as PNG + their data, the overview and star pages as
Markdown. `c` copies the same Markdown to the clipboard instead. The Run tab has the self-checks and the
DR3 rehearsal only; the DR4 preflight and run stay on the command line, by Finn (RELEASE_DAY.md).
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
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from rich.text import Text
from textual import work
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import (Button, DataTable, Footer, Header, Input, Label, ListItem, ListView, Log, Markdown,
                             MarkdownViewer, Static, TabbedContent, TabPane)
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
DOCS = ["ROADMAP.md", "RELEASE_DAY.md", "DR4_PLAN.md", "M2_PLAN.md", "NOTES.md", "AGENTS.md", "comms/log.md",
        "comms/to-referee.md", "referee/REVIEW.md", "referee/M2_PLAN_REVIEW.md", "referee/M2_SCORE.md",
        "referee/DR4_PLAN_REVIEW.md", "referee/VETTING.md"]
SELFCHECKS = ("from gaia_dark import m1, m2, dr4, watch; m1._selfcheck(); m2._selfcheck(); dr4._selfcheck(); "
              "watch._selfcheck(); print('m1, m2, dr4 and watch self-checks pass')")
RUNS = [("Self-checks", "offline", [sys.executable, "-c", SELFCHECKS]),
        ("DR3 rehearsal", "network; rewrites results/dr4_rehearsal_dr3*.csv", [sys.executable, "-m", "gaia_dark.dr4", "dr3"]),
        ("Fetch watch", "git fetch origin watch", ["git", "fetch", "origin", "watch"])]


# ---- data ----------------------------------------------------------------------------------------------

def tables() -> list[str]:
    """Every CSV the project made or reads, by repo-relative path, plus the watch state."""
    out = [p.relative_to(ROOT).as_posix() for d in (RESULTS, ROOT / "referee" / "data", DATA)
           for p in sorted(d.rglob("*.csv")) if "old-" not in p.as_posix()]
    return out + [WATCH]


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


def countdown(now: datetime | None = None) -> str:
    s = (RELEASE - (now or datetime.now(timezone.utc))).total_seconds()
    if s <= 0:
        return "Gaia DR4 released 2 Dec 2026"
    return f"Gaia DR4 in {int(s // 86400)} d {int(s % 86400 // 3600)} h {int(s % 3600 // 60)} min (2 Dec, 22:00 AEDT)"


def integrity() -> pd.DataFrame:
    """Each frozen (or to-be-frozen) file's sha256 now, and where comms/log.md gives that exact hash, in full
    or as `abcd1234…ef`. A FREEZE entry is preferred over later mentions. "not logged" = changed since."""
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
        rows.append([f, h[:12] + "…", "not logged" if i is None else f"line {i + 1}" + ("" if h in log[i] else " (short)"),
                     "" if i is None else heads[i]])
    return pd.DataFrame(rows, columns=["file", "sha256 now", "logged at", "under"])


def status(plan: str) -> str:
    """A plan's own Status paragraph, joined into one line."""
    lines = (ROOT / plan).read_text().splitlines()
    i = next((k for k, x in enumerate(lines) if x.startswith("Status:")), None)
    if i is None:
        return "no Status line"
    j = next((k for k in range(i, len(lines)) if not lines[k].strip()), len(lines))
    return " ".join(lines[i:j])


def named(df: pd.DataFrame) -> pd.DataFrame:
    return df.assign(name=df.source_id.map(lambda s: NAMES.get(int(s), "") if str(s).isdigit() else ""))


def _section(title: str, fn) -> list[str]:
    try:
        body = fn()
    except FileNotFoundError as e:
        body = [f"_missing: {e.filename or e}_"]
    except Exception as e:  # noqa: BLE001  a file with other columns (say, DR4's) mustn't take the app down
        body = [f"_could not build: {type(e).__name__}: {e}_"]
    return [f"## {title}", "", *body, ""]


def _m1():
    r = load("results/ranked.csv")
    out = [f"{len(r):,} DR3 astrometric orbits with parallax/error > 5, ranked by mass function f.", ""]
    for sid, name in ((BH1, "Gaia BH1"), (BH2, "Gaia BH2")):
        h = r[r.source_id == str(sid)]
        out.append(f"- {name}: rank {h['rank'].iloc[0]}, f = {h.f_Msun.iloc[0]:.2f} M☉" if len(h) else f"- {name}: not ranked")
    return out


def _m2():
    t, c = load("results/m2_triage.csv"), named(load("results/m2_candidates.csv"))
    stages = t.fail.fillna("passed").value_counts()
    s3 = load("results/m2_s3.csv")
    return [f"{len(t)} orbits reached the mass cut: " + " · ".join(f"{k} {v}" for k, v in stages.items()), "",
            md_table(c[["m1_rank", "source_id", "name", "tier", "flags", "f_lo", "m2_min", "period_d"]]),
            f"S3 (El-Badry+2024b neutron stars, held out): M2_min above the published mass in "
            f"{s3.bound_violated.astype(str).eq('True').sum()} of {s3.m2_min.notna().sum()}."]


def _dr4():
    a = first("results/dr4_verdicts.csv", "results/dr4_rehearsal_dr3.csv")
    b = first("results/dr4_armB_candidates.csv", "results/dr4_rehearsal_dr3_armB_candidates.csv")
    v, c = load(a), named(load(b))
    rehearsal = "rehearsal" in a
    return ["**DR3 rehearsal: there is no DR4 run yet.**" if rehearsal else f"From `{a}`.", "",
            "Arm A, verdict for each star:", "",
            md_table(v[[k for k in ("name", "verdict", "note", "P3", "P4", "f", "f_lo_diag", "rv_check") if k in v]]),
            f"Arm B, every orbit through the frozen triage (`{b}`): "
            + " · ".join(f"Tier {k} {n}" for k, n in c.tier.value_counts().items()), "",
            md_table(c[["m1_rank", "source_id", "name", "solution_type", "tier", "flags", "f_lo", "m2_min", "rv_check"]])]


def _watch():
    w = load(WATCH)
    new = w[w.key != SEED].sort_values("date", ascending=False)
    kinds = " · ".join(f"{k} {n}" for k, n in new.kind.value_counts().items()) or "nothing"
    return [f"{len(new)} items on `origin/watch` ({kinds}). `Fetch watch` in Run updates it. Newest:", ""] + [
        f"- {clean(r.title)} ({r.date}; {r.kind} {clean(r.key)}{', ' + r.star if r.star else ''})"
        for r in new.head(8).itertuples()]


def overview() -> str:
    plans = [f"- **{p}**: {status(p).removeprefix('Status: ')}" for p in ("M2_PLAN.md", "DR4_PLAN.md")]
    out = [f"# gaia-dark · {countdown()}", ""]
    out += _section("The record", lambda: [md_table(integrity()), *plans])
    out += _section("M1: known-answer test on DR3", _m1)
    out += _section("M2: the frozen DR3 shortlist (v2.2)", _m2)
    out += _section("DR4 test", _dr4)
    out += _section("Candidate watch", _watch)
    return "\n".join(out)


def resolve(q: str) -> str | None:
    """A source_id from what was typed: digits anywhere, or a name (BH1, Gaia BH2, rank 19)."""
    k = q.strip().lower()
    for sid, name in NAMES.items():
        if k in (name.lower(), name.lower().removeprefix("gaia ")):
            return str(sid)
    m = re.search(r"\d{6,}", q)
    return m.group() if m else None


def star(sid: str) -> str:
    """Every row of every table that holds this source, as Markdown."""
    name = NAMES.get(int(sid), "")
    out = [f"# {name + ' · ' if name else ''}Gaia DR3 {sid}", "",
           f"[SIMBAD](https://simbad.cds.unistra.fr/simbad/sim-id?Ident=Gaia+DR3+{sid}) · "
           f"[Gaia archive](https://gea.esac.esa.int/archive/) (DR3 `source_id = {sid}`)", ""]
    for t in tables():
        try:
            df = load(t)
        except Exception:  # noqa: BLE001  a missing or unreadable table just isn't searched
            continue
        col = next((c for c in ID_COLS if c in df and (df[c] == sid).any()), None)
        if col is None:
            continue
        rows = df[df[col] == sid].reset_index(drop=True)
        tr = rows.T
        tr.columns = ["value"] if len(rows) == 1 else [f"row {i + 1}" for i in range(len(rows))]
        tr.insert(0, "field", tr.index)
        out += [f"## {t}", "", md_table(tr), ""]
    return "\n".join(out) if len(out) > 4 else "\n".join(out + ["_In no table._"])


# ---- charts: one spec, drawn by plotext in the terminal and by matplotlib for PNG -------------------------

def chart(title, xlabel, ylabel, series, logx=False, logy=False, yrev=False, note=""):
    """series: [(kind, label, x, y)], kind in scatter | line | bar."""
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
    return chart("M1: astrometric mass function of DR3 orbits", "log10 f [Msun]", "orbits per bin", s, logy=True,
                 note="results/ranked.csv; parallax/error > 5. The tail to the right is mostly bad fits (referee/REVIEW.md).")


def c_stages():
    t = load("results/m2_triage.csv")
    k = t.fail.map(lambda x: f"fail {x}", na_action="ignore").fillna("Tier " + t.tier.astype(str)).value_counts()
    return chart("M2: where the orbits above the mass cut stop", "", "orbits", [("bar", "orbits", list(k.index), list(k))],
                 note="results/m2_triage.csv. " + ", ".join(f"{a}: {b}" for a, b in k.items()))


def c_cmd():
    d = load("results/m2_triage.csv")
    s = _by_tier(d, "bp_rp", "M_G")
    if RIDGE.exists():  # never downloads from here
        x, y = ms_ridge()
        s.insert(0, ("line", "main-sequence ridge (GCNS)", x, y))
    return chart("M2: colour-magnitude of triaged orbits", "BP-RP", "M_G (no extinction)", s, yrev=True,
                 note="results/m2_triage.csv, ridge from data/gcns_50pc_cmd.csv. Stars far above the ridge are not dwarfs.")


def c_pf():
    d = load("results/m2_triage.csv")
    s = _by_tier(d, "period_d", "f_Msun")
    s.append(("line", f"DR3 span {T_BASE:.0f} d", [T_BASE] * 2, [d.f_Msun.min(), d.f_Msun.max()]))
    return chart("M2: period vs mass function", "period [d]", "f [Msun]", s, logx=True, logy=True,
                 note="results/m2_triage.csv. Periods past the span are extrapolated orbits (flag F2_P>T).")


def c_s3():
    d = load("results/m2_s3.csv").dropna(subset=["m2_min", "M2_pub"])
    bad = d.bound_violated.astype(str).eq("True")
    hi = max(d.m2_min.max(), d.M2_pub.max())
    s = [("scatter", "M2_min <= published", d.M2_pub[~bad], d.m2_min[~bad]),
         ("scatter", "M2_min > published", d.M2_pub[bad], d.m2_min[bad]), ("line", "y = x", [0, hi], [0, hi])]
    return chart("S3: our lower bound vs El-Badry+2024b masses", "published M2 [Msun]", "our M2_min [Msun]", s,
                 note="results/m2_s3.csv. A lower bound should sit below the line.")


def c_periods():
    a = first("results/dr4_verdicts.csv", "results/dr4_rehearsal_dr3.csv")
    v = load(a).dropna(subset=["P3", "P4"])
    s = [("scatter", r.name, [r.P3], [r.P4]) for r in v.itertuples()]
    lo, hi = v[["P3", "P4"]].min().min() * 0.8, v[["P3", "P4"]].max().max() * 1.2
    s.append(("line", "same period", [lo, hi], [lo, hi]))
    return chart("DR4 Arm A: DR3 period vs DR4 period" + (" (DR3 rehearsal)" if "rehearsal" in a else ""),
                 "DR3 period [d]", "DR4 period [d]", s, logx=True, logy=True, note=a)


def c_armb():
    b = first("results/dr4_armB_candidates.csv", "results/dr4_rehearsal_dr3_armB_candidates.csv")
    d = load(b)
    T = T_BASE if "rehearsal" in b else T_DR4
    s = _by_tier(d, "period_d", "f_lo") + [("line", f"span {T:.0f} d", [T] * 2, [d.f_lo.min(), d.f_lo.max()])]
    return chart("DR4 Arm B: candidates" + (" (DR3 rehearsal)" if "rehearsal" in b else ""), "period [d]",
                 "f_lo [Msun]", s, logx=True, logy=True, note=b)


def c_watch():
    w = load(WATCH)
    k = w[(w.key != SEED) & (w.date != "")].date.str[:7].value_counts().sort_index()
    return chart("Watch: papers seen, by month published", "", "papers", [("bar", "papers", list(k.index), list(k))],
                 note="branch origin/watch, seen.csv")


CHARTS = {"logf": ("M1 mass function", c_logf), "stages": ("M2 triage stages", c_stages), "cmd": ("M2 colour-magnitude", c_cmd),
          "pf": ("M2 period vs f", c_pf), "s3": ("S3 vs published", c_s3), "periods": ("DR4 A: periods", c_periods),
          "armb": ("DR4 B: candidates", c_armb), "watch": ("Watch: papers", c_watch)}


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
    fig.text(0.01, 0.01, c["note"], fontsize=7, color="0.4")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    fig.savefig(path, dpi=150)
    mpl.close(fig)


def chart_data(c) -> pd.DataFrame:
    return pd.concat([pd.DataFrame(dict(series=label, x=list(x), y=list(y))) for _, label, x, y in c["series"]])


# ---- app -------------------------------------------------------------------------------------------------

FOCUS = dict(tables="table", star="sid", charts="clist", docs="dlist", run="run0")  # what a tab focuses


def slug(s: str) -> str:
    return re.sub(r"[^\w-]+", "_", s).strip("_")


class GaiaDark(App):
    TITLE = "gaia-dark"
    CSS = """
    .side { width: 30; border-right: solid $primary-darken-2; }
    #tinfo, #cinfo, #runinfo { height: auto; color: $text-muted; padding: 0 1; }
    DataTable, PlotextPlot, Log { height: 1fr; }
    #runbar { height: auto; }
    #runbar Button { margin: 0 1 0 0; }
    """
    BINDINGS = [*(Binding(str(i), f"tab('{t}')", t, show=False) for i, t in
                  enumerate(("overview", "tables", "star", "charts", "docs", "run"), 1)),
                Binding("e", "export", "Export"), Binding("c", "copy", "Copy"), Binding("r", "reload", "Reload"),
                Binding("slash", "focus_filter", "Filter"), Binding("q", "quit", "Quit")]

    tname, df, view, filter, sort, ov_md, star_md, chart_key, chart, doc = "", None, None, "", None, "", "", "logf", None, ""
    running = False

    def compose(self) -> ComposeResult:
        yield Header()
        with TabbedContent(initial="overview"):
            with TabPane("1 Overview", id="overview"), VerticalScroll():
                yield Markdown(id="ov")
            with TabPane("2 Tables", id="tables"), Horizontal():
                yield ListView(id="tlist", classes="side")
                with Vertical():
                    yield Input(placeholder='filter, a pandas query: tier == "B" and f_lo > 5   (Enter applies, empty clears)',
                                id="filter")
                    yield Static(id="tinfo", markup=False)
                    yield DataTable(id="table", zebra_stripes=True, cursor_type="row")
            with TabPane("3 Star", id="star"):
                yield Input(placeholder="source_id or name (BH1, BH2, BH3, rank 19); Enter in Tables opens a row here",
                            id="sid")
                with VerticalScroll():
                    yield Markdown("Type a source_id and press Enter.", id="starmd")
            with TabPane("4 Charts", id="charts"), Horizontal():
                yield ListView(*(ListItem(Label(t), name=k) for k, (t, _) in CHARTS.items()), id="clist", classes="side")
                with Vertical():
                    yield PlotextPlot(id="plot")
                    yield Static(id="cinfo", markup=False)
            with TabPane("5 Docs", id="docs"), Horizontal():
                yield ListView(*(ListItem(Label(d, markup=False), name=d) for d in DOCS if (ROOT / d).exists()),
                               id="dlist", classes="side")
                yield MarkdownViewer(id="doc")
            with TabPane("6 Run", id="run"):
                with Horizontal(id="runbar"):
                    yield from (Button(label, id=f"run{i}") for i, (label, _, _) in enumerate(RUNS))
                yield Static(" · ".join(f"{label}: {what}" for label, what, _ in RUNS) + ".\nRelease night stays on "
                             "the command line, run by Finn (RELEASE_DAY.md): the DR4 preflight and run are "
                             "deliberately not here.", id="runinfo", markup=False)
                yield Log(id="runlog")
        yield Footer()

    def on_mount(self) -> None:
        self.sub_title = countdown()
        self.set_interval(60, lambda: setattr(self, "sub_title", countdown()))
        self.fill_tables_list()
        self.refresh_overview()
        self.show_table("results/m2_candidates.csv")

    # -- overview
    @work(thread=True, exclusive=True, group="overview")
    def refresh_overview(self) -> None:
        self.ov_md = overview()
        self.call_from_thread(self.query_one("#ov", Markdown).update, self.ov_md)

    # -- tables
    def fill_tables_list(self) -> None:
        lv = self.query_one("#tlist", ListView)
        lv.clear()
        lv.extend(ListItem(Label(t, markup=False), name=t) for t in tables())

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
            self.notify(f"{type(e).__name__}: {e}", severity="error")
            self.filter, self.sort = "", None
            return
        self.view = v
        t = self.query_one("#table", DataTable)
        t.clear(columns=True)
        t.add_columns(*map(str, v.columns))
        for i, r in enumerate(v.head(LIMIT).itertuples(index=False)):
            t.add_row(*(Text(fmt(x)) for x in r), key=str(i))
        sort = f" · sorted by {self.sort[0]} {'↑' if self.sort[1] else '↓'}" if self.sort else ""
        shown = f" (first {LIMIT} shown)" if len(v) > LIMIT else ""
        self.query_one("#tinfo", Static).update(
            f"{self.tname}: {len(v):,} of {len(self.df):,} rows{shown}{sort} · click a header to sort · Enter on a row opens the star")

    def provenance(self) -> str:
        cut = f", filter `{self.filter}`" if self.filter else ""
        srt = f", sorted by {self.sort[0]}" if self.sort else ""
        note = " The filter was chosen here, so this view is exploratory." if self.filter else ""
        return (f"_gaia-dark export of `{self.tname}`{cut}{srt}: {len(self.view):,} of {len(self.df):,} rows, "
                f"{datetime.now():%Y-%m-%d %H:%M}.{note}_\n\n")

    def on_input_submitted(self, ev: Input.Submitted) -> None:
        if ev.input.id == "filter" and self.df is not None:
            self.filter = ev.value.strip()
            self.apply()
        elif ev.input.id == "sid":
            self.lookup(ev.value)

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
            self.lookup(sid)

    # -- star
    @work(thread=True, exclusive=True, group="star")
    def lookup(self, q: str) -> None:
        sid = resolve(q)
        self.star_md = star(sid) if sid else f"No source_id in {q!r}."
        self.call_from_thread(self.query_one("#starmd", Markdown).update, self.star_md)

    # -- charts and docs
    async def on_list_view_selected(self, ev: ListView.Selected) -> None:
        if ev.list_view.id == "tlist" and ev.item:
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
        plot, info = self.query_one("#plot", PlotextPlot), self.query_one("#cinfo", Static)
        try:
            self.chart = CHARTS[self.chart_key][1]()
        except Exception as e:  # noqa: BLE001  missing input, or a file with other columns
            self.chart = None
            plot.plt.clear_figure()
            info.update(f"missing: {e.filename or e}" if isinstance(e, FileNotFoundError) else f"{type(e).__name__}: {e}")
        else:
            draw(plot.plt, self.chart)
            info.update(self.chart["note"] + "  ·  e saves PNG + data, c copies the text chart")
        plot.refresh()

    # -- run
    async def on_button_pressed(self, ev: Button.Pressed) -> None:
        if ev.button.id and ev.button.id.startswith("run"):
            self.run_cmd(int(ev.button.id[3:]))

    @work(exclusive=False, group="run")
    async def run_cmd(self, i: int) -> None:
        if self.running:
            self.notify("a run is already going", severity="warning")
            return
        self.running = True
        label, _, cmd = RUNS[i]
        log = self.query_one("#runlog", Log)
        log.write_line(f"$ {' '.join(cmd)}")
        env = {**os.environ, "PYTHONUNBUFFERED": "1", "GIT_TERMINAL_PROMPT": "0", "GIT_SSH_COMMAND": "ssh -o BatchMode=yes"}
        p = await asyncio.create_subprocess_exec(*cmd, cwd=ROOT, env=env, stdin=asyncio.subprocess.DEVNULL,
                                                 stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.STDOUT)
        try:
            async for line in p.stdout:
                log.write_line(line.decode(errors="replace").rstrip())
            rc = await p.wait()
        finally:
            if p.returncode is None:
                p.kill()
            self.running = False
        log.write_line(f"[{label}: exit {rc}]")
        self.notify(f"{label}: {'done' if rc == 0 else f'failed (exit {rc})'}", severity="information" if rc == 0 else "error")
        self.action_reload()

    # -- actions
    def action_tab(self, tab: str) -> None:
        self.query_one(TabbedContent).active = tab
        # focus left in the old pane would switch TabbedContent straight back to it
        self.set_focus(self.query_one(f"#{FOCUS[tab]}") if tab in FOCUS else None)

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
        EXPORTS.mkdir(exist_ok=True)
        base = EXPORTS / f"{slug({'tables': self.tname, 'charts': self.chart_key, 'star': 'star'}.get(tab, tab))}-{stamp}"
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
            self.notify(f"{self.doc} is already a file in the repo; c copies its text")
            return
        self.notify("saved " + ", ".join(p.name for p in out) + f" in {EXPORTS.name}/")

    def action_copy(self) -> None:
        tab = self._tab()
        if tab == "tables" and self.view is not None:
            text = self.provenance() + md_table(self.view.head(CLIP_ROWS))
        elif tab == "charts" and self.chart:
            text = f"```\n{Text.from_ansi(self.query_one('#plot', PlotextPlot).plt.build()).plain}\n```\n{self.chart['note']}\n"
        elif tab == "run":
            text = "\n".join(self.query_one("#runlog", Log).lines)
        elif tab == "docs" and self.doc:
            text = (ROOT / self.doc).read_text()
        else:
            text = self.ov_md if tab == "overview" else self.star_md
        self.copy_to_clipboard(text)
        rows = f" (first {CLIP_ROWS} rows)" if tab == "tables" and len(self.view) > CLIP_ROWS else ""
        self.notify(f"copied {len(text):,} characters as Markdown{rows}")


def run() -> None:
    GaiaDark().run()


async def _selfcheck() -> None:
    """Headless: every table loads, every chart builds and renders both ways, every tab shares."""
    import tempfile
    global EXPORTS
    assert md_table(pd.DataFrame({"a": [1.23456, np.nan], "b": ["x|y", "[l](u) @me"]})) == \
        "| a | b |\n|---|---|\n| 1.235 | x\\|y |\n|  | (l)(u) @​me |\n"
    assert resolve("BH1") == str(BH1) and resolve("gaia bh2") == str(BH2) and resolve("Gaia DR3 123456789") == "123456789"
    assert countdown(datetime(2026, 12, 1, 10, 59, tzinfo=timezone.utc)).startswith("Gaia DR4 in 1 d 0 h 1 min")
    assert countdown(RELEASE).startswith("Gaia DR4 released")
    ig = integrity().set_index("file")
    assert "FREEZE" in ig.loc["M2_PLAN.md", "under"], f"M2_PLAN.md no longer matches its FREEZE hash: {ig.loc['M2_PLAN.md'].to_dict()}"
    s = star(str(BH1))
    assert "Gaia BH1" in s and "## results/m2_candidates.csv" in s and "## results/ranked.csv" in s, s[:500]
    with tempfile.TemporaryDirectory() as td:
        EXPORTS = Path(td)
        for k, (_, fn) in CHARTS.items():
            try:
                save_png(fn(), Path(td) / f"{k}.png")
            except FileNotFoundError:
                pass  # a chart whose input isn't made yet (ranked.csv is gitignored; watch needs the branch)
        app = GaiaDark()
        async with app.run_test(size=(180, 50)) as pilot:
            await app.workers.wait_for_complete()
            await pilot.pause()
            assert "The record" in app.ov_md and "M2: the frozen DR3 shortlist" in app.ov_md
            assert len(app.view) == 3, app.view
            app.filter = 'tier == "B" and f_lo > 10'
            app.apply()
            assert len(app.view) == 1 and "exploratory" in app.provenance()
            app.sort = ("f_lo", True)
            app.apply()
            for name in tables():
                app.show_table(name)
                await pilot.pause()
            app.action_tab("tables")
            app.show_table("results/m2_candidates.csv")
            await pilot.pause()
            app.query_one("#table", DataTable).focus()
            await pilot.press("enter")
            await pilot.pause()
            await app.workers.wait_for_complete()
            assert app._tab() == "star" and "## results/m2_candidates.csv" in app.star_md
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
            assert any("self-checks pass" in x for x in app.query_one("#runlog", Log).lines), app.query_one("#runlog", Log).lines
        made = sorted(p.suffix for p in Path(td).iterdir())
        assert {".csv", ".md", ".png", ".log"} <= set(made), made
    print("tui self-check passed")


if __name__ == "__main__":
    asyncio.run(_selfcheck()) if "--selfcheck" in sys.argv else run()

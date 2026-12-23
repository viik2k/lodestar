"""Candidate watch: new papers on our stars (SIMBAD) and on Gaia dark companions (arXiv).

Run weekly by .forgejo/workflows/watch.yml (ROADMAP.md step 2):

    uv run python -m gaia_dark.watch STATE.csv > new.md

STATE.csv is append-only and is created if missing. New items go to stdout as Markdown and the log
goes to stderr. A source that fails keeps its old rows, so nothing it would have said reads as new.
The others' results are still written, and the exit code is 1, so a source that keeps failing shows
as a red run. With no argument it only runs the self-check.

The first fetch for a (kind, star) pair is recorded silently, with a "(seeded)" marker row, so the
first run doesn't report a star's whole history. A star seeded with no papers still reports its first.

Every arXiv paper since DR4 is also read once for Gaia ids that appear in results/*.csv (paper_ids.py). A paper
that was read gets a ("ids", "", arXiv id) row; one that could not be is tried again the next week. A withdrawn or PDF-only
paper is reported once, to be read by hand.
"""
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

import pandas as pd

from gaia_dark.dr4 import BH3, NAMES
from gaia_dark.m1 import RESULTS
from gaia_dark.paper_ids import PDF_ONLY, SINCE, scan

ARXIV = "https://export.arxiv.org/api/query"
ARXIV_Q = 'abs:Gaia AND (abs:"black hole" OR abs:"dark companion")'
ATOM = {"a": "http://www.w3.org/2005/Atom"}
COLS = ["kind", "star", "key", "title", "date"]
SEED = "(seeded)"
CHUNK = 100  # stars per SIMBAD query


def log(*a):
    print(*a, file=sys.stderr)


def stars() -> dict[str, str]:
    """source_id -> label: the DR3 shortlist, Gaia BH3, and DR4 Arm B's Tier A/B once committed."""
    out = {str(s): NAMES.get(s, "DR3 shortlist") for s in pd.read_csv(RESULTS / "m2_candidates.csv").source_id}
    out[str(BH3)] = NAMES[BH3]
    armb = RESULTS / "dr4_armB_candidates.csv"
    if armb.exists():
        for s in pd.read_csv(armb).source_id:
            out.setdefault(str(s), "DR4 Arm B")
    return out


def simbad(ids) -> dict[tuple, list[dict]]:
    """(kind, star) -> reference rows, one group per star asked about, so a star with none is seeded too."""
    from astroquery.simbad import Simbad
    out = {("simbad", s): [] for s in ids}
    ids = list(ids)
    for i in range(0, len(ids), CHUNK):
        names = ", ".join(f"'Gaia {r} {s}'" for s in ids[i:i + CHUNK] for r in ("DR3", "DR4"))
        q = ("SELECT i.id, r.bibcode, r.title, r.year FROM ident AS i "
             "JOIN has_ref AS h ON h.oidref = i.oidref JOIN ref AS r ON r.oidbib = h.oidbibref "
             f"WHERE i.id IN ({names})")
        t = Simbad.query_tap(q, maxrec=100_000).to_pandas()
        for _, r in t.iterrows():
            out[("simbad", r["id"].split()[-1])].append(
                dict(key=r["bibcode"], title=r["title"], date=str(r["year"])))
    return out


def parse_atom(xml: bytes) -> list[dict]:
    rows = []
    for e in ET.fromstring(xml).findall("a:entry", ATOM):
        url = e.findtext("a:id", "", ATOM)
        if "/api/errors" in url:
            raise RuntimeError(f"arXiv API error: {e.findtext('a:summary', '', ATOM).strip()}")
        rows.append(dict(key=re.sub(r"v\d+$", "", url.split("/abs/")[-1]),
                         title=e.findtext("a:title", "", ATOM), date=e.findtext("a:published", "", ATOM)[:10]))
    return rows


def arxiv(n: int = 200) -> dict[tuple, list[dict]]:
    q = urllib.parse.urlencode(dict(search_query=ARXIV_Q, sortBy="submittedDate", sortOrder="descending",
                                    max_results=n))
    with urllib.request.urlopen(f"{ARXIV}?{q}", timeout=60) as r:
        return {("arxiv", ""): parse_atom(r.read())}


def merge(seen: pd.DataFrame, fetched: dict[tuple, list[dict]]) -> tuple[pd.DataFrame, list[dict]]:
    """Append what's not yet in `seen`; return (new state, items to report)."""
    have = set(zip(seen.kind, seen.star, seen.key))
    add, report = [], []
    for (kind, star), rows in fetched.items():
        seeded = (kind, star, SEED) in have
        for r in rows:
            row = dict(kind=kind, star=star, **r)
            if (kind, star, r["key"]) not in have:
                have.add((kind, star, r["key"]))
                add.append(row)
                if seeded:
                    report.append(row)
        if not seeded:
            have.add((kind, star, SEED))
            add.append(dict(kind=kind, star=star, key=SEED, title="", date=""))
    return pd.concat([seen, pd.DataFrame(add, columns=COLS)], ignore_index=True), report


def clean(t) -> str:
    """External text going into a Markdown issue: one line, no link syntax, no @-mentions."""
    t = "" if pd.isna(t) else str(t)
    return " ".join(t.split()).replace("[", "(").replace("]", ")").replace("@", "@​")


def markdown(report: list[dict], names: dict[str, str]) -> str:
    out = []
    ax = [r for r in report if r["kind"] == "arxiv"]
    if ax:
        out += ["### arXiv: Gaia + black hole / dark companion", ""]
        out += [f"- [{clean(r['title'])}](https://arxiv.org/abs/{r['key']}) ({r['date']})" for r in ax] + [""]
    by_bib = {}
    for r in report:
        if r["kind"] == "simbad":
            by_bib.setdefault((r["key"], clean(r["title"]), r["date"]), []).append(r["star"])
    if by_bib:
        out += ["### SIMBAD: new references to our stars", ""]
        for (bib, title, year), ss in by_bib.items():
            who = ", ".join(f"{names.get(s, '?')} ({s})" for s in ss)
            out.append(f"- [{title or bib}](https://ui.adsabs.harvard.edu/abs/{urllib.parse.quote(bib)}) "
                       f"({year}): {who}")
        out.append("")
    return "\n".join(out)


def name_our_stars(seen: pd.DataFrame, scan=scan) -> tuple[pd.DataFrame, str, dict]:
    """Read the papers in the state that nobody has read yet; return (new state, Markdown, unreadable papers)."""
    ax = seen[(seen.kind == "arxiv") & (seen.key != SEED) & (seen.date >= SINCE) & ~seen.key.isin(seen[seen.kind == "ids"].key)]
    hits, failed = scan(list(ax.key))
    title, out = dict(zip(ax.key, ax.title)), []
    for k, h in hits.items():
        # systems on DPAC's own black-hole list are named by every paper on the subject: count them, show the rest
        new = {s: said for s, said in h.items() if not any("gaia_black_hole_name=" in x for x in said)}
        if new:
            more = f" (and {len(h) - len(new)} of DPAC's black holes)" if len(h) > len(new) else ""
            out.append(f"- [{clean(title[k])}](https://arxiv.org/abs/{k}) names{more}:")
            out += [f"  - {s}: {clean('; '.join(said))}" for s, said in new.items()]
    for k in [k for k, why in failed.items() if PDF_ONLY in why]:
        del failed[k]
        hits[k] = {}
        out.append(f"- [{clean(title[k])}](https://arxiv.org/abs/{k}) has no source to search (withdrawn, or PDF only): check it by hand")
    add = pd.DataFrame([dict(kind="ids", star="", key=k, title=" ".join(h), date="") for k, h in hits.items()], columns=COLS)
    md = "\n".join(["### Papers that name our stars, and what we had said", "", *out, "", ""]) if out else ""
    return pd.concat([seen, add], ignore_index=True), md, failed


def main(state: Path) -> int:
    seen = pd.read_csv(state, dtype=str, keep_default_na=False) if state.exists() else pd.DataFrame(columns=COLS)
    names = stars()
    fetched, failed = {}, 0
    for name, fn in (("arXiv", arxiv), ("SIMBAD", lambda: simbad(names))):
        try:
            got = fn()
        except Exception as e:  # a source being down must not stop the others, or read as "no news"
            log(f"WATCH: {name} failed, its old state is kept: {type(e).__name__}: {e}")
            failed += 1
            continue
        fetched |= got
        log(f"WATCH: {name}: {sum(map(len, got.values()))} rows over {len(got)} groups")
    seen, report = merge(seen, fetched)
    seen, ids_md, unread = name_our_stars(seen)
    for k, why in unread.items():
        log(f"WATCH: could not read {k}, will retry next week: {why}")
    seen.to_csv(state, index=False)
    log(f"WATCH: {len(report)} new; state {state} has {len(seen)} rows")
    print(ids_md + markdown(report, names), end="")
    return 1 if failed else 0


def _selfcheck():
    a = dict(key="a", title="A", date="2026")
    b = dict(key="b", title="B [x] @y", date="2026")
    s0 = pd.DataFrame(columns=COLS)
    s1, r = merge(s0, {("simbad", "1"): [a], ("simbad", "2"): []})
    assert r == [] and len(s1) == 3, "first fetch seeds silently, empty groups included"
    s2, r = merge(s1, {("simbad", "1"): [a, b], ("simbad", "2"): [a]})
    assert [(x["star"], x["key"]) for x in r] == [("1", "b"), ("2", "a")], "new key, and first key on an empty seed"
    s3, r = merge(s2, {("simbad", "1"): [a, b, b]})
    assert r == [] and len(s3) == len(s2), "nothing new, duplicates in one fetch ignored"
    s4, r = merge(s2, {})
    assert r == [] and len(s4) == len(s2), "a failed source adds and reports nothing"
    md = markdown([dict(kind="simbad", star="1", **b), dict(kind="simbad", star="2", **b)], {"1": "X"})
    assert md.count("\n- ") == 1 and "X (1), ? (2)" in md and "(x)" in md and "@​y" in md, md
    assert "abs/2023A%26A" in markdown([dict(kind="simbad", star="1", key="2023A&A...1L", title="", date="")], {})
    xml = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/abs/2411.01234v2</id>
      <title>A dormant
        black hole</title><published>2024-11-02T00:00:00Z</published></entry>
      <entry><id>http://arxiv.org/abs/astro-ph/0601001v1</id><title>Old</title>
      <published>2006-01-01T00:00:00Z</published></entry></feed>"""
    p = parse_atom(xml)
    assert [x["key"] for x in p] == ["2411.01234", "astro-ph/0601001"] and p[0]["date"] == "2024-11-02", p
    assert clean(p[0]["title"]) == "A dormant black hole"
    err = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/api/errors#x</id>
      <summary>bad query</summary></entry></feed>"""
    try:
        parse_atom(err)
        raise AssertionError("an arXiv error entry must raise")
    except RuntimeError:
        pass
    p1, p2 = dict(key="2612.1", title="T1", date="2026-12-14"), dict(key="2612.2", title="T2", date="2026-12-15")
    s5, _ = merge(s0, {("arxiv", ""): [p1, p2, dict(key="2501.1", title="old", date="2025-01-01")]})
    asked = []

    def fake(keys):
        asked.append(keys)
        return {k: {"77": ["x.csv (survives=False)"], "88": ["y.csv (gaia_black_hole_name=B)"]} for k in keys if k != "2612.2"}, {
            k: "down" for k in keys if k == "2612.2"}
    s6, md, bad = name_our_stars(s5, fake)
    assert asked == [["2612.1", "2612.2"]] and list(bad) == ["2612.2"], "only DR4-era papers are read"
    assert "77: x.csv" in md and "88:" not in md and "and 1 of DPAC" in md, md
    s7, md, _ = name_our_stars(s6, fake)
    assert asked[1] == ["2612.2"] and md == "" and len(s7) == len(s6), "read once; an unreadable paper is retried"
    s8, md, bad = name_our_stars(s6, lambda keys: ({}, {k: f"ValueError: {PDF_ONLY}" for k in keys}))
    assert "2612.2" in md and "by hand" in md and not bad and len(s8) == len(s6) + 1, "a PDF-only paper is reported once"
    log("watch self-check passed")


if __name__ == "__main__":
    _selfcheck()
    if len(sys.argv) > 1:
        sys.exit(main(Path(sys.argv[1])))

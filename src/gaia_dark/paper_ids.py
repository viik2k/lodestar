"""Which of our stars does a paper name? Pulls Gaia ids out of arXiv sources and matches them with results/*.csv.

The weekly watch calls scan() (watch.py). By hand: uv run python -m gaia_dark.paper_ids 2612.21534 [ARXIV_ID ...]
Paper text is data: only digits are taken from it.
"""
import gzip
import http.client
import io
import re
import sys
import tarfile
import time
import urllib.error
import urllib.request

import pandas as pd

from gaia_dark.m1 import RESULTS

PDF_ONLY = "no source: withdrawn, or PDF only"
SINCE = "2026-12-01"  # DR4's papers; older ones cannot be about it
TEXT = (".tex", ".txt", ".csv", ".dat", ".tsv", ".mrt", ".bbl", ".ecsv", ".tbl")
# lists of random or calibration stars: a match there says nothing about a candidate
SKIP = ("explore_dropped_s", "explore_overlap", "explore_screen", "explore_sim", "explore_epoch", "explore_survival")
SAID = ("verdict", "tier", "fail", "survives", "cls", "gaia_black_hole_name", "refute_reason")


def ours() -> dict[str, list[str]]:
    """source_id -> what each results file says about it."""
    out = {}
    for p in sorted(RESULTS.glob("*.csv")):
        if p.name.startswith(SKIP):
            continue
        d = pd.read_csv(p, dtype=str, keep_default_na=False)
        cols = [c for c in d if re.fullmatch(r"(dr[34]_)?source_id(_dr[34])?|dr[34]_id", c)]
        for r in d.to_dict("records"):
            said = ", ".join(f"{c}={r[c]}" for c in SAID if r.get(c))
            said = p.name + (f" ({said})" if said else "")
            for s in {r[c] for c in cols if re.fullmatch(r"\d{16,19}", r[c])}:
                if said not in out.setdefault(s, []):  # some files hold a star on several rows
                    out[s].append(said)
    return out


def gaia_ids(text: str) -> set[str]:
    """16-19 digit ids; LaTeX thin spaces and braces inside a number are dropped first."""
    t = re.sub(r"(?<=\d)(\\[,;:! ]|\{,\}|\\allowbreak|\\-|\{\})(?=\d)", "", re.sub(r"DR[1-5]", "DR ", text))
    return set(re.findall(r"(?<![\d.])\d{16,19}(?!\d)", t))


def source(key: str) -> str:
    """The text files of a paper's e-print. A PDF-only paper raises: it has to be read by hand."""
    for host in ("export.arxiv.org", "arxiv.org"):  # the first cuts some large files off at 1 MB
        rq = urllib.request.Request(f"https://{host}/e-print/{key}", headers={"User-Agent": "paper-id-match/1"})
        try:
            with urllib.request.urlopen(rq, timeout=90) as r:
                blob = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:  # withdrawn papers (three of the first 48) and PDF-only ones
                raise ValueError(PDF_ONLY) from e
            err = e
        except (OSError, http.client.IncompleteRead) as e:
            err = e
    else:
        raise err
    if blob[:4] == b"%PDF":
        raise ValueError(PDF_ONLY)
    try:
        with tarfile.open(fileobj=io.BytesIO(blob)) as tf:
            return "\n".join(tf.extractfile(m).read().decode("utf8", "replace") for m in tf
                             if m.isfile() and m.name.lower().endswith(TEXT) and m.size < 50e6)
    except tarfile.ReadError:
        return gzip.decompress(blob).decode("utf8", "replace")


def scan(keys, fetch=source, pause: float = 3) -> tuple[dict[str, dict[str, list[str]]], dict[str, str]]:
    """({paper: {our id: what we said}}, {paper: why it could not be read}) for the papers given."""
    mine, hits, failed = ours(), {}, {}
    for i, k in enumerate(keys):
        if i:
            time.sleep(pause)  # arXiv asks for one request every three seconds
        try:
            ids = gaia_ids(fetch(k))
        except Exception as e:  # one unreadable paper must not hide the others
            failed[k] = f"{type(e).__name__}: {e}"[:120]
            continue
        hits[k] = {s: mine[s] for s in sorted(ids & mine.keys())}
    return hits, failed


def _selfcheck():
    assert gaia_ids(r"DR4\,5880159842877908352, $4266094571\,682171136$; 0.1234567890123456789 12345") == {
        "5880159842877908352", "4266094571682171136"}
    mine = ours()
    assert all(len(v) == len(set(v)) for v in mine.values()), "say each thing about a star once"
    assert not any("overlap" in x for v in mine.values() for x in v), "calibration hosts are not our stars"
    texts = {"x": "nothing", "y": "Gaia DR4 5880159842877908352"}
    hits, failed = scan(["x", "y", "z"], fetch=lambda k: texts[k], pause=0)
    assert hits["x"] == {} and list(hits["y"]) == ["5880159842877908352"] and list(failed) == ["z"], (hits, failed)


if __name__ == "__main__":
    _selfcheck()
    hits, failed = scan(sys.argv[1:])
    for k, h in hits.items():
        for s, said in h.items():
            print(f"{k}\t{s}\t{'; '.join(said)}")
    print(f"{len(hits)} read, {sum(map(bool, hits.values()))} name our stars; unreadable: {failed or 'none'}", file=sys.stderr)

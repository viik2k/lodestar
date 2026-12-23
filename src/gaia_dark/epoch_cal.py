"""EXPLORATORY: pick and fetch the calibration stars for the epoch screener (EXPLORE_EPOCH.md § Calibration stars).

Run: uv run python -m gaia_dark.epoch_cal   (resumes; the picks are results/explore_epoch_cal.csv)
"""
import sys

import numpy as np
import pandas as pd

from gaia_dark.epoch import fetch, have
from gaia_dark.m1 import DATA, RESULTS
from gaia_dark.screen import score

G_BINS = (9, 12, 14, 16, 18)
PICKS = RESULTS / "explore_epoch_cal.csv"


def pick() -> pd.DataFrame:
    """Three random sets per G bin from the 5 % sample, all with dv_t < 10 km/s, so none is on the sweep's list."""
    d = pd.concat([pd.read_csv(p) for p in sorted((DATA / "explore_screen_chunks").glob("*.csv"))], ignore_index=True)
    d = score(d).drop_duplicates("source_id", keep=False)
    d = d[d.dv_t < 10]
    d["gbin"] = pd.cut(d.g, G_BINS, labels=False)
    d = d.dropna(subset=["gbin"])
    kinds = dict(quiet=(d.ruwe3 < 1.2) & (d.ruwe4 < 1.2) & (d.z_pm < 4), disturbed=d.ruwe4 > 1.4, random=d.ruwe4 > 0)
    out = []
    for i, (kind, m) in enumerate(kinds.items()):
        for b in range(len(G_BINS) - 1):
            q = d[m & (d.gbin == b)]
            print(kind, b, len(q), f"{len(q) / (d.gbin == b).sum():.3f} of the bin")
            out.append(q.sample(75, random_state=10 * i + b).assign(kind=kind))
    return pd.concat(out).drop_duplicates("source_id")


if __name__ == "__main__":
    if not PICKS.exists():
        pick().to_csv(PICKS, index=False)
    c = pd.read_csv(PICKS).sample(frac=1, random_state=1)  # shuffled, so a partial download is balanced
    c = c.sort_values("kind", key=lambda k: k == "random", kind="stable")  # the random set last: the test needs it least
    if "--pick" not in sys.argv:
        fetch(c.source_id)
        print("have", sum(have(i) for i in c.source_id), "of", len(c))

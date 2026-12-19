"""EXPLORATORY (ROADMAP.md §3): are DR3 periods near and past the 1038 d span biased? Checked against DR4.

Not pre-registered. Reads the cached tables survival.py wrote; no query. Write-up: EXPLORE_SURVIVAL.md.
Bins by the DR4 period (errors ~0.3-2 %), not the DR3 one: binning on the noisier value makes
regression to the mean look like a bias at both ends. Pull = (P4 - P3) / hypot(sigma_P4, sigma_P3).
Run: uv run python -m gaia_dark.survival_period
"""
import numpy as np
import pandas as pd

from gaia_dark.m1 import DATA, RESULTS
from gaia_dark.m2 import T_BASE

EDGES = [0, 0.25, 0.5, 0.75, 0.9, 1, 1.1, 1.25, 1.5, 2, np.inf]  # P4 / 1038 d


def table() -> pd.DataFrame:
    """DR3 orbits that came back as DR4 orbits, with both periods and both errors."""
    t = pd.read_csv(DATA / "explore_survival.csv")
    raw = pd.read_csv(DATA / "explore_survival_raw.csv", low_memory=False)
    raw.columns = raw.columns.str.lower()
    e4 = raw.dropna(subset=["p4"])[["dr4_source_id", "p4", "p4_err"]].drop_duplicates(["dr4_source_id", "p4"])
    e3 = pd.concat(pd.read_csv(DATA / f, usecols=["Source", "NSSmodel", "e_Per"])
                   for f in ("I_357_tboasb1c.csv", "I_357_tbooc.csv"))
    e3 = e3.rename(columns={"Source": "source_id", "NSSmodel": "solution_type", "e_Per": "p3_err"})
    o = t[t.survives].merge(e4, on=["dr4_source_id", "p4"], how="left").merge(e3, on=["source_id", "solution_type"])
    o["ratio"] = o.p4 / o.period_d
    o["pull"] = (o.p4 - o.period_d) / np.hypot(o.p4_err, o.p3_err)
    return o


def binned(o: pd.DataFrame) -> pd.DataFrame:
    g = o.groupby(pd.cut(o.p4 / T_BASE, EDGES, right=False), observed=True)
    return g.agg(n=("ratio", "size"), median_ratio=("ratio", "median"),
                 q25_ratio=("ratio", lambda s: s.quantile(0.25)), q75_ratio=("ratio", lambda s: s.quantile(0.75)),
                 median_pull=("pull", "median"), frac_pull_gt3=("pull", lambda s: (s > 3).mean()),
                 frac_pull_lt_m3=("pull", lambda s: (s < -3).mean()), same_P=("survives_P", "mean"))


def main() -> None:
    o = table()
    assert o.p4_err.notna().all() and o.p3_err.notna().all() and len(o) == 158_242
    b = binned(o)
    # control: well inside the span the pulls are symmetric and centred on zero
    short = o[o.p4 < 0.5 * T_BASE].pull
    assert abs(short.median()) < 0.1 and abs((short > 3).mean() - (short < -3).mean()) < 0.01, "control"
    b.to_csv(RESULTS / "explore_survival_period_bias.csv")
    print(b.round(3).to_string())


if __name__ == "__main__":
    main()

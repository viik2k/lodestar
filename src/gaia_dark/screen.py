"""EXPLORATORY (ROADMAP.md §4.1): cheap DR3 -> DR4 proper-motion screen, on a systematic sky sample.

Score and known-answer test written first, in EXPLORE_SCREEN.md (commit 720bffe). Imports the frozen dr4.py /
m1.py and changes nothing in them.
Run: uv run python -m gaia_dark.screen
"""
import time
from concurrent.futures import ThreadPoolExecutor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from gaia_dark.dr4 import BH3, NAMES, _q
from gaia_dark.m1 import BH1, BH2, DATA, PLOTS, RESULTS

SID_MAX = 6_917_528_997_577_384_320
N_CHUNKS, FRAC = 100, 2000  # 100 chunks, each 1/2000 of the source_id range: a 5 % sample
SCALE = FRAC / N_CHUNKS  # sample count -> full-population count
Z_MIN, POE_MIN, K = 5.0, 10.0, 4.74047
ROW_CAP = 50_000  # ESA cuts an anonymous job off here and says nothing (TAP capabilities, outputLimit; found 2026-12-22)

QUERY = """
SELECT d3.source_id, d3.phot_g_mean_mag AS g, d3.parallax AS plx, d3.parallax_over_error AS poe, d3.ruwe AS ruwe3,
 d3.pmra AS pmra3, d3.pmra_error AS pmra_e3, d3.pmdec AS pmdec3, d3.pmdec_error AS pmdec_e3,
 a.ruwe AS ruwe4, a.pmra AS pmra4, a.pmra_error AS pmra_e4, a.pmdec AS pmdec4, a.pmdec_error AS pmdec_e4
FROM gaiadr3.gaia_source AS d3
JOIN gaiadr4.dr3_neighbourhood AS nb ON nb.dr3_source_id = d3.source_id
JOIN gaiadr4.all_source_astrometry AS a ON a.source_id = nb.source_id
WHERE d3.parallax_over_error > 10 AND nb.probable_match = 'true' AND a.pmra IS NOT NULL
"""


def score(d: pd.DataFrame) -> pd.DataFrame:
    dra, ddec = d.pmra4 - d.pmra3, d.pmdec4 - d.pmdec3
    d["z_pm"] = np.sqrt(dra**2 / (d.pmra_e3**2 + d.pmra_e4**2) + ddec**2 / (d.pmdec_e3**2 + d.pmdec_e4**2))
    d["dv_t"] = K * np.hypot(dra, ddec) / d.plx
    d["score"] = np.where(d.z_pm >= Z_MIN, d.dv_t, 0.0)
    return d


def q_all(sql: str) -> pd.DataFrame:
    """Async query that refuses a result sitting on ESA's silent row cap; callers split the range."""
    for wait in (30, 90, None):  # a struggling archive is not a too-big chunk: retry before callers split
        try:
            d = _q(sql, sync=False)
            break
        except Exception:  # noqa: BLE001
            if wait is None:
                raise
            time.sleep(wait)
    if len(d) >= ROW_CAP:
        raise RuntimeError(f"row cap: {len(d)} rows")
    return d


def cached_ok(path) -> bool:
    """A cached chunk is good unless it holds exactly ROW_CAP rows (written before the cap was known)."""
    return path.exists() and sum(1 for _ in open(path)) - 1 != ROW_CAP


def _chunk(lo: int, hi: int) -> pd.DataFrame:
    """One source_id range. ESA aborts anonymous jobs at 60 s: halve on failure (survival.py's pattern)."""
    path = DATA / "explore_screen_chunks" / f"{lo}_{hi}.csv"
    if cached_ok(path):
        return pd.read_csv(path)
    try:
        if path.exists():
            raise RuntimeError("cached file is capped")
        d = q_all(QUERY + f" AND d3.source_id BETWEEN {lo} AND {hi}")
    except Exception as e:  # noqa: BLE001
        if hi - lo < 10**13:
            raise
        print(f"  {lo}-{hi}: {str(e)[:80]}; splitting")
        mid = (lo + hi) // 2
        d = pd.concat([_chunk(lo, mid), _chunk(mid + 1, hi)])
    path.parent.mkdir(exist_ok=True)
    d.to_csv(path, index=False)
    return d


def sample() -> pd.DataFrame:
    width = SID_MAX // FRAC
    starts = (np.arange(N_CHUNKS) * (SID_MAX // N_CHUNKS)).astype(np.int64)
    with ThreadPoolExecutor(4) as ex:  # ponytail: 4 parallel ESA jobs; polite, and ~4x faster than serial
        parts = list(ex.map(lambda s: _chunk(int(s), int(s) + width), starts))
    return score(pd.concat(parts, ignore_index=True))


def bh() -> pd.DataFrame:
    ids = ",".join(str(s) for s in (BH1, BH2, BH3))
    path = DATA / "explore_screen_bh.csv"
    if not path.exists():
        _q(QUERY + f" AND d3.source_id IN ({ids})").to_csv(path, index=False)
    return score(pd.read_csv(path))


def main() -> None:
    s, b = sample(), bh()
    assert BH3 in set(b.source_id) and b.source_id.is_unique, b
    for sid in {BH1, BH2, BH3} - set(b.source_id):  # BH2: DR3 single-star parallax is only 6.4 sigma
        print(f"{NAMES[sid]}: outside the population (DR3 parallax_over_error <= {POE_MIN})")
    n = len(s)
    rows = []
    for r in b.itertuples(index=False):
        above = int((s.score > r.score).sum())
        lo, hi = (0.0 if above == 0 else _poisson_lo(above)), _poisson_hi(above)
        rows.append(dict(name=NAMES[r.source_id], source_id=r.source_id, g=r.g, plx=r.plx, ruwe3=r.ruwe3,
                         ruwe4=r.ruwe4, z_pm=r.z_pm, dv_t=r.dv_t, score=r.score, sample_above=above,
                         top_frac=above / n, full_above=above * SCALE,
                         full_above_lo=lo * SCALE, full_above_hi=hi * SCALE,
                         z_top_frac=(s.z_pm > r.z_pm).mean()))
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "explore_screen_bh.csv", index=False)
    q = [0.5, 0.9, 0.99, 0.999, 0.9999]
    summ = pd.DataFrame(dict(quantile=q, score=s.score.quantile(q).values, dv_t=s.dv_t.quantile(q).values,
                             z_pm=s.z_pm.quantile(q).values))
    summ.attrs = {}
    summ.loc[len(summ)] = dict(quantile=np.nan, score=n, dv_t=(s.z_pm >= Z_MIN).mean(), z_pm=np.nan)  # n, gated
    summ.to_csv(RESULTS / "explore_screen_sample_summary.csv", index=False)
    bh3 = out.set_index("name").loc["Gaia BH3", "score"]
    s[s.score > bh3].sort_values("score", ascending=False).to_csv(RESULTS / "explore_screen_tail.csv", index=False)
    plot(s, b)
    print(f"sample: {n} stars (full population ~{n * SCALE / 1e6:.0f} M), z_pm >= {Z_MIN}: "
          f"{(s.z_pm >= Z_MIN).mean():.3f}")
    print(summ.to_string())
    print(out.drop(columns=["source_id"]).to_string())
    t = out.set_index("name").loc["Gaia BH3", "top_frac"]
    print("BH3 test:", "STRONG PASS (top 0.1 %)" if t <= 0.001 else "PASS (top 1 %)" if t <= 0.01 else "FAIL")


def _poisson_lo(k: int) -> float:  # 95 % interval, Gehrels-style approximations
    return k * (1 - 1 / (9 * k) - 1.96 / (3 * np.sqrt(k))) ** 3


def _poisson_hi(k: int) -> float:
    k1 = k + 1
    return k1 * (1 - 1 / (9 * k1) + 1.96 / (3 * np.sqrt(k1))) ** 3


def plot(s: pd.DataFrame, b: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    x = np.sort(s.score[s.score > 0].values)[::-1]
    ax.loglog(x, np.arange(1, len(x) + 1) / len(s), color="#257de0", lw=2, label="sky sample (z_pm ≥ 5)")
    for r in b.itertuples(index=False):
        if r.score > 0:
            ax.axvline(r.score, color="#f47230" if r.source_id == BH3 else "0.5", lw=1.2, ls="--")
            ax.text(r.score, 2e-6, " " + NAMES[r.source_id], rotation=90, va="bottom", fontsize=8)
    for f in (0.01, 0.001):
        ax.axhline(f, color="0.85", lw=0.8)
    ax.set_xlabel("Δv_t = 4.74 |μ_DR4 − μ_DR3| / ϖ  (km/s)")
    ax.set_ylabel("fraction of stars scoring higher")
    ax.set_title("EXPLORATORY: DR3→DR4 proper-motion change, 5 % sky sample, ϖ/σ > 10", fontsize=10)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(PLOTS / "explore_screen.png", dpi=130)


if __name__ == "__main__":
    main()

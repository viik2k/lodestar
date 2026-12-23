"""EXPLORATORY: injection-recovery for the epoch screener. Plan and pass lines first: EXPLORE_SCREENER.md.

uv run python -m gaia_dark.screener_run score [N_INJ]   heavy: scores real stars and injections (all cores)
uv run --with scikit-learn python -m gaia_dark.screener_run judge           picks thresholds on the train half, reads the test half
"""
import sys
import zlib
from multiprocessing import Pool, cpu_count

import numpy as np
import pandas as pd

from gaia_dark.dr4 import BH3
from gaia_dark.epoch import have, load
from gaia_dark.epoch_cal import PICKS
from gaia_dark.m1 import PLOTS, RESULTS
from gaia_dark.screener import features
from gaia_dark.sim import design, orbit

M1, MASSES, N_MIN = 0.8, (0.6, 1.4, 3, 5, 10, 20, 33), 25
OUT = RESULTS / "explore_screener_scores.csv.gz"


def is_train(sid) -> bool:
    return zlib.crc32(str(sid).encode()) & 1 == 0


def stars() -> pd.DataFrame:
    c = pd.read_csv(PICKS)
    c = c[[have(i) for i in c.source_id]].copy()
    c["n"] = [len(load(i)) for i in c.source_id]
    print(f"{len(c)} stars with epoch data; {(c.n < N_MIN).sum()} dropped for < {N_MIN} transits")
    c = c[c.n >= N_MIN].reset_index(drop=True)
    c["train"] = [is_train(i) for i in c.source_id]
    return c


def floors(c: pd.DataFrame) -> dict:
    """Per G bin: the per-transit noise (mas) that brings the train quiet stars' median reduced chi2 (5 parameters) to 1."""
    out = {}
    for b, q in c[c.train & (c.kind == "quiet")].groupby("gbin"):
        trs = [load(i) for i in q.source_id]

        def med(f):
            v = []
            for tr in trs:
                w = 1 / np.sqrt(tr.err.values**2 + f * f)
                X, y = design(tr) * w[:, None], tr.al.values * w
                v.append(((y - X @ np.linalg.lstsq(X, y, rcond=None)[0]) ** 2).sum() / (len(y) - 5))
            return np.median(v)
        lo, hi = 0.0, 2.0
        for _ in range(25):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if med(mid) > 1 else (lo, mid)
        out[int(b)] = hi
        print(f"G bin {int(b)}: {len(q)} train quiet stars, reduced chi2 {med(0):.2f} without a floor, floor {hi:.4f} mas")
    return out


def job(a) -> dict:
    row, el, floor, seed = a
    tr = load(row["source_id"])
    if el:
        dx, dy = orbit(tr.t, **{k: el[k] for k in ("P", "e", "a", "inc", "om", "Om", "tp")})
        tr["al"] += dx * np.sin(tr.psi) + dy * np.cos(tr.psi)
    plx = el["plx"] if el else row["plx"]
    if el:  # move the star to the injected parallax
        tr["al"] += (plx - row["plx"]) * tr.pf
    return row | {k: v for k, v in el.items() if k != "plx"} | dict(plx_used=plx) | features(tr, plx, floor, seed)


def score(n_inj: int) -> None:
    c, rng = stars(), np.random.default_rng(11)
    fl = floors(c)
    keep = ["source_id", "g", "gbin", "plx", "ruwe3", "ruwe4", "train"]
    jobs = [(r[keep].to_dict() | dict(kind=r.kind), {}, fl[int(r.gbin)], i) for i, r in c.iterrows()]
    q = c[c.kind == "quiet"]
    b = pd.read_csv(RESULTS / "dr4_nss_raw.csv").dropna(subset=["semi_major_axis"]).set_index("source_id").loc[BH3]
    for i in range(n_inj):
        r = q.iloc[rng.integers(len(q))]
        el = dict(inc=np.arccos(rng.uniform(-1, 1)), om=rng.uniform(0, 2 * np.pi), Om=rng.uniform(0, 2 * np.pi), plx=r.plx)
        u = rng.random()
        if u < 0.3:  # BH3 twins, half at the host's distance and half at BH3's
            kind, m2 = ("twin_host", 33) if u < .15 else ("twin_bh3", 33)
            el |= dict(P=b.period, e=b.eccentricity, plx=r.plx if u < .15 else b.parallax)
            el["a"] = b.semi_major_axis / b.parallax * el["plx"]
        else:
            kind, m2 = "inject", float(rng.choice(MASSES))
            el |= dict(P=np.exp(rng.uniform(np.log(1000), np.log(30000))), e=rng.uniform(0, .9))
            el["a"] = ((M1 + m2) * (el["P"] / 365.25) ** 2) ** (1 / 3) * m2 / (M1 + m2) * r.plx
        el["tp"] = 2700 + rng.uniform(0, el["P"])
        jobs.append((r[keep].to_dict() | dict(kind=kind, m2=m2), el, fl[int(r.gbin)], 10**6 + i))
    with Pool(cpu_count()) as p:
        rows = []
        for k, d in enumerate(p.imap_unordered(job, jobs, chunksize=8)):
            rows.append(d)
            if k % 500 == 0:
                print(k, "/", len(jobs), flush=True)
    pd.DataFrame(rows).sort_values(["kind", "source_id", "P"]).to_csv(OUT, index=False, float_format="%.6g")


def pick_rule(tr: pd.DataFrame) -> tuple[float, float]:
    """(C, F): <= 1 % of train disturbed stars flagged, most M2 >= 5 injections recovered."""
    dist, inj = tr[tr.kind == "disturbed"], tr[(tr.kind == "inject") & (tr.m2 >= 5)]
    best = (-1.0, 0.0, 0.0)
    for C in (1.5, 2, 3, 5, 10, 1e9):
        for F in np.geomspace(.05, 30, 80):
            if rule(dist, C, F).mean() <= .01:
                best = max(best, (rule(inj, C, F).mean(), C, F))
    return best[1:]


def rule(d, C, F):
    return (d.sig > 100) & (d.chi12 < C) & (d.f_lo > F)


FEATS = ["n", "chi5", "chi12", "sig", "f_lo", "f_hi", "P_best", "P_lo", "P_hi", "e_best", "a0_best", "g", "plx_used"]


def train(d: pd.DataFrame, feats=FEATS):
    """Everything chosen on the train half: (C, F), the fitted trees and their cut."""
    from sklearn.ensemble import HistGradientBoostingClassifier
    tr = d[d.train]
    t = tr[~tr.kind.str.startswith("twin")]  # twins stay out of training: they are what the test asks about
    y = (t.kind == "inject") & (t.m2 >= 5)
    w = np.where(t.kind == "inject", 1.0, (t.kind == "inject").sum() / (t.kind != "inject").sum())
    m = HistGradientBoostingClassifier(random_state=0, max_iter=200, learning_rate=.05, max_leaf_nodes=8, min_samples_leaf=20)
    # out-of-fold scores (by star) on the train disturbed stars set the threshold
    fold, oof = np.array([zlib.crc32(b"f" + str(s).encode()) % 5 for s in t.source_id]), np.zeros(len(t))
    for k in range(5):
        oof[fold == k] = m.fit(t[feats][fold != k], y[fold != k], sample_weight=w[fold != k]).predict_proba(t[feats][fold == k])[:, 1]
    cut = np.quantile(oof[(t.kind == "disturbed").values], .99)
    return pick_rule(tr), m.fit(t[feats], y, sample_weight=w), cut


def judge() -> None:
    d = pd.read_csv(OUT)
    (C, F), m, cut = train(d)
    te = d[~d.train].copy()
    te["rule"] = rule(te, C, F)
    te["ml"] = m.predict_proba(te[FEATS])[:, 1] > cut
    print(f"rule: chi12 < {C:g}, f_lo > {F:.3g} Msun; ML cut {cut:.3f}\n\nTEST half, share flagged:")
    s = te.groupby("kind")[["rule", "ml"]].agg(["mean", "sum"])
    s["n"], s["stars"] = te.groupby("kind").size(), te.groupby("kind").source_id.nunique()
    print(s.round(3).to_string())
    s.to_csv(RESULTS / "explore_screener_summary.csv")
    i = te[te.kind == "inject"].assign(Pbin=lambda x: pd.cut(x.P, np.geomspace(1000, 30000, 7).round()))
    for col in ("rule", "ml"):
        print(f"\n{col}: recovery by M2 and P\n", i.pivot_table(index="m2", columns="Pbin", values=col, observed=True).round(2).to_string())
    print("\nby G bin (twins at BH3's parallax; M2 >= 5):")
    print(te[te.kind == "twin_bh3"].groupby("gbin")[["rule", "ml"]].mean().round(2).to_string())
    print(i[i.m2 >= 5].groupby("gbin")[["rule", "ml"]].mean().round(2).to_string())
    print("\nreal test stars flagged by either:\n", te[te.kind.isin(["disturbed", "random", "quiet"]) & (te.rule | te.ml)][
        ["source_id", "kind", "g", "plx", "ruwe3", "ruwe4", "n", "chi5", "chi12", "sig", "f_lo", "P_best", "e_best", "a0_best"]].to_string())


def plot() -> None:
    """Rule-based recovery against period and companion mass, test half, with the BH3 twins marked."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    d = pd.read_csv(OUT)
    C, F = pick_rule(d[d.train])
    te = d[~d.train]
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    edges = np.geomspace(1000, 30000, 6)
    for m2, col in (((1.4,), "0.6"), ((3, 5), "#a9cdf5"), ((10,), "#257de0"), ((20, 33), "#0b2f5c")):
        q = te[(te.kind == "inject") & te.m2.isin(m2)]
        g = q.assign(hit=rule(q, C, F)).groupby(pd.cut(q.P, edges, labels=False)).hit.agg(["mean", "size"])
        x = np.sqrt(edges[1:] * edges[:-1])
        ax.errorbar(x, g["mean"], np.sqrt(g["mean"] * (1 - g["mean"]) / g["size"]), color=col, lw=2, marker="o", ms=4,
                    label=" and ".join(f"{m:g}" for m in m2) + " M☉")
    t = te[te.kind == "twin_bh3"]
    ax.plot(t.P.iloc[0], rule(t, C, F).mean(), "*", color="#f47230", ms=16, label="BH3 twins, random phase")
    ax.axvline(1970, color="0.6", lw=1, ls="--")
    ax.text(2020, 0.02, "DR4 span", fontsize=8, color="0.4")
    ax.set(xscale="log", ylim=(0, 1), xlabel="orbital period (days)", ylabel="share recovered")
    ax.set_title("EXPLORATORY: dark companions injected into real, quiet Gaia stars (rule-based screener)", fontsize=10)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(frameon=False, fontsize=8, title="companion mass")
    fig.tight_layout()
    fig.savefig(PLOTS / "explore_screener.png", dpi=130)


if __name__ == "__main__":
    match sys.argv[1]:
        case "score":
            score(int(sys.argv[2]) if len(sys.argv) > 2 else 4000)
        case "judge":
            judge()
        case "plot":
            plot()

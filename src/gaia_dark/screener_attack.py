"""EXPLORATORY: try to break iteration 1 of the epoch screener. Plan first: EXPLORE_SCREENER.md § Attack.

uv run python -m gaia_dark.screener_attack fetch | score [N_INJ]
uv run --with scikit-learn python -m gaia_dark.screener_attack judge
"""
import sys
from multiprocessing import Pool, cpu_count

import numpy as np
import pandas as pd

from gaia_dark.dr4 import BH3
from gaia_dark.epoch import fetch, have, load
from gaia_dark.epoch_cal import G_BINS, PICKS
from gaia_dark.m1 import BH1, BH2, RESULTS
from gaia_dark.screener_run import FEATS, M1, N_MIN, OUT, floors, is_train, job, rule, train

TAIL, OUT2 = RESULTS / "explore_screen_tail_fixed.csv", RESULTS / "explore_screener_attack.csv"
TAIL_IDS = RESULTS / "explore_screener_tail_ids.csv"  # exact DR4 ids, from the sweep's cache (the tail file rounds them)
ITER1 = RESULTS / "explore_screener_iter1_ids.txt"
HOSTLESS = [f for f in FEATS if f not in ("chi5", "chi12", "n", "g", "plx_used")]


def wilson(k, n, z=1.96):
    p = k / n
    h = z * np.sqrt(p * (1 - p) / n + z * z / 4 / n / n)
    return (p + z * z / 2 / n - h) / (1 + z * z / n), (p + z * z / 2 / n + h) / (1 + z * z / n)


def score(n_inj: int) -> None:
    old = set(map(int, ITER1.read_text().split()))
    c = pd.read_csv(PICKS)
    c = c[[have(i) for i in c.source_id]]
    c["train"] = [is_train(i) for i in c.source_id]
    fl = floors(c[c.source_id.isin(old)])  # iteration 1's floors, from iteration 1's stars
    fresh = c[~c.source_id.isin(old)].assign(set="fresh")
    t = pd.read_csv(TAIL)
    t["source_id"] = t.source_id.map(pd.read_csv(TAIL_IDS).set_index("dr3_id").dr4_id)  # epoch data go by DR4 id
    print(f"tail: {t.source_id.nunique()} stars, {sum(have(i) for i in t.source_id)} with epoch data")
    t = t[[have(i) for i in t.source_id]].assign(kind="tail", set="tail", train=False)
    t["gbin"] = pd.cut(t.g.clip(9.01, 17.99), G_BINS, labels=False)
    bh = pd.DataFrame(dict(source_id=[BH1, BH2, BH3], plx=[2.088, .861, 1.687], g=[13.77, 12.28, 11.23], gbin=[1, 1, 0],
                           kind="known BH", set="known", train=False))
    s = pd.concat([fresh, t, bh], ignore_index=True)
    s["n_tr"] = [len(load(i)) for i in s.source_id]
    print("dropped, too few transits:", s[s.n_tr < N_MIN][["source_id", "kind", "n_tr"]].to_string())
    s = s[s.n_tr >= N_MIN].reset_index(drop=True)
    keep = ["source_id", "g", "gbin", "plx", "ruwe3", "ruwe4", "train", "set"]
    jobs = [(r[keep].to_dict() | dict(kind=r.kind), {}, fl[int(r.gbin)], i) for i, r in s.iterrows()]
    rng = np.random.default_rng(12)
    q = c[(c.kind == "disturbed") & (~c.train | ~c.source_id.isin(old))].assign(set="messy")  # never trained on
    b = pd.read_csv(RESULTS / "dr4_nss_raw.csv").dropna(subset=["semi_major_axis"]).set_index("source_id").loc[BH3]
    for i in range(n_inj):
        r = q.iloc[rng.integers(len(q))]
        el = dict(inc=np.arccos(rng.uniform(-1, 1)), om=rng.uniform(0, 2 * np.pi), Om=rng.uniform(0, 2 * np.pi), plx=r.plx)
        if i % 2:
            kind, m2 = "messy twin_bh3", 33.0
            el |= dict(P=b.period, e=b.eccentricity, plx=b.parallax, a=b.semi_major_axis)
        else:
            kind, m2 = "messy inject", float(rng.choice((5, 10, 20, 33)))
            el |= dict(P=np.exp(rng.uniform(np.log(1000), np.log(30000))), e=rng.uniform(0, .9))
            el["a"] = ((M1 + m2) * (el["P"] / 365.25) ** 2) ** (1 / 3) * m2 / (M1 + m2) * r.plx
        el["tp"] = 2700 + rng.uniform(0, el["P"])
        jobs.append((r[keep].to_dict() | dict(kind=kind, m2=m2), el, fl[int(r.gbin)], 2 * 10**6 + i))
    with Pool(cpu_count()) as p:
        d = pd.DataFrame(p.imap_unordered(job, jobs, chunksize=4))
    d.sort_values(["set", "kind", "source_id", "P"]).to_csv(OUT2, index=False, float_format="%.6g")


def judge() -> None:
    d1, d2 = pd.read_csv(OUT), pd.read_csv(OUT2)
    (C, F), m, cut = train(d1)
    _, mh, cuth = train(d1, HOSTLESS)
    d = pd.concat([d1[~d1.train].assign(set="iter1 test"), d2], ignore_index=True)
    d["rule"] = rule(d, C, F)
    d["ml"] = m.predict_proba(d[FEATS])[:, 1] > cut
    d["ml_hostless"] = mh.predict_proba(d[HOSTLESS])[:, 1] > cuth
    cols = ["rule", "ml", "ml_hostless"]
    print(f"rule chi12 < {C:g}, f_lo > {F:.3g}; ML cut {cut:.3f}, hostless {cuth:.3f}")
    g = d.groupby(["set", "kind"])
    print(g[cols].mean().round(3).assign(n=g.size(), stars=g.source_id.nunique()).to_string())
    big = d[d.kind.isin(["inject", "messy inject"]) & (d.m2 >= 5)]
    print("\nM2 >= 5 by P, quiet vs messy hosts:\n", big.assign(P=pd.cut(big.P, np.geomspace(1000, 30000, 4).round())).groupby(
        ["P", "kind"], observed=True)[cols].mean().round(2).to_string())
    for name, k in (("disturbed, test + fresh", d.kind == "disturbed"), ("quiet, test + fresh", d.kind == "quiet"),
                    ("tail", d.kind == "tail")):
        for c in cols:
            h, n = int(d[c][k].sum()), int(k.sum())
            lo, hi = wilson(h, n)
            print(f"{name:24s} {c:12s} {h}/{n} = {h / n:.1%} (95 %: {lo:.1%}-{hi:.1%})")
    show = ["source_id", "kind", "g", "plx", "ruwe3", "ruwe4", "n", "chi5", "chi12", "sig", "f_lo", "f_hi", "P_best", "a0_best"] + cols
    real = d.kind.isin(["disturbed", "quiet", "random", "tail", "known BH"])
    print("\nreal stars flagged by any:\n", d[real & d[cols].any(axis=1)][show].round(3).to_string())
    print("\ntail, medians:\n", d[d.kind == "tail"][["ruwe3", "ruwe4", "n", "chi5", "chi12", "sig", "f_lo"]].describe().round(2).to_string())


if __name__ == "__main__":
    match sys.argv[1]:
        case "fetch":
            fetch(pd.read_csv(TAIL_IDS).dr4_id)
        case "score":
            score(int(sys.argv[2]) if len(sys.argv) > 2 else 800)
        case "judge":
            judge()

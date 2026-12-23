"""EXPLORATORY: our screener's rule and an imitation of Cetin's (arXiv:2612.02630) on the same stars. Plan first: EXPLORE_OVERLAP.md.

uv run python -m gaia_dark.explore_overlap score [N_PER_CELL] | judge
"""
import sys
from multiprocessing import Pool, cpu_count

import numpy as np
import pandas as pd

from gaia_dark.dr4 import BH3
from gaia_dark.epoch import have, load
from gaia_dark.epoch_cal import PICKS
from gaia_dark.m1 import RESULTS
from gaia_dark.screener_attack import ITER1, OUT2, wilson
from gaia_dark.screener_run import N_MIN, floors, is_train, job, rule

OUT, M1 = RESULTS / "explore_overlap.csv", 1.0
F3 = 3**3 / (0.607 * M1 + 3) ** 2  # mass function of 3 Msun beside his 2-sigma-low star


def m2_of(f, m1):
    lo, hi = 0.0, 1e4
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if m**3 / (m1 + m) ** 2 < f else (lo, m)
    return hi


def score(n: int) -> None:
    c = pd.read_csv(PICKS)
    c = c[[have(i) for i in c.source_id]]
    c["n_tr"] = [len(load(i)) for i in c.source_id]
    c = c[c.n_tr >= N_MIN]
    c["train"] = [is_train(i) for i in c.source_id]
    old = set(map(int, ITER1.read_text().split()))
    fl = floors(c[c.source_id.isin(old)])  # iteration 1's floors: the rule as it was judged
    keep = ["source_id", "g", "gbin", "plx"]
    real = pd.concat([c[~c.train | ~c.source_id.isin(old)], pd.read_csv(OUT2).query("set in ('tail', 'known')")])
    real = real.drop_duplicates("source_id")
    jobs = [(r[keep].to_dict() | dict(kind="real " + r.kind), {}, fl[int(r.gbin)], i) for i, (_, r) in enumerate(real.iterrows())]
    rng = np.random.default_rng(776)
    for kind in ("quiet", "disturbed"):
        q = c[(c.kind == kind) & c.g.between(13.5, 16) & (~c.train | ~c.source_id.isin(old))]
        print(kind, "hosts:", len(q))
        for m2 in (5.0, 10.0):
            for P in (3000, 4500, 6500, 10000):
                for _ in range(n):
                    r = q.iloc[rng.integers(len(q))]
                    el = dict(P=P, e=rng.uniform(0, .9), inc=np.arccos(rng.uniform(-1, 1)), om=rng.uniform(0, 2 * np.pi),
                              Om=rng.uniform(0, 2 * np.pi), plx=1.0, tp=2700 + rng.uniform(0, P),
                              a=((M1 + m2) * (P / 365.25) ** 2) ** (1 / 3) * m2 / (M1 + m2))
                    jobs.append((r[keep].to_dict() | dict(kind=kind + " host", m2=m2), el, fl[int(r.gbin)], 10**6 + len(jobs)))
    with Pool(cpu_count()) as p:
        pd.DataFrame(p.imap(job, jobs, chunksize=4)).to_csv(OUT, index=False, float_format="%.6g")


def judge() -> None:
    assert abs(m2_of(33**3 / 34**2, 1) - 33) < 1e-6
    d = pd.read_csv(OUT)
    d["ours"] = rule(d, 1.5, .274)
    d["his"] = (d.sig >= 68.7) & (d.f_lo95 > F3) & (d.n >= 40)
    d["only_ours"], d["only_his"] = d.ours & ~d.his, d.his & ~d.ours
    cols = ["ours", "his", "only_ours", "only_his"]
    g = d[d.m2.notna()].groupby(["kind", "m2", "P"])
    print(g[cols].mean().round(2).assign(n=g.size(), hosts=g.source_id.nunique()).to_string())
    for k, v in d[d.m2.isna()].groupby("kind"):
        print(k, len(v), {x: f"{v[x].sum()} ({wilson(v[x].sum(), len(v))[0]:.1%}-{wilson(v[x].sum(), len(v))[1]:.1%})" for x in cols})
    b = d[d.source_id == BH3].iloc[0]
    print("BH3:", b[["n", "span", "chi12", "sig", "P_lo", "P_best", "P_hi", "f_lo", "f_lo95"]].to_dict())
    for f in ("f_lo", "f_lo95"):
        print(f, {m: round(m2_of(b[f], m), 2) for m in (0.76, 0.607 * 0.76)})


if __name__ == "__main__":
    score(int(sys.argv[2]) if len(sys.argv) > 2 else 60) if sys.argv[1] == "score" else judge()

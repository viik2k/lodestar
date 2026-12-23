"""EXPLORATORY: known-answer tests for the epoch reader and the simulator. Written first: EXPLORE_EPOCH.md.

Run: uv run python -m gaia_dark.epoch_test
"""
import numpy as np
import pandas as pd

from gaia_dark.dr4 import BH3, NAMES
from gaia_dark.epoch import load
from gaia_dark.m1 import BH1, BH2, RESULTS
from gaia_dark.sim import DR4_END, SIM, design, elements, fit5, orbit, transits


def basis(tr, P, e, tp):
    """The four Thiele-Innes columns: the orbit is linear in A, B, F, G once P, e, tp are fixed."""
    M = 2 * np.pi * (tr.t.values - tp) / P
    E = M + e * np.sin(M)
    for _ in range(50):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    X, Y = np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E)
    s, c = np.sin(tr.psi.values), np.cos(tr.psi.values)
    return np.column_stack([X * c, X * s, Y * c, Y * s])  # A, B, F, G


def blind(tr: pd.DataFrame):
    """Best (P, e, tp, a0, rms) from a grid, then a local random refine. No published element goes in."""
    D, y, rng = design(tr), tr.al.values, np.random.default_rng(7)
    span = np.ptp(tr.t.values)

    def rss(P, e, tp):
        X = np.column_stack([D, basis(tr, P, e, tp)])
        p, *_ = np.linalg.lstsq(X, y, rcond=None)
        return ((y - X @ p) ** 2).sum(), p

    freqs = np.arange(1 / 20000, 1 / 100, 1 / (6 * span))
    grid = [(rss(1 / f, e, ph / f)[0], 1 / f, e, ph / f) for f in freqs for e in (0, .3, .6, .8)
            for ph in np.arange(0, 1, .1)]
    best = None
    for _, P, e, tp in sorted(grid)[:12]:
        cur, step = (rss(P, e, tp)[0], P, e, tp), 0.1
        while step > 1e-5:
            better = False
            for _ in range(40):
                P2, e2 = cur[1] * np.exp(step * rng.normal()), np.clip(cur[2] + step * rng.normal(), 0, .95)
                tp2 = cur[3] + step * cur[1] * rng.normal()
                r = rss(P2, e2, tp2)[0]
                if r < cur[0]:
                    cur, better = (r, P2, e2, tp2), True
            step *= 1 if better else .5
        best = min(best, cur) if best else cur
    r, P, e, tp = best
    A, B, F, G = rss(P, e, tp)[1][5:]
    u, v = (A * A + B * B + F * F + G * G) / 2, A * G - B * F
    return P, e, tp, np.sqrt(u + np.sqrt(max(u * u - v * v, 0))), np.sqrt(r / (len(y) - 12))


def main() -> None:
    s4 = pd.read_csv(SIM / "src4.csv").set_index("source_id")
    o = pd.read_csv(RESULTS / "dr4_nss_raw.csv").dropna(subset=["semi_major_axis"]).drop_duplicates("source_id").set_index("source_id")
    rows = []
    for sid, tag in ((BH1, "bh1"), (BH2, "bh2"), (BH3, "bh3")):
        tr, pr = load(sid), transits(s4.ra[sid], s4.dec[sid], tag)
        j = np.abs(tr.t.values[:, None] - pr.t.values).argmin(1)
        m = np.abs(tr.t.values - pr.t.values[j]) < 2 / 1440
        dpsi = np.abs(np.angle(np.exp(1j * (tr.psi.values - pr.psi.values[j]))))[m]
        p, rms5 = fit5(tr, tr.al.values, DR4_END + 10)
        pull = [(p[i] - s4.loc[sid, c]) / s4.loc[sid, c + "_error"] for i, c in ((2, "parallax"), (3, "pmra"), (4, "pmdec"))]
        dx, dy = orbit(tr.t, **elements(o.loc[sid]))
        _, rms_o = fit5(tr, tr.al.values - (dx * np.sin(tr.psi) + dy * np.cos(tr.psi)).values, DR4_END + 10)
        P, e, tp, a0, rms_b = blind(tr)
        r = o.loc[sid]
        lim = .2 if sid == BH3 else .05
        rows.append(dict(name=NAMES[sid], n=len(tr), matched=m.mean(), dpsi_deg=np.degrees(np.median(dpsi)),
                         dpf=np.median(np.abs(tr.pf.values - pr.pf.values[j])[m]), pull_plx=pull[0], pull_pmra=pull[1],
                         pull_pmdec=pull[2], med_err=tr.err.median(), rms5=rms5, rms_pub_orbit=rms_o, P=P, P_pub=r.period, e=e,
                         e_pub=r.eccentricity, a0=a0, a0_pub=r.semi_major_axis, rms_blind=rms_b,
                         T1=m.mean() >= .9 and np.degrees(np.median(dpsi)) < .5
                         and np.median(np.abs(tr.pf.values - pr.pf.values[j])[m]) < .01,
                         T2=max(map(abs, pull)) < 1, T3=rms5 / rms_o >= 5 and rms_o < .3,
                         T4=abs(P / r.period - 1) < lim and abs(a0 / r.semi_major_axis - 1) < lim))
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "explore_epoch_bh.csv", index=False)
    print(out.T.to_string())


if __name__ == "__main__":
    main()

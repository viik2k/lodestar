"""EXPLORATORY: known-answer tests for the epoch reader and the simulator. Written first: EXPLORE_EPOCH.md.

Run: uv run python -m gaia_dark.epoch_test
"""
import numpy as np
import pandas as pd

from gaia_dark.dr4 import BH3, NAMES
from gaia_dark.epoch import load
from gaia_dark.m1 import BH1, BH2, RESULTS
from gaia_dark.sim import DR4_END, SIM, design, elements, fit5, orbit, transits


def kepler_rss(D, y, w, t, sn, cs, P, e, tp, full=False):
    """Weighted chi2 of the best 5-parameter + Kepler model for a batch of (P, e, tp).

    The orbit is linear in the Thiele-Innes A, B, F, G once P, e, tp are fixed, so project the 5 single-star
    columns out once (QR) and solve a 4x4 system per orbit."""
    P, e, tp = (np.atleast_1d(np.asarray(v, float))[:, None] for v in (P, e, tp))
    M = 2 * np.pi * (((t - tp) / P + .5) % 1 - .5)
    E = M + e * np.sin(M) / (1 - np.sin(M + e) + np.sin(M))
    for _ in range(12):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    X, Y = np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E)
    q = np.sqrt(w)
    Q, _ = np.linalg.qr(D * q[:, None])
    B = np.stack([X * cs, X * sn, Y * cs, Y * sn], -1) * q[None, :, None]  # A, B, F, G
    B = B - np.einsum("tk,nkj->ntj", Q, np.einsum("tk,ntj->nkj", Q, B))
    yy = y * q - Q @ (Q.T @ (y * q))
    N = np.einsum("nti,ntj->nij", B, B)
    N = N + np.eye(4) * (1e-10 * np.trace(N, axis1=1, axis2=2))[:, None, None]
    b = np.einsum("nti,t->ni", B, yy)
    p = np.linalg.solve(N, b[..., None])[..., 0]
    chi2 = (yy @ yy) - (p * b).sum(1)
    return (chi2, p) if full else chi2


def a0_of(p):
    A, B, F, G = p.T
    u, v = (A * A + B * B + F * F + G * G) / 2, A * G - B * F
    return np.sqrt(u + np.sqrt(np.maximum(u * u - v * v, 0)))


def blind(tr: pd.DataFrame):
    """Best (P, e, tp, a0, rms) from a grid, then a batched random refine. No published element goes in."""
    rng = np.random.default_rng(7)
    args = (design(tr), tr.al.values, np.ones(len(tr)), tr.t.values, np.sin(tr.psi.values), np.cos(tr.psi.values))
    span, t0 = np.ptp(tr.t.values), tr.t.min()
    f, e, ph = (x.ravel() for x in np.meshgrid(np.arange(1 / 20000, 1 / 100, 1 / (6 * span)), (0, .3, .6, .8),
                                               np.arange(0, 1, .1), indexing="ij"))
    P, tp = 1 / f, t0 + ph / f
    c = kepler_rss(*args, P, e, tp)
    fits = []
    for i in np.argsort(c)[:12]:
        cur, step = (c[i], P[i], e[i], tp[i]), 0.1
        for _ in range(400):  # shrink only when a whole batch finds nothing better
            z = rng.normal(size=(3, 100)) * step
            P2, e2, tp2 = cur[1] * np.exp(z[0]), np.clip(cur[2] + z[1], 0, .95), cur[3] + cur[1] * z[2]
            c2 = kepler_rss(*args, P2, e2, tp2)
            k = c2.argmin()
            if c2[k] < cur[0] * (1 - 1e-9):
                cur = (c2[k], P2[k], e2[k], tp2[k])
            else:
                step *= .5
            if step < 1e-5:
                break
        fits.append(cur)
    c, P, e, tp = min(fits)
    return P, e, tp, a0_of(kepler_rss(*args, P, e, tp, full=True)[1])[0], np.sqrt(c / (len(tr) - 12))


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

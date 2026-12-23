"""EXPLORATORY (ROADMAP.md §4.2): what is the LIGHTEST dark companion that explains a star's transits?

Method and pass lines written first, in EXPLORE_SCREENER.md. Library only; screener_run.py runs it.

For each trial period the best Kepler orbit is found (P, e, tp by batched search, the other nine parameters linear).
Each orbit has an astrometric mass function  f = (a0/plx)^3 / P^2 = M2^3 / (M1+M2)^2  (Msun, AU, yr) if the companion
is dark. Past the data's span P is not measured, so the score is the SMALLEST f of any orbit that fits.
Not a certified limit: only the best orbit per trial period is kept, on a coarse grid past the span (EXPLORE_OVERLAP.md).
"""
import numpy as np
import pandas as pd

from gaia_dark.epoch_test import a0_of
from gaia_dark.sim import design

E_COARSE, PH = (0.0, 0.3, 0.6, 0.85), np.arange(0, 1, 0.1)
LONG = np.geomspace(1.0, 12.0, 12)  # trial periods past the span, in spans
P_MIN, D_CHI2, KEEP = 50.0, 16.0, 10  # shortest period tried; "fits" = within 16 of the best (rescaled) chi2; short nodes refined
FLOOR = 0.03  # mas per transit added in quadrature: placeholder, set from the quiet training stars


class Star:
    """One star's transits, whitened, with the five single-star columns projected out once."""

    def __init__(self, tr: pd.DataFrame, floor: float):
        self.t, self.sn, self.cs = tr.t.values, np.sin(tr.psi.values), np.cos(tr.psi.values)
        self.q = 1 / np.sqrt(tr.err.values**2 + floor**2)
        self.y, self.D = tr.al.values * self.q, design(tr) * self.q[:, None]
        self.Q, self.R = np.linalg.qr(self.D)
        self.yy = self.y - self.Q @ (self.Q.T @ self.y)
        self.n, self.chi5 = len(tr), float(self.yy @ self.yy)

    def orbits(self, P, e, tp, full=False):
        P, e, tp = (np.atleast_1d(np.asarray(v, float))[:, None] for v in (P, e, tp))
        M = 2 * np.pi * (((self.t - tp) / P + .5) % 1 - .5)
        E = M + e * np.sin(M) / (1 - np.sin(M + e) + np.sin(M))
        for _ in range(7):
            E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        X, Y = (np.cos(E) - e) * self.q, np.sqrt(1 - e * e) * np.sin(E) * self.q
        B0 = np.stack([X * self.cs, X * self.sn, Y * self.cs, Y * self.sn], -1)
        QB = np.matmul(self.Q.T, B0)
        B = B0 - np.matmul(self.Q, QB)
        Bt = np.swapaxes(B, 1, 2)
        N = Bt @ B
        N = N + np.eye(4) * (1e-9 * np.trace(N, axis1=1, axis2=2) + 1e-300)[:, None, None]
        b = Bt @ self.yy
        p = np.linalg.solve(N, b[..., None])[..., 0]
        chi2 = np.maximum(self.chi5 - (p * b).sum(1), 0)
        if not full:
            return chi2
        lin = np.linalg.solve(self.R, (self.Q.T @ self.y)[:, None] - np.einsum("nkj,nj->nk", QB, p).T)
        return chi2, a0_of(p), lin[2]  # chi2, a0 (mas), parallax (mas)


def profile(s: Star, rng) -> pd.DataFrame:
    """Best orbit at each trial period: P, e, tp, chi2, a0, plx."""
    span = np.ptp(s.t)
    short = 1 / np.arange(1 / span, 1 / P_MIN, 1 / (5 * span))
    P = np.concatenate([short, span * LONG[1:]])
    g = [x.ravel() for x in np.meshgrid(P, E_COARSE, PH, indexing="ij")]
    tp = s.t.min() + g[2] * g[0]
    c = np.concatenate([s.orbits(g[0][i:i + 1000], g[1][i:i + 1000], tp[i:i + 1000]) for i in range(0, len(tp), 1000)])
    c, m = c.reshape(len(P), -1), len(short)
    nodes = np.concatenate([np.argsort(c[:m].min(1))[:KEEP], np.arange(m, len(P))])
    # refine every kept node at once: long periods stay on their grid value, short ones may move half a step
    k = c[nodes].argmin(1) + nodes * c.shape[1]
    cur = np.array([g[0][k], g[1][k], tp[k], c.ravel()[k]])
    free, step = nodes < m, np.full(len(nodes), 0.15)
    lo = 1 / (1 / P[nodes] + 0.6 / (5 * span))
    hi = 1 / np.maximum(1 / P[nodes] - 0.6 / (5 * span), 1 / (1.05 * span))
    for _ in range(45):
        z = rng.normal(size=(3, len(nodes), 24)) * step[:, None]
        P2 = np.where(free[:, None], np.clip(cur[0][:, None] * np.exp(z[0] * .2), lo[:, None], hi[:, None]), cur[0][:, None])
        e2, t2 = np.clip(cur[1][:, None] + z[1], 0, .95), cur[2][:, None] + cur[0][:, None] * z[2]
        c2 = s.orbits(P2.ravel(), e2.ravel(), t2.ravel()).reshape(P2.shape)
        j = c2.argmin(1)
        i = np.arange(len(nodes))
        win = c2[i, j] < cur[3]
        cur[:, win] = np.array([P2[i, j], e2[i, j], t2[i, j], c2[i, j]])[:, win]
        step = np.where(win, step * 1.1, step * .6).clip(1e-6, .3)
    chi2, a0, plx = s.orbits(*cur[:3], full=True)
    return pd.DataFrame(dict(P=cur[0], e=cur[1], tp=cur[2], chi2=chi2, a0=a0, plx=plx))


def features(tr: pd.DataFrame, plx: float, floor: float = FLOOR, seed: int = 0) -> dict:
    """The screener's numbers for one star. plx: the catalogue parallax (mas), the fallback if a fit's is worse than half of it."""
    s = Star(tr, floor)
    d = profile(s, np.random.default_rng(seed))
    b = d.loc[d.chi2.idxmin()]
    dof = max(s.n - 12, 1)
    red = max(b.chi2 / dof, 1.0)  # rescale, so a badly fitting star gets no false precision
    ok = d[d.chi2 <= b.chi2 + D_CHI2 * red]
    f = (ok.a0 / np.maximum(ok.plx, plx / 2)) ** 3 / (ok.P / 365.25) ** 2
    f95 = f[ok.chi2 <= b.chi2 + 2.71 * red].min()  # the one-sided 95 % version, for explore_overlap.py; not used by the rule
    return dict(f_lo95=f95, n=s.n, span=np.ptp(s.t), chi5=s.chi5 / max(s.n - 5, 1), chi12=b.chi2 / dof,
                sig=(s.chi5 - b.chi2) / red, f_lo=f.min(), f_hi=f.max(), P_best=b.P, P_lo=ok.P.min(), P_hi=ok.P.max(),
                e_best=b.e, a0_best=b.a0, plx_fit=b.plx)

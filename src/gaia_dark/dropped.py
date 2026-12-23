"""EXPLORATORY: is the companion dark in the 56 systems dropped on 5 December? Plan and verdict rules: EXPLORE_DROPPED.md.

Run: uv run --with scipy python -m gaia_dark.dropped controls | fetch | sim | fit | loose | table
"""
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from types import SimpleNamespace

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from gaia_dark.dr4 import BH3, _q
from gaia_dark.epoch import fetch, have, load
from gaia_dark.m1 import DATA, RESULTS
from gaia_dark.sim import T_REF, design

ORBITS, STARS = RESULTS / "explore_dropped_orbits.csv", RESULTS / "explore_dropped_stars.csv"
AU_KMS = 86400 / (2 * np.pi * 1.495978707e8)  # K [km/s] x P [d] -> a1 sin i [au]
F_K = 1.036149e-7
ZP = (0.0, -0.0628)  # parallax zero points tried, mas: none, and the DR4 value quoted by arXiv:2612.23196
D9 = 9.0  # delta chi2 that rejects a model
COSI = np.linspace(-.99, .99, 100)
OMG = np.radians(np.arange(0, 360, 4))
M1S = np.geomspace(.3, 20, 30)


def ms_table():
    """Mamajek's dwarf sequence: (log10 mass, M_G), 0.5 mag fainter than the mean dwarf (a young star is fainter)."""
    m, g = [], []
    for ln in open(DATA / "mamajek.txt"):
        x = ln.split()
        if len(x) > 31 and x[0][0] in "BAFGK" and x[0].endswith("V") and not ln.startswith("#"):
            mv, mg, ms = x[7], x[13], x[30]
            try:
                g.append((float(mg) if "..." not in mg else float(mv.rstrip(":"))) + .5)
                m.append(np.log10(float(ms.rstrip(":"))))
            except ValueError:
                g = g[:len(m)]
    o = np.argsort(m)
    return np.array(m)[o], np.array(g)[o]


_MS = None


def mg_ms(mass):
    global _MS
    _MS = _MS or ms_table()
    lm, g = _MS
    x = np.log10(mass)
    return np.where(x > lm[-1], g[-1] - 5 * (x - lm[-1]), np.interp(x, lm, g))  # L ~ M^2 above 18 Msun


def m2_of(f, m1, sini):
    """Companion mass from M2^3 sin^3 i / (M1 + M2)^2 = f, by fixed-point iteration (monotone, converges)."""
    m2 = np.maximum(f / sini**3, 1.0) + m1
    for _ in range(200):
        m2 = (f * (m1 + m2) ** 2) ** (1 / 3) / sini
    return m2


class Star:
    """One star's transits, orbit shape fixed by the RVs. chi2(i, Omega, R): position, proper motion and parallax are
    solved exactly; the photocentre orbit is R x K1 P sqrt(1-e^2)/(2 pi sin i) x parallax. R = 1 is a dark companion, R >= 0."""

    def __init__(self, tr, o, err=None):
        e, w_ = np.nan_to_num(o.eccentricity), np.radians(np.nan_to_num(o.arg_periastron))
        self.tr, self.k = tr, o.K1 * o.period * np.sqrt(1 - e * e) * AU_KMS
        self.f = F_K * (1 - e * e) ** 1.5 * o.K1**3 * o.period
        self.dR = 2 * o.e_K1 / o.K1
        M = 2 * np.pi * (((tr.t.values - T_REF - o.t_periastron) / o.period + .5) % 1 - .5)
        E = M + e * np.sin(M)
        for _ in range(60):
            E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
        X, Y = np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E)
        self.c, self.s = np.cos(w_) * X - np.sin(w_) * Y, np.sin(w_) * X + np.cos(w_) * Y  # along and across the node
        self.sn, self.cs = np.sin(tr.psi.values), np.cos(tr.psi.values)
        self.set(tr.al.values, tr.err.values if err is None else err)

    def set(self, y, err):
        q = 1 / err
        D = design(self.tr)
        Q, _ = np.linalg.qr(D[:, [0, 1, 3, 4]] * q[:, None])
        # node offset N = c, perpendicular = s cos i; dDec = N cosO - T sinO, dRA = N sinO + T cosO
        cols = np.column_stack([D[:, 2], self.c * self.cs, self.c * self.sn, self.s * self.sn, self.s * self.cs, y]) * q[:, None]
        cols = cols - Q @ (Q.T @ cols)
        self.G, self.y, self.err = cols.T @ cols, y, err
        self.n = len(y)

    def chi2(self, ci, Om, R, zp=0.0, full=False):
        ci, Om, R = np.broadcast_arrays(ci, Om, R)
        a = R * self.k / np.sqrt(1 - ci**2)
        co, so = np.cos(Om), np.sin(Om)
        v = np.stack([np.ones_like(a), a * co, a * so, a * ci * co, -a * ci * so], -1)  # weights of the first 5 columns
        G = self.G
        gg = np.einsum("...i,ij,...j->...", v, G[:5, :5], v)
        yg = v @ G[:5, 5] - zp * (v @ G[:5, 0])
        yy = G[5, 5] - 2 * zp * G[5, 0] + zp * zp * G[0, 0]
        plx = np.maximum(yg / gg, 0)
        c = yy - 2 * plx * yg + plx**2 * gg
        return (c, plx) if full else c

    def ci_max(self):
        return np.sqrt(1 - min(.999, (self.f / 100) ** (2 / 3)))  # a companion above ~100 Msun is not considered

    def best(self, fR, extra=None, zp=0.0):
        """Minimise over cos i, Omega and one extra parameter grid x; fR(ci, x) gives R. Returns chi2 and the solution."""
        cm = self.ci_max()
        x = np.array([0.0]) if extra is None else extra
        ci, x_ = np.meshgrid(COSI * cm, x, indexing="ij")
        R = fR(ci, x_)
        c = self.chi2(ci[..., None], OMG, R[..., None], zp)
        out = None
        for i in np.argsort(c, axis=None)[[0, 1, 5, 20]]:
            j = np.unravel_index(i, c.shape)
            p0 = np.array([ci[j[:2]], OMG[j[2]], x_[j[:2]]])
            fr = (lambda p: self.chi2(p[0], p[1], float(fR(p[0], np.clip(p[2], x[0], x[-1]))), zp).item()
                  if abs(p[0]) <= cm else 1e12)
            fn = (lambda p: fr([p[0], p[1], 0.0])) if extra is None else fr
            r = minimize(fn, p0[:2] if extra is None else p0, method="Nelder-Mead", options=dict(xatol=1e-5, fatol=1e-3, maxiter=900))
            if out is None or r.fun < out[0]:
                p = np.append(r.x, 0.0)[:3]
                Rb = float(fR(p[0], np.clip(p[2], x[0], x[-1])))
                out = (r.fun, p[0], p[1] % (2 * np.pi), Rb, self.chi2(p[0], p[1], Rb, zp, True)[1].item())
        return dict(zip(("chi2", "ci", "Om", "R", "plx"), out))

    def edge(self, F, sign, zp) -> float:
        """2 sigma end of the R interval (profile delta chi2 = 4 over cos i and Omega), by bisection; range 0-5."""
        def d(R):
            return self.best(lambda ci, x: R + 0 * x, zp=zp)["chi2"] - F["chi2"]
        a, b = F["R"], 0.0 if sign < 0 else 5.0
        if d(b) < 4:
            return b
        for _ in range(12):
            m = (a + b) / 2
            a, b = (m, b) if d(m) < 4 else (a, m)
        return b

    def jitter(self):
        """Along-scan excess noise that makes the free-R fit's reduced chi2 one; clips > 4.5 sigma transits once."""
        e0 = self.tr.err.values
        Rs = np.linspace(0, 3, 31)
        s = 0.0
        for _ in range(4):
            self.set(self.y, np.hypot(e0, s))
            c = self.best(lambda ci, x: x, Rs)["chi2"]
            dof = self.n - 8
            if c <= dof and s == 0:
                break
            lo, hi = 0.0, 5.0  # solve for s with this fit's residuals frozen (then refit)
            res = self.resid(self.best(lambda ci, x: x, Rs))
            for _ in range(40):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if (res**2 / (e0**2 + mid**2)).sum() > dof else (lo, mid)
            s = (lo + hi) / 2
        self.set(self.y, np.hypot(e0, s))
        return s

    def orb(self, p):
        a = p["R"] * self.k / np.sqrt(1 - p["ci"] ** 2) * p["plx"]
        N, T = self.c, self.s * p["ci"]
        co, so = np.cos(p["Om"]), np.sin(p["Om"])
        return a * ((N * so + T * co) * self.sn + (N * co - T * so) * self.cs)

    def resid(self, p):
        y = self.y - self.orb(p)
        D = design(self.tr) / self.err[:, None]
        b, *_ = np.linalg.lstsq(D, y / self.err, rcond=None)
        return y - design(self.tr) @ b


def r_lum(st, MG, pair):
    """R(cos i, log10 M1) if the companion is one dwarf (or two equal ones) sharing the system's light M_G."""
    def f(ci, lm1):
        m1, si = 10.0**lm1, np.sqrt(1 - np.asarray(ci) ** 2)
        m2 = m2_of(st.f, m1, si)
        n = 2 if pair else 1
        beta = n * 10 ** (-.4 * (mg_ms(m2 / n) - MG))
        # |R|: from astrometry alone a flipped orbit is the same orbit with the node turned by 180 deg.
        return np.where(beta >= 1, 99.0, np.abs(1 - beta * (1 + m1 / m2)))  # beta >= 1: outshines the system, impossible
    return f


def clip(tr, o):
    """Jitter, then drop transits beyond 4.5 sigma once."""
    st = Star(tr, o)
    s = st.jitter()
    r = st.resid(st.best(lambda ci, x: x, np.linspace(0, 3, 31)))
    bad = np.abs(r) > 4.5 * st.err
    if bad.any() and bad.mean() < .1:
        st = Star(tr[~bad].reset_index(drop=True), o)
        s = st.jitter()
    return st, s, int(bad.sum())


def analyse(st, o, lum=True) -> dict:
    """All models under both zero points. d_X is chi2_X - chi2_dark, smallest over the nuisance choices."""
    out = {}
    Rs = np.linspace(0, 3, 61)
    for z, zp in enumerate(ZP):
        S = st.chi2(0.0, 0.0, 0.0, zp).item()
        F = st.best(lambda ci, x: x, Rs, zp)
        D = st.best(lambda ci, x: 1 + x, np.linspace(-st.dR, st.dR, 7), zp)
        F = min(F, D, key=lambda p: p["chi2"])
        r = dict(S_D=S - D["chi2"], D_F=D["chi2"] - F["chi2"], R=F["R"], plx=D["plx"], inc=np.degrees(np.arccos(D["ci"])),
                 a0=D["R"] * st.k / np.sqrt(1 - D["ci"] ** 2) * D["plx"], a0_F=F["R"] * st.k / np.sqrt(1 - F["ci"] ** 2) * F["plx"])
        r["R_lo"], r["R_hi"] = (st.edge(F, d, zp) for d in (-1, 1))
        if lum:
            for nm, pair in (("one", False), ("pair", True)):
                d = []
                for extra_ag in (0, 1):
                    MG = o.g + 5 * np.log10(max(D["plx"], .01) / 100) - np.nan_to_num(o.ag) - extra_ag
                    d.append(st.best(r_lum(st, MG, pair), np.log10(M1S), zp)["chi2"] - D["chi2"])
                r[f"{nm}_D"] = min(d)
        for k, v in r.items():
            out.setdefault(k, []).append(v)
    agg = dict(S_D=min, D_F=min, one_D=min, pair_D=min, R_lo=min, R_hi=max)
    # a0_zp0, plx_zp0: without the zero point, for comparison with papers that apply none
    return {k: agg[k](v) if k in agg else v[1] for k, v in out.items()} | dict(
        a0_zp0=out["a0"][0], plx_zp0=out["plx"][0], R_zp0=out["R"][0])


def verdict(r) -> str:
    """The rules of EXPLORE_DROPPED.md, astrometry only."""
    if r["D_F"] > D9:
        # R < 1 under both zero points: one star flips from 0.87 to 1.23 between them, which is no verdict
        return "luminous favoured" if max(r["R"], r["R_zp0"]) < 1 else "can't tell (R depends on the zero point)"
    if r["S_D"] > 25 and r["one_D"] > D9:
        return "dark favoured" if r["pair_D"] > D9 else "can't tell (one star out, a pair not)"
    return "can't tell"


def stars() -> pd.DataFrame:
    """Orbit elements and photometry: the 56 plus the controls (EXPLORE_DROPPED.md), one RV orbit a star."""
    C = ("n.source_id, n.solution_type, n.period, n.period_error, n.eccentricity, n.eccentricity_error, n.arg_periastron, "
         "n.arg_periastron_error, n.t_periastron, n.t_periastron_error, n.center_of_mass_velocity AS gamma, "
         "n.semi_amplitude_primary AS k1, n.semi_amplitude_primary_error AS e_k1, n.semi_amplitude_secondary AS k2, n.significance, "
         "g.phot_g_mean_mag AS g, g.bp_rp, g.parallax, g.ag, g.ruwe, g.ra, g.dec FROM gaiadr4.nss_two_body_orbit AS n "
         "JOIN gaiadr4.gaia_source AS g ON g.source_id = n.source_id WHERE n.semi_amplitude_primary > 0 AND ")
    ids = pd.read_csv(RESULTS / "explore_dr4_new_candidates.csv").source_id
    bh = pd.read_csv(RESULTS / "explore_dr4_dpac_vs_armB.csv").query("confidence_level == 1").source_id
    # twins: two visible stars of equal mass, so the light centre barely moves (R ~ 0), at the 56's kind of size
    wh = dict(dropped=f"n.source_id IN ({','.join(map(str, ids))})", solid=f"n.source_id IN ({','.join(map(str, bh))})",
              twin="n.solution_type = 'SB2' AND n.semi_amplitude_secondary BETWEEN 0.97 * n.semi_amplitude_primary AND "
                   "1.03 * n.semi_amplitude_primary AND n.period BETWEEN 20 AND 600 AND g.phot_g_mean_mag BETWEEN 10 AND 14")

    def get(kind):
        path = DATA / f"explore_dropped_{kind}.csv"
        if not path.exists():
            _q(f"SELECT {C} {wh[kind]}", sync=False).to_csv(path, index=False)
        return pd.read_csv(path).assign(kind=kind)
    with ThreadPoolExecutor(3) as ex:
        a, b, t = ex.map(get, wh)
    t = t[t.significance > 20].sort_values("source_id")
    t["alpha"] = t.k1 * t.period * np.sqrt(1 - t.eccentricity**2) * AU_KMS * t.parallax
    t = t[t.alpha.between(.1, 1)].sample(12, random_state=1).assign(kind="twin")
    d = pd.concat([a, b, t], ignore_index=True).rename(columns=dict(k1="K1", e_k1="e_K1"))
    d = d.sort_values("significance", ascending=False).drop_duplicates("source_id")
    d["alpha"] = d.K1 * d.period * np.sqrt(1 - d.eccentricity.fillna(0) ** 2) * AU_KMS * d.parallax
    return d.sort_values(["kind", "source_id"]).reset_index(drop=True)


def blind_p(tr) -> tuple[float, float]:
    """Best period (d) and photocentre a0 of a circular orbit from the astrometry alone, 20-1000 d."""
    from gaia_dark.epoch_test import a0_of, kepler_rss
    P = 1 / np.arange(1 / 1000, 1 / 20, 1 / (8 * np.ptp(tr.t)))
    z = np.zeros_like(P)
    c, p = kepler_rss(design(tr), tr.al.values, 1 / (tr.err.values**2 + .03**2), tr.t.values, np.sin(tr.psi.values),
                      np.cos(tr.psi.values), P, z, z, full=True)
    i = c.argmin()
    return P[i], a0_of(p)[i]


def _fit(o):
    tr = load(o.source_id)
    st, s, nclip = clip(tr, o)
    r = analyse(st, o)
    P, a0b = blind_p(tr)
    return dict(source_id=o.source_id, kind=o.kind, P=o.period, K1=o.K1, f_K=st.f, G=o.g, n=st.n, clipped=nclip, jitter=s,
                P_blind=P, a0_blind=a0b, **r, verdict=verdict(r))


def _sim(o):
    """This star's own transits and errors with a planted orbit: R = 1, 0.5, 0 at i = 60 deg, random node, 3 draws each."""
    tr = load(o.source_id)
    st, s, _ = clip(tr, o)
    rng = np.random.default_rng(int(o.source_id % 2**32))
    rows = []
    for R in (1, .5, 0):
        for _ in range(3):
            p = dict(ci=.5, Om=rng.uniform(0, 2 * np.pi), R=R, plx=max(o.parallax, .05))
            st.set(st.orb(p) + p["plx"] * st.tr.pf.values + rng.normal(size=st.n) * st.err, st.err)
            r = analyse(st, o, lum=R == 1)
            rows.append(dict(source_id=o.source_id, R_true=R, D_F=r["D_F"], S_D=r["S_D"], R=r["R"], R_lo=r["R_lo"], R_hi=r["R_hi"],
                             one_D=r.get("one_D"), pair_D=r.get("pair_D")))
    return rows


def _loose(o):
    """Added after the verdicts were seen; it can only weaken them. Let the RV orbit's P, e, omega and T move too, each held
    by its published error (as if uncorrelated, which is looser than the truth), and ask again if a dark companion fits."""
    tr = load(o.source_id)
    st, s, _ = clip(tr, o)
    tr, err = st.tr, st.err
    sig = np.array([o.period_error, o.eccentricity_error, o.arg_periastron_error, o.t_periastron_error])
    p0 = np.array([o.period, o.eccentricity, o.arg_periastron, o.t_periastron])
    out = {}
    for m, fR, x in (("D", lambda ci, x: 1 + x, np.linspace(-st.dR, st.dR, 5)), ("F", lambda ci, x: x, np.linspace(0, 3, 31))):
        def f(z, zp):
            P, e, w, T = p0 + z * sig
            if not 0 <= e < .97 or P <= 0:
                return 1e9
            q = SimpleNamespace(**{**vars(o), "period": P, "eccentricity": e, "arg_periastron": w, "t_periastron": T})
            return Star(tr, q, err).best(fR, x, zp)["chi2"] + (z**2).sum()
        out[m] = [minimize(f, np.zeros(4), (zp,), method="Nelder-Mead",
                           options=dict(initial_simplex=np.vstack([np.zeros(4), 1.5 * np.eye(4)]), maxfev=160, fatol=.05, xatol=.02)).fun
                  for zp in ZP]
    return dict(source_id=o.source_id, P=o.period, D_F_loose=min(d - f for d, f in zip(out["D"], out["F"])))


# Evidence from outside the fits (looked up 2026-12-23; VizieR's CfA mirror, papers' own tables)
NOTES = {
    460498563758448512: "LAMOST (13 nights) gives half of Gaia's K; arXiv:2612.09075 calls it eclipsing",
    4156611968305726592: "arXiv:2612.10109 (second tier) fits a0 0.132 +- 0.012 mas, half the dark prediction, without using K",
    3401898906303342848: "one LAMOST spectrum is 171 km/s from Gaia's orbit; in DPAC's compact-companion search 2612.27483",
    5880159842877908352: "published candidate, arXiv:2612.23196, whose author keeps a stellar pair open",
    4266094571682171136: "published candidate, arXiv:2612.21534 rank 1",
    5350828522636862976: "arXiv:2612.30798 sets it aside as a probable luminous giant",
    5609675068989104384: "on DPAC's follow-up list, 2612.04279 Table D.1",
    5546523656584044032: "Be star: disc emission can fake the velocities",
    3132603018036157696: "one LAMOST spectrum is 68 km/s from Gaia's orbit (12 Gaia velocities)",
    448509553389134848: "one LAMOST night agrees with Gaia's orbit to 1 km/s",
    2199766353613691392: "one LAMOST night agrees with Gaia's orbit to 2 km/s",
    2058010275115738880: "VSX: eclipsing at P (survey class)", 2031113506311851904: "VSX: eclipsing at P (survey class)",
    2929565719083290240: "VSX: eclipsing at P (survey class)", 5876480048024088064: "VSX: eclipsing at P (survey class)",
    6053572304234395648: "VSX: eclipsing at P (survey class)",
}


def table() -> None:
    """The 56 with a final verdict and its reason -> results/explore_dropped.csv and plots/explore_dropped.png."""
    d = pd.read_csv(RESULTS / "explore_dropped_fits.csv").query("kind == 'dropped'")
    loose = pd.read_csv(RESULTS / "explore_dropped_loose.csv").set_index("source_id").D_F_loose
    ecl = pd.read_csv(RESULTS / "explore_dr4_sb1_sweep.csv").drop_duplicates("source_id").set_index("source_id").ecl_p
    rows = []
    for o in d.itertuples(index=False):
        v, sees = o.verdict, o.S_D > 25
        if v == "luminous favoured" and loose.get(o.source_id, 99) <= D9:
            v, why = "can't tell", "dark is rejected only if the RV orbit is taken as exact"
        elif v == "luminous favoured" and min(o.one_D, o.pair_D) > D9:
            v, why = "can't tell", "neither a dark companion nor a star fits: suspect the RV orbit"
        elif v == "luminous favoured":
            why = "the light moves less than the star does" if sees else "a dark companion's wobble should show and does not"
        elif v == "can't tell (R depends on the zero point)":
            v, why = "can't tell", "no R fits under both parallax zero points"
        elif v == "dark favoured":
            why = "dark fits, one star or a pair does not"
        else:
            why = "wobble seen, dark and luminous both fit" if sees else "expected wobble too small for these transits"
        p = ecl.get(o.source_id, np.nan)
        if abs(p / o.P - 1) < .01:
            v, why = "luminous favoured", "DR4 lists it as eclipsing at the orbital period" + (f"; also {why}" if v == "luminous favoured" else "")
        rows.append(dict(label="EXPLORATORY", source_id=o.source_id, verdict=v, reason=why, period_d=o.P, K1=o.K1, f_K=o.f_K, G=o.G, n_transits=o.n,
                         R=o.R, R_lo=o.R_lo, R_hi=o.R_hi, R_zp0=o.R_zp0, a0_mas=o.a0_F, a0_dark_mas=o.a0, parallax_mas=o.plx,
                         dchi2_no_orbit=o.S_D, dchi2_dark=o.D_F, dchi2_one_star=o.one_D, dchi2_pair=o.pair_D, note=NOTES.get(o.source_id, "")))
    ceph = 5258280842214814336
    rows.append(dict(label="EXPLORATORY", source_id=ceph, verdict="can't tell", reason="not tested: DR4 has no RV orbit",
                     note="Cepheid binary; VELOCE II (2024A&A...690A.284S) finds f(M) 0.47 Msun at another period, no black hole needed"))
    t = pd.DataFrame(rows)
    assert len(t) == 56 and t.source_id.is_unique and set(t.source_id) == set(pd.read_csv(RESULTS / "explore_dr4_new_candidates.csv").source_id)
    order = {"dark favoured": 0, "can't tell": 1, "luminous favoured": 2}
    t["_s"] = (t.dchi2_no_orbit > 25) & (t.verdict != "luminous favoured")
    t = t.sort_values(["verdict", "_s", "R_lo"], key=lambda c: c.map(order) if c.name == "verdict" else -c.astype(float)).drop(columns="_s")
    t.round(4).to_csv(RESULTS / "explore_dropped.csv", index=False)
    print(t.groupby(["verdict", "reason"]).size().to_string())
    figure(t)


def figure(t) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    f = pd.read_csv(RESULTS / "explore_dropped_fits.csv")
    ink, soft = "#191919", "#666666"
    groups = [("Known black holes (control)", f[f.kind == "solid"], "#257de0", "s"),
              ("The 56: wobble seen, or its absence is telling", None, None, "o"),
              ("Pairs of equal stars (control)", f[f.kind == "twin"], "#257de0", "s")]
    t = t[(t.dchi2_no_orbit > 25) | (t.dchi2_dark > D9)]
    fig, ax = plt.subplots(figsize=(8.5, 10), facecolor="#ffffff")
    ax.set_facecolor("#ffffff")
    y, ticks, seen = 0, [], set()
    for name, g, col, mk in groups:
        ax.text(0.0, y + .1, name, fontsize=9, weight="bold", color=ink, va="center")
        y -= 1
        g = (t if g is None else g).sort_values("R", ascending=False)
        for o in g.itertuples():
            lum = getattr(o, "verdict", "") == "luminous favoured"
            c, lab = (col, "control") if col else (("#f47230", "companion shines") if lum else ("#8a8984", "can't tell"))
            ax.plot([o.R_lo, min(o.R_hi, 2.02)], [y, y], color=c, lw=2, solid_capstyle="round")
            ax.plot(o.R, y, mk, color=c, ms=7, mec="#ffffff", mew=1, label=lab if lab not in seen else None)
            seen.add(lab)
            ticks.append((y, str(o.source_id)))
            y -= 1
        y -= .6
    ax.axvline(1, color=ink, lw=1)
    ax.text(1.01, 1.0, "dark companion", fontsize=8.5, color=ink)
    ax.set(xlim=(-.02, 2), ylim=(y + .5, 1.6), xlabel="R = observed wobble / wobble if the companion is dark   (2σ range; ranges past 2 are cut)")
    ax.set_yticks([a for a, _ in ticks], [b for _, b in ticks], fontsize=7, color=soft)
    ax.grid(axis="x", color="#e1e0d9", lw=.7)
    ax.set_axisbelow(True)
    ax.tick_params(length=0, colors=soft)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.legend(loc="lower right", fontsize=8.5, frameon=False, labelcolor=soft)
    ax.set_title("Does the light move as far as the star does?", loc="left", fontsize=12, color=ink)
    fig.tight_layout()
    fig.savefig(RESULTS.parent / "plots" / "explore_dropped.png", dpi=130)


def main() -> None:
    cmd = sys.argv[1]
    if cmd == "controls":
        d = stars()
        d.to_csv(STARS, index=False)
        print(d.kind.value_counts().to_string())
        return
    if cmd == "table":
        return table()
    d = pd.read_csv(STARS)
    if cmd == "fetch":
        fetch(d.source_id)
        print("have", sum(have(i) for i in d.source_id), "of", len(d))
        return
    d = d[[have(i) for i in d.source_id]]
    rows = [SimpleNamespace(**r) for r in d.to_dict("records")]
    with ProcessPoolExecutor() as ex:
        if cmd == "sim":
            out = pd.DataFrame([x for r in ex.map(_sim, [r for r in rows if r.kind == "dropped"]) for x in r])
            out.to_csv(RESULTS / "explore_dropped_sim.csv", index=False)
            out["dark_rejected"] = out.D_F > D9
            out["covered"] = (out.R_true >= out.R_lo) & (out.R_true <= out.R_hi)
            print(out.groupby("R_true")[["dark_rejected", "covered"]].mean())
        elif cmd == "loose":
            lum = pd.read_csv(RESULTS / "explore_dropped_fits.csv").query("verdict == 'luminous favoured' and kind == 'dropped'")
            out = pd.DataFrame(ex.map(_loose, [r for r in rows if r.source_id in set(lum.source_id)]))
            out.to_csv(RESULTS / "explore_dropped_loose.csv", index=False)
            print(out.round(2).to_string(index=False))
        else:
            out = pd.DataFrame(ex.map(_fit, rows))
            out.to_csv(RESULTS / "explore_dropped_fits.csv", index=False)
            pd.set_option("display.width", 250, "display.max_columns", 40, "display.max_rows", 200)
            print(out.round(3).to_string(index=False))
            assert (out[out.source_id == BH3].D_F <= D9).all(), "BH3 must not lose its dark companion"


if __name__ == "__main__":
    main()

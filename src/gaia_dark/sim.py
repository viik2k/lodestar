"""EXPLORATORY (ROADMAP.md §4.2): Gaia scan-law forward model. Test plan written first, in EXPLORE_SIM.md.

Run: uv run python -m gaia_dark.sim
"""
import numpy as np
import pandas as pd

from gaia_dark.dr4 import BH3, NAMES, _q
from gaia_dark.m1 import BH1, BH2, DATA, RESULTS

# days since 2010.0 (JD 2455197.5), the scan-law table's clock
DR3_END, DR4_END, T_REF = 2704.4, 3671.0, 2457936.875 - 2455197.5  # DR4's t_periastron counts from J2017.5
AC_MAX, YR = 0.35, 365.25
SIM = DATA / "sim"


def transits(ra: float, dec: float, name: str) -> pd.DataFrame:
    """Predicted transits (t, psi, pf) of one position, from DR4's commanded scan law. Cached."""
    path = SIM / f"scan_{name}.csv"
    if not path.exists():
        w = 0.6 / np.cos(np.radians(dec))
        SIM.mkdir(parents=True, exist_ok=True)

        def one(k, lo, hi):
            return (f"SELECT {k} AS fov, jd_time, bjd_fov{k} AS bjd, ra_fov{k} AS ra, dec_fov{k} AS decl, "
                    f"scan_angle_fov{k} AS psi, parallax_factor_al_fov{k} AS pf FROM gaiadr4.commanded_scan_law WHERE "
                    f"ra_fov{k} BETWEEN {lo} AND {hi} AND dec_fov{k} BETWEEN {dec - .6} AND {dec + .6}")
        # ponytail: boxes that wrap RA 0 or touch a pole are refused, not handled; pick other positions
        assert 0 < ra - w and ra + w < 360 and abs(dec) < 85, (ra, dec)
        _q(" UNION ALL ".join(one(k, ra - w, ra + w) for k in (1, 2)), sync=False).to_csv(path, index=False)
    s = pd.read_csv(path).sort_values(["fov", "jd_time"]).reset_index(drop=True)
    x, y, p = (s.ra - ra) * np.cos(np.radians(dec)), s.decl - dec, np.radians(s.psi)
    s["al"], s["ac"] = x * np.sin(p) + y * np.cos(p), -x * np.cos(p) + y * np.sin(p)
    n = s.shift(-1)
    hit = (n.fov == s.fov) & (n.jd_time - s.jd_time < 15 / 86400) & (s.al * n.al <= 0) & (s.ac.abs() < AC_MAX)
    return pd.DataFrame(dict(t=s.bjd, psi=p, pf=s.pf))[hit].sort_values("t").reset_index(drop=True)


def orbit(t, P, e, a, inc, om, Om, tp):
    """Photocentre offset (dRA*, dDec) at times t (days, same clock as tp); angles in radians, a in mas."""
    M = 2 * np.pi * (np.asarray(t) - tp) / P
    E = M + e * np.sin(M)
    for _ in range(50):
        E = E - (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    X, Y = np.cos(E) - e, np.sqrt(1 - e * e) * np.sin(E)
    co, so, cO, sO, ci = np.cos(om), np.sin(om), np.cos(Om), np.sin(Om), np.cos(inc)
    A, B = co * cO - so * sO * ci, co * sO + so * cO * ci
    F, G = -so * cO - co * sO * ci, -so * sO + co * cO * ci
    return a * (B * X + G * Y), a * (A * X + F * Y)


def design(tr: pd.DataFrame) -> np.ndarray:
    s, c, t = np.sin(tr.psi), np.cos(tr.psi), (tr.t - T_REF) / YR
    return np.column_stack([s, c, tr.pf, t * s, t * c])  # dRA*, dDec, parallax, pmRA*, pmDec


def fit5(tr: pd.DataFrame, al: np.ndarray, end: float) -> tuple[np.ndarray, float]:
    """Single-star fit to transits before `end`: (5 parameters, rms residual in mas)."""
    m = (tr.t < end).values
    X = design(tr)[m]
    p, *_ = np.linalg.lstsq(X, al[m], rcond=None)
    return p, float(np.sqrt(((al[m] - X @ p) ** 2).sum() / (m.sum() - 5)))


def predict(tr: pd.DataFrame, el: dict) -> dict:
    dx, dy = orbit(tr.t, **el)
    al = (dx * np.sin(tr.psi) + dy * np.cos(tr.psi)).values
    (p3, r3), (p4, r4) = fit5(tr, al, DR3_END), fit5(tr, al, DR4_END)
    return dict(dpmra=p4[3] - p3[3], dpmdec=p4[4] - p3[4], dplx=p4[2] - p3[2], rms3=r3, rms4=r4)


def elements(r) -> dict:
    d = np.radians
    return dict(P=r.period, e=r.eccentricity, a=r.semi_major_axis, inc=d(r.inclination), om=d(r.arg_periastron),
                Om=d(r.pos_ascending_node), tp=T_REF + r.t_periastron)


def main() -> None:
    rng = np.random.default_rng(3)
    # closed-form self-check: linear motion comes back exactly, whatever the scan law
    fake = pd.DataFrame(dict(t=np.linspace(1700, 3600, 60), psi=rng.uniform(0, 6.28, 60), pf=rng.uniform(-.7, .7, 60)))
    truth = np.array([1.0, -2.0, 3.0, 4.0, -5.0])
    assert np.allclose(fit5(fake, design(fake) @ truth, DR4_END)[0], truth)

    s3 = pd.read_csv(SIM / "src3.csv").set_index("source_id")
    s4 = pd.read_csv(SIM / "src4.csv").set_index("source_id")
    o = pd.read_csv(RESULTS / "dr4_nss_raw.csv").dropna(subset=["semi_major_axis"])
    rows = []
    for sid, tag in ((BH1, "bh1"), (BH2, "bh2"), (BH3, "bh3")):
        tr = transits(s4.ra[sid], s4.dec[sid], tag)
        el = elements(o[o.source_id == sid].iloc[0])
        obs = np.array([s4.pmra[sid] - s3.pmra[sid], s4.pmdec[sid] - s3.pmdec[sid]])
        p = predict(tr, el)
        miss = np.hypot(p["dpmra"] - obs[0], p["dpmdec"] - obs[1]) / np.hypot(*obs)
        rows.append(dict(name=NAMES[sid], n3=(tr.t < DR3_END).sum(), n3_obs=s3.astrometric_matched_transits[sid],
                         n4=len(tr), n4_obs=s4.matched_transits[sid], dpmra=p["dpmra"], dpmra_obs=obs[0],
                         dpmdec=p["dpmdec"], dpmdec_obs=obs[1], miss=miss, dplx=p["dplx"],
                         dplx_obs=s4.parallax[sid] - s3.parallax[sid], rms4=p["rms4"],
                         noise4_obs=s4.astrometric_excess_noise[sid], rms3=p["rms3"], pm_pass=miss < 0.3,
                         noise_pass=abs(p["rms4"] / s4.astrometric_excess_noise[sid] - 1) < 0.3))
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "explore_sim_bh.csv", index=False)
    print(out.T.to_string())
    luck = 0
    for _ in range(1000):  # control: BH3's tr, el, obs from the last loop pass
        q = predict(tr, el | dict(tp=rng.uniform(0, el["P"]), Om=rng.uniform(0, 2 * np.pi)))
        luck += np.hypot(q["dpmra"] - obs[0], q["dpmdec"] - obs[1]) < 0.3 * np.hypot(*obs)
    print(f"control: {luck}/1000 random phase+node orbits pass BH3's line by luck")


if __name__ == "__main__":
    main()

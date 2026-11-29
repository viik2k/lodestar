"""Milestone 2: pre-registered triage of DR3 astrometric orbits (see M2_PLAN.md).

Run: uv run python -m gaia_dark.m2
No source-ID logic: BH1/BH2 ids are used only to report where they land.
"""

import numpy as np
import pandas as pd
from astroquery.utils.tap.core import TapPlus
from astroquery.vizier import Vizier

from gaia_dark.m1 import BH1, BH2, DATA, RESULTS, VIZIER_SERVER, compute, load_orbits, photocentre_a0

RIDGE = DATA / "gcns_50pc_cmd.csv"

TAP = "https://gaia.ari.uni-heidelberg.de/tap"  # CDS down; ARI mirror has gaiadr3.*
T_BASE = 1038.0  # DR3 baseline, d
# Holl+2023b Eq. 3: 365.25/P = 5.8 m + n
SCAN_FREQ = np.array([(5.8 * m + n) / 365.25 for m in range(5) for n in range(-3, 6) if 5.8 * m + n > 0])
KEEP_TYPES = {"Orbital", "AstroSpectroSB1", "OrbitalAlternativeValidated",
              "OrbitalTargetedSearchValidated"}
F_FETCH, M2_CUT, N_MC = 0.5, 3.0, 20000
# corr_vec parameter positions (verified in M2 freeze log); P not verified -> uncorrelated.
CORR_POS = {"parallax": 2, "A": 5, "B": 6, "F": 7, "G": 8}
REFUTED_M1_RANKS = [18, 19, 27, 29, 31, 34, 42]


def _tap(query: str, sync: bool = False, url: str = TAP) -> pd.DataFrame:
    tap = TapPlus(url=url, verbose=False)
    res = (tap.launch_job(query) if sync else tap.launch_job_async(query)).get_results()
    if "corr_vec" in res.colnames:
        cv = np.ma.filled(np.asarray(res["corr_vec"], dtype=float), np.nan)
        res.remove_column("corr_vec")
        out = res.to_pandas()
        out["corr_vec"] = [" ".join(f"{x:.9g}" for x in row[np.isfinite(row)]) for row in cv]
        return out
    return res.to_pandas()


def fetch_inputs(ids, name="gaiadr3_m2_inputs.csv") -> pd.DataFrame:
    """gaia_source + FLAME mass + NSS corr_vec for the given ids, cached to data/."""
    path = DATA / name
    if not path.exists():
        idl = ",".join(map(str, ids))
        # ponytail: separate sync queries; the async JOIN stalled on ARI (pre-DR4 load)
        gs = _tap("SELECT source_id, phot_g_mean_mag, bp_rp, parallax AS parallax_5p, "
                  "parallax_error AS parallax_error_5p, ruwe, ipd_frac_multi_peak, duplicated_source, "
                  "rv_amplitude_robust, rv_nb_transits, logg_gspphot, ag_gspphot "
                  f"FROM gaiadr3.gaia_source WHERE source_id IN ({idl})", sync=True)
        ap = _tap("SELECT source_id, mass_flame FROM gaiadr3.astrophysical_parameters "
                  f"WHERE source_id IN ({idl})", sync=True)
        nss = _tap("SELECT source_id, nss_solution_type AS solution_type, bit_index, corr_vec "
                   f"FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({idl})", sync=True)
        assert len(gs) == len(ids), "gaia_source rows missing"
        nss.merge(gs.merge(ap, on="source_id", how="left"), on="source_id", how="left").to_csv(path, index=False)
    return pd.read_csv(path)


def ms_ridge():
    """Main-sequence ridge from the 50-pc sample: median M_G per 0.1-mag bp_rp bin (n >= 20).

    Sample: Gaia Catalogue of Nearby Stars (J/A+A/649/A6, EDR3 astrometry and photometry, which DR3
    reuses), plx > 20 and plx/err > 20. The ARI gaia_source full scan never finished (comms/log.md).
    """
    if not RIDGE.exists():
        v = Vizier(columns=["Plx", "e_Plx", "Gmag", "BPmag", "RPmag"], column_filters={"Plx": ">20"},
                   row_limit=-1, vizier_server=VIZIER_SERVER, timeout=900)
        t = v.get_catalogs("J/A+A/649/A6/table1c")[0].to_pandas().dropna()
        t = t[t.Plx / t.e_Plx > 20]
        pd.DataFrame({"bp_rp": t.BPmag - t.RPmag, "mg": t.Gmag + 5 * np.log10(t.Plx) - 10}
                     ).to_csv(RIDGE, index=False)
    s = pd.read_csv(RIDGE)
    s = s[s.mg < 4 * s.bp_rp + 6]  # drop white dwarfs
    g = s.groupby((s.bp_rp / 0.1).round() * 0.1).mg.agg(["median", "size"])
    g = g[g["size"] >= 20]
    return g.index.to_numpy(), g["median"].to_numpy()


def corr_matrix(vec: str) -> np.ndarray:
    """Column-major upper triangle -> full correlation matrix."""
    v = np.array(vec.split(), dtype=float)
    n = int(round((1 + np.sqrt(1 + 8 * len(v))) / 2))
    C = np.eye(n)
    k = 0
    for j in range(1, n):
        for i in range(j):
            C[i, j] = C[j, i] = v[k]
            k += 1
    return C


def a0_grad(r) -> np.ndarray:
    """d a0 / d(A, B, F, G), in sigma units (forward difference)."""
    x = np.array([r.A, r.B, r.F, r.G])
    s = np.array([r.e_ATI, r.e_BTI, r.e_FTI, r.e_GTI])
    h = 1e-6
    return np.array([(photocentre_a0(*(x + h * e)) - photocentre_a0(*x)) / h for e in np.eye(4)]) * s


def f_lower(row, rng) -> float:
    """v2.1: 2.275th percentile of f over MVN draws of (plx, a0, P), a0 with linearised error.

    v2 drew (plx, A, B, F, G) and inflated a0 for near-rank-1 Thiele-Innes blocks (M2_PLAN.md v2.1).
    """
    C = corr_matrix(row.corr_vec) if isinstance(row.corr_vec, str) and row.corr_vec else np.eye(1)
    sa0, rho = row.e_amaj, np.nan_to_num(getattr(row, "rho_plx_a0", 0.0))  # DR4 Campbell rows carry rho_*
    if len(C) == (15 if row.solution_type == "AstroSpectroSB1" else 12):  # positions verified only here
        idx = [CORR_POS[k] for k in "ABFG"]
        g = a0_grad(row)
        sa0 = np.sqrt(g @ C[np.ix_(idx, idx)] @ g)
        rho = C[CORR_POS["parallax"], idx] @ g / sa0
    sig = np.array([row.parallax_error, sa0, row.e_Per])
    R = np.eye(3)
    R[0, 1] = R[1, 0] = rho
    R[0, 2] = R[2, 0] = np.nan_to_num(getattr(row, "rho_plx_P", 0.0))
    R[1, 2] = R[2, 1] = np.nan_to_num(getattr(row, "rho_a0_P", 0.0))
    plx, a0, P = rng.multivariate_normal([row.parallax, row.a0_mas, row.period_d],
                                         R * np.outer(sig, sig), N_MC).T
    with np.errstate(divide="ignore", invalid="ignore"):
        f = np.where(plx > 0, (a0.clip(0) / plx) ** 3 / (P / 365.25) ** 2, np.inf)
    return float(np.percentile(f, 2.275))


def m2_min(f, m1):
    """Positive root of M2^3 = f (m1 + M2)^2 (one sign change -> exactly one)."""
    out = []
    for fi, mi in zip(np.atleast_1d(f), np.atleast_1d(m1)):
        r = np.roots([1.0, -fi, -2 * fi * mi, -fi * mi**2])
        out.append(r[(np.abs(r.imag) < 1e-9) & (r.real > 0)].real.max())
    return np.array(out)


def cos_incl(A, B, F, G, a0):
    return (A * G - B * F) / a0**2  # AG - BF = a^2 cos i


def p_low(P, e, n, ratio, N=N_MC, seed=1, T=T_BASE):
    """P(range/2K <= ratio) for a real orbit: n epochs uniform over T, random w and t_p, no noise."""
    rng = np.random.default_rng(seed)
    t = rng.uniform(0, T, (N, n))
    w, tp = rng.uniform(0, 2 * np.pi, (N, 1)), rng.uniform(0, P, (N, 1))
    M = 2 * np.pi * (((t - tp) / P) % 1.0)
    E = M.copy() if e < 0.8 else np.full_like(M, np.pi)
    for _ in range(50):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    v = np.cos(nu + w) + e * np.cos(w)
    return float(np.mean((v.max(1) - v.min(1)) / 2 <= ratio))


def a0_err_rel(r) -> float:
    """|sigma(a0) from the corr_vec A..G block / e_amaj - 1|: checks the assumed positions."""
    C = corr_matrix(r.corr_vec)
    idx = [CORR_POS[k] for k in "ABFG"]
    g = a0_grad(r)
    return abs(np.sqrt(g @ C[np.ix_(idx, idx)] @ g) / r.e_amaj - 1)


def triage(df: pd.DataFrame, inp: pd.DataFrame, f_fetch=F_FETCH, m2_cut=M2_CUT, T=T_BASE,
           keep=KEEP_TYPES, c1_ratio=np.inf) -> pd.DataFrame:
    """T (baseline, d), keep (A1 types) and c1_ratio (C1 fails only below it) are parameters only so
    DR4_PLAN.md Arm B can pass DR4's; the defaults are v2.2."""
    d = df.copy()
    P = d.period_d
    d["fail"] = ""
    d.loc[~d.solution_type.isin(keep), "fail"] = "A1"
    a2 = ((d.Signi > np.maximum(5, 158 / np.sqrt(P))) & (d.goodness < 25)
          & (d.parallax_over_error > 20000 / P) & (d.e_ecc < 0.079 * np.log(P) - 0.244))
    d.loc[(d.fail == "") & ~a2, "fail"] = "A2"

    d = d.merge(inp, on=["source_id", "solution_type"], how="left")
    big = (d.f_Msun > f_fetch) & (d.fail == "")  # only these can pass B1 (M2_PLAN.md)
    for t in ["Orbital", "AstroSpectroSB1"] if d.corr_vec.notna().any() else []:  # M2_PLAN.md B1; DR4: none
        m = big & (d.solution_type == t) & d.corr_vec.notna()
        rel = np.median([a0_err_rel(r) for r in d[m].itertuples()]) if m.any() else np.nan
        print(f"corr_vec check {t}: n={m.sum()} median |sigma/e_amaj - 1| = {rel:.1e}")
        if t == "AstroSpectroSB1" and not rel < 1e-3:
            d.loc[d.solution_type == t, "corr_vec"] = np.nan
            print("  -> AstroSpectroSB1 rows use no correlations")
    rng = np.random.default_rng(2)
    d.loc[big, "f_lo"] = [f_lower(r, rng) for r in d[big].itertuples()]

    d["M_G"] = d.phot_g_mean_mag + 5 * np.log10(d.parallax) - 10  # NSS parallax, no A_G
    if RIDGE.exists():
        x, mg = ms_ridge()
        on_ms = ((d.bp_rp >= x.min() - 0.05) & (d.bp_rp <= x.max() + 0.05)
                 & (d.M_G >= np.interp(d.bp_rp, x, mg) - 0.75) & ~(d.logg_gspphot < 3.5))
    else:  # declared fallback (M2_PLAN.md Inputs): ridge fetch failed -> M1_lo = 0
        print("FALLBACK USED: no 50-pc ridge, M1_lo = 0 for all rows")
        on_ms = pd.Series(False, index=d.index)
    d["on_ms"] = on_ms
    # v2.2 x0.75: unscaled, M1_lo/M1_pub reached 1.33 on S3 (NOTES.md); 0.75 * 1.33 < 1
    d["m1_lo"] = np.where(on_ms, 0.75 * (10 ** (-0.4 * (d.M_G - 4.67)) / 2) ** 0.25, 0.0)
    d.loc[big, "m2_min"] = m2_min(d.f_lo[big], d.m1_lo[big])
    d.loc[(d.fail == "") & ~(d.m2_min > m2_cut), "fail"] = "B1"
    d.loc[big, "m2_central"] = m2_min(d.f_Msun[big], d.m1_lo[big])
    flame = big & d.mass_flame.notna()
    d.loc[flame, "m2_flame"] = m2_min(d.f_Msun[flame], d.mass_flame[flame])

    sin_i = np.sqrt(1 - cos_incl(d.A, d.B, d.F, d.G, d.a0_mas).clip(-1, 1) ** 2)
    d["two_K_pred"] = 2 * 2 * np.pi * 4.7405 * d.a0_AU * sin_i / (d.period_yr * np.sqrt(1 - d.ecc**2))
    d["rv_ratio"] = d.rv_amplitude_robust / d.two_K_pred
    testable = d.rv_amplitude_robust.notna() & (d.rv_nb_transits >= 2)
    run = testable & (d.fail == "")
    d.loc[run, "p_low"] = [p_low(r.period_d, r.ecc, int(r.rv_nb_transits), r.rv_ratio, T=T)
                           for r in d[run].itertuples()]
    d.loc[run & (d.p_low < 0.01) & ~(d.rv_ratio >= c1_ratio), "fail"] = "C1"

    nu = 1 / P.to_numpy()[:, None]
    pair_MG = 4.67 - 2.5 * np.log10(2 * (d.f_lo / 2) ** 4)
    flags = {
        "F1_scanlaw": (np.abs(nu - SCAN_FREQ) < 1 / (4 * T)).any(axis=1),
        "F2_P>T": P > T,
        "F3_plx_mismatch": (d.parallax - d.parallax_5p).abs()
        > 3 * np.hypot(d.parallax_error, d.parallax_error_5p),
        "F4_giant": d.logg_gspphot < 3.5,
        "F5_blend": (d.ipd_frac_multi_peak > 2) | (d.duplicated_source == True),  # noqa: E712
        "F6_gof": d.goodness > 3,
        "F7_lum_not_excl": (d.M_G - d.ag_gspphot.fillna(0)) < pair_MG,
        "F8_rv_untested": ~testable,
    }
    F = pd.DataFrame({k: np.asarray(v, dtype=bool) for k, v in flags.items()}, index=d.index)
    d["flags"] = [";".join(F.columns[r]) for r in F.to_numpy()]
    d["no_AG"] = d.ag_gspphot.isna()
    d["tier"] = np.where(d.fail != "", "fail", np.where(d.flags == "", "A", "B"))
    return d


def main() -> None:
    raw = compute(load_orbits())
    df = raw[(raw.parallax > 0) & (raw.parallax_over_error > 5)]
    df = df.sort_values("f_Msun", ascending=False).reset_index(drop=True)
    df.insert(0, "m1_rank", df.index + 1)
    inp = fetch_inputs(df.source_id[df.f_Msun > F_FETCH].unique())
    ms_ridge()  # fetch now so a failed download stops the run instead of silently using the fallback
    d = triage(df, inp)

    n = len(d)
    for stage in ["A1", "A2", "B1", "C1"]:
        k = (d.fail == stage).sum()
        n -= k
        print(f"fail {stage}: {k:6d}  remaining {n}")
    print(d.tier.value_counts().to_string())

    cols = ["m1_rank", "source_id", "solution_type", "tier", "fail", "flags", "f_Msun", "f_lo",
            "on_ms", "m1_lo", "m2_min", "m2_central", "m2_flame", "period_d", "ecc", "a0_mas",
            "parallax", "parallax_5p", "M_G", "bp_rp", "logg_gspphot", "ag_gspphot", "no_AG", "ruwe",
            "goodness", "rv_amplitude_robust", "rv_nb_transits", "two_K_pred", "rv_ratio", "p_low",
            "RA_ICRS", "DE_ICRS"]
    RESULTS.mkdir(exist_ok=True)
    d[d.f_lo.notna()][cols].to_csv(RESULTS / "m2_triage.csv", index=False)
    cand = d[d.tier != "fail"][cols]
    cand.to_csv(RESULTS / "m2_candidates.csv", index=False)
    print(cand[["m1_rank", "source_id", "tier", "flags", "f_Msun", "f_lo", "m2_min"]].to_string(index=False))

    print("\nS1/S2 (reporting only):")
    rep = d[d.source_id.isin([BH1, BH2]) | d.m1_rank.isin(REFUTED_M1_RANKS)]
    print(rep[["m1_rank", "source_id", "solution_type", "tier", "fail", "flags", "f_lo", "m1_lo",
               "m2_min", "rv_ratio", "p_low"]].to_string(index=False))
    s3(raw[(raw.parallax > 0) & (raw.parallax_over_error > 5)])


def s3(raw: pd.DataFrame) -> None:
    """S3: El-Badry+2024b NS candidates (held out). A2 on ASB1, C1 on testable, M2_min vs published."""
    pub = pd.read_csv(RESULTS / "s3_elbadry2024b_table1.csv")
    rows = raw[raw.source_id.isin(pub.source_id)].copy()
    rows.insert(0, "m1_rank", np.nan)
    inp = fetch_inputs(pub.source_id.unique(), "gaiadr3_s3_inputs.csv")
    d = triage(rows, inp, f_fetch=0.0, m2_cut=0.0)  # no B1: NS-mass by selection (M2_PLAN.md S3)
    d = d.merge(pub[["source_id", "name", "M2_pub", "M2_pub_err"]], on="source_id")
    d["bound_violated"] = d.m2_min > d.M2_pub
    cols = ["name", "solution_type", "fail", "f_Msun", "f_lo", "on_ms", "m1_lo", "m2_min", "M2_pub",
            "bound_violated", "rv_nb_transits", "rv_ratio", "p_low"]
    d[cols + ["source_id", "flags"]].to_csv(RESULTS / "m2_s3.csv", index=False)
    print("\nS3 (El-Badry+2024b):")
    print(d[cols].to_string(index=False))
    for label, sub in [("with NS1", d), ("without NS1", d[d.source_id != 6328149636482597888])]:
        asb = sub[sub.solution_type == "AstroSpectroSB1"]
        tested = sub[sub.p_low.notna()]
        print(f"{label}: S3a A2 pass {(asb.fail != 'A2').sum()}/{len(asb)} ASB1;"
              f" C1 pass {(tested.p_low >= 0.01).sum()}/{len(tested)} testable (of {len(sub)});"
              f" S3b M2_min > M2_pub in {int(sub.bound_violated.sum())}/{sub.m2_min.notna().sum()}")


def _selfcheck() -> None:
    f = 9.62**3 / (0.93 + 9.62) ** 2  # BH1 dynamical masses -> root must return M2
    assert np.isclose(m2_min(f, 0.93)[0], 9.62)
    assert np.isclose(m2_min(4.0, 0.0)[0], 4.0)  # M1 = 0 -> M2 = f
    a, w, W, i = 2.5, 0.7, 1.9, 1.1
    A = a * (np.cos(w) * np.cos(W) - np.sin(w) * np.sin(W) * np.cos(i))
    B = a * (np.cos(w) * np.sin(W) + np.sin(w) * np.cos(W) * np.cos(i))
    F = -a * (np.sin(w) * np.cos(W) + np.cos(w) * np.sin(W) * np.cos(i))
    G = -a * (np.sin(w) * np.sin(W) - np.cos(w) * np.cos(W) * np.cos(i))
    assert np.isclose(cos_incl(A, B, F, G, a), np.cos(i))
    C = corr_matrix("0.1 0.2 0.3")  # 3 params: (0,1) (0,2) (1,2)
    assert C[0, 1] == 0.1 and C[0, 2] == 0.2 and C[1, 2] == 0.3 and C[2, 1] == 0.3
    assert abs(p_low(500, 0.0, 5, 0.5) - 0.09) < 0.02  # referee table: P<=T, e=0, n=5 -> 9%
    assert p_low(500, 0.0, 30, 0.5) < 0.005  # referee table: n=30 -> 0
    assert np.isclose(1 / SCAN_FREQ, 182.625).any() and np.isclose(1 / SCAN_FREQ, 62.97, atol=0.01).any()
    # v2.1 f_lo: a degenerate fit (A..G ~ 0, e_amaj small) must not get more mass than its central f.
    from types import SimpleNamespace
    r = SimpleNamespace(A=0.8, B=0.1, F=0.1, G=0.7, e_ATI=5.0, e_BTI=5.0, e_FTI=5.0, e_GTI=5.0,
                        e_amaj=0.05, parallax=2.0, parallax_error=0.02, period_d=900.0, e_Per=5.0,
                        corr_vec="", solution_type="Orbital")
    r.a0_mas = photocentre_a0(r.A, r.B, r.F, r.G)
    f = (r.a0_mas / r.parallax) ** 3 / (r.period_d / 365.25) ** 2
    assert f_lower(r, np.random.default_rng(0)) < f


if __name__ == "__main__":
    _selfcheck()
    main()

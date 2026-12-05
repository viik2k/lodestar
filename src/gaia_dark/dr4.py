"""DR4 test of the M2 v2.2 shortlist, as set out in DR4_PLAN.md (sha256 in comms/log.md once frozen).

Arm A: verdicts for Gaia BH1, BH2, BH3 and rank 19.  Arm B: the frozen v2.2 triage over every DR4 orbit.
Release day:       uv run python -m gaia_dark.dr4
Rehearsal on DR3:  uv run python -m gaia_dark.dr4 dr3   (DR3 rows reshaped into DR4's Campbell layout)
Schema check:      uv run python -m gaia_dark.dr4 preflight   (release day, after the freeze; see RELEASE_DAY.md)

Table and column names are from ESA's DR4 draft data model (20 May 2026). A missing column stops the run.
"""
import os
import sys

import numpy as np
import pandas as pd
from astroquery.utils.tap.core import TapPlus

from gaia_dark.m1 import BH1, BH2, DATA, RESULTS, compute, load_orbits, photocentre_a0
from gaia_dark.m2 import (CORR_POS, F_FETCH, KEEP_TYPES, M2_CUT, T_BASE, TAP, corr_matrix, cos_incl, f_lower,
                          p_low, triage)

BH3 = 4318465066420528000
RANK19 = 4467000291193143808
NAMES = {BH1: "Gaia BH1", BH2: "Gaia BH2", RANK19: "rank 19", BH3: "Gaia BH3"}
BH2_P_SPEC = 1277.0  # d, El-Badry+2023b (DR4_PLAN.md predictions)
T_DR4 = 2005.0  # d, 25 Jul 2014 - 20 Jan 2020 (66 months)
F_IMPLAUSIBLE = 33.0  # Msun, above Gaia BH3 (32.7), the heaviest known Milky Way binary BH; M2 >= f
# DR4_TAP env var: a mirror serving gaiadr4 if ESA is overloaded on release day (logged; RELEASE_DAY.md)
DR4_TAP, S4 = os.environ.get("DR4_TAP", "https://gea.esac.esa.int/tap-server/tap"), "gaiadr4"
KEEP4 = {"Orbital", "AstroSpectroSB1"}  # DR4's Campbell astrometric types; OrbitalPoorlyConstrained = no orbit
# Parameter positions in nss_two_body_orbit.correlations (data model Sect. 10.8, bit_index tables)
POS = {"Orbital": dict(plx=2, a0=5, w=6, W=7, i=8, e=9, P=10, Tp=11),
       "AstroSpectroSB1": dict(plx=2, a0=5, w=6, W=7, i=8, K=9, e=11, P=12, Tp=13)}
RHO = ["rho_plx_a0", "rho_plx_P", "rho_a0_P"]
OUTLIER = {1, 4, 5, 6, 9, 11, 13, 15}  # outlier_status with an RV outlier (17.2); rv_amplitude_robust excludes these
Z_RV, RATIO_RV, N_EPOCH_MIN, CHI2_MAX = 3.0, 0.5, 6, 3.0  # RV-curve check (DR4_PLAN.md criterion 5)
KMS, AU_KM, DAY_S = 4.740470, 1.495978707e8, 86400.0  # km/s per AU/yr; km per AU; s per day

NSS = ["source_id", "solution_type", "parallax", "parallax_error", "period", "period_error", "eccentricity",
       "eccentricity_error", "semi_major_axis", "semi_major_axis_error", "inclination", "inclination_error",
       "arg_periastron", "pos_ascending_node", "t_periastron", "semi_amplitude_primary",
       "semi_amplitude_primary_error", "significance", "gof", "correlations"]
# m2 input name <- DR4 column. RUWE and parallax_5p are the single-star AGIS fit (gaia_source.ruwe is null
# for NSS-origin astrometry). rv_nb_transits is m2's name for the robust amplitude's transit count.
SRC = {"ref_epoch": "g.ref_epoch", "parallax_5p": "a.parallax", "parallax_error_5p": "a.parallax_error",
       "ruwe": "a.ruwe", "ipd_frac_multi_peak": "a.ipd_frac_multi_peak", "duplicated_source": "a.duplicated_source",
       "phot_g_mean_mag": "p.phot_g_mean_mag", "bp_rp": "p.bp_rp", "rv_amplitude_robust": "r.rv_amplitude_robust",
       "rv_nb_transits": "r.rv_nb_stat_transits_robust", "grvs": "r.external_apparent_grvs",
       "logg_gspphot": "x.logg_gspphot", "ag_gspphot": "x.ag_gspphot"}
JOINS = (f"JOIN {S4}.gaia_source AS g ON g.source_id = a.source_id "
         f"LEFT JOIN {S4}.all_source_photometry AS p ON p.source_id = a.source_id "
         f"LEFT JOIN {S4}.all_source_rvs AS r ON r.source_id = a.source_id "
         f"LEFT JOIN {S4}.ap_xp AS x ON x.source_id = a.source_id")
SEL = ", ".join(f"{v} AS {k}" for k, v in SRC.items())


def _ids(ids) -> str:
    return ",".join(map(str, ids)) or "-1"


def _q(sql: str, url: str = DR4_TAP, sync: bool = True) -> pd.DataFrame:
    """TAP query; the correlations array becomes a space-separated string, NaN kept (positions matter)."""
    tap = TapPlus(url=url, verbose=False)
    res = (tap.launch_job(sql) if sync else tap.launch_job_async(sql)).get_results()
    vec = None
    if "correlations" in res.colnames:
        vec = [" ".join(f"{x:.9g}" for x in np.ma.filled(np.ma.asarray(v, dtype=float), np.nan).ravel())
               for v in res["correlations"]]
        res.remove_column("correlations")
    out = res.to_pandas()
    out.columns = out.columns.str.lower()  # DEVIATION 2026-12-05: ESA's VOTable names the id SOURCE_ID
    if vec is not None:
        out["correlations"] = vec
    return out


def corr_vec_of(M: int, pairs: dict) -> str:
    """Inverse of m2.corr_matrix: {(i, j): rho} -> column-major upper triangle of an M x M matrix."""
    C = np.eye(M)
    for (i, j), v in pairs.items():
        C[i, j] = C[j, i] = v
    return " ".join(f"{C[i, j]:.9g}" for j in range(1, M) for i in range(j))


def corr_full(t: str, vec):
    """Full M x M correlation matrix of a type-t vector, or None if it is missing or the wrong size."""
    M = max(POS[t].values()) + 1
    v = vec.split() if isinstance(vec, str) else []
    n = M * (M - 1) // 2
    if len(v) > n and np.isnan(np.array(v[n:], float)).all():
        v = v[:n]  # TAP pads the array with trailing NaN to a fixed 231 (seen on ARI DR3)
    C = corr_matrix(" ".join(v)) if v else None
    return C if C is not None and len(C) == M else None


def corr_sub(t: str, vec, keys) -> np.ndarray:
    """Correlation submatrix for the named parameters; identity if the vector is missing or the wrong size."""
    C = corr_full(t, vec)
    if C is None:
        return np.eye(len(keys))
    idx = [POS[t][k] for k in keys]
    return np.nan_to_num(C[np.ix_(idx, idx)])  # NaN = parameter not fitted -> uncorrelated


def thiele_innes(a, w, W, i):
    """Campbell -> Thiele-Innes (angles in rad), the formulas in m2._selfcheck."""
    cw, sw, cW, sW, ci = np.cos(w), np.sin(w), np.cos(W), np.sin(W), np.cos(i)
    return (a * (cw * cW - sw * sW * ci), a * (cw * sW + sw * cW * ci),
            -a * (sw * cW + cw * sW * ci), -a * (sw * sW - cw * cW * ci))


def to_m2(n: pd.DataFrame) -> pd.DataFrame:
    """DR4 Campbell rows -> gaia_dark.m2 names. A..G are rebuilt only for m2's sin i (cos_incl)."""
    d = n.rename(columns={"period": "period_d", "period_error": "e_Per", "eccentricity": "ecc",
                          "eccentricity_error": "e_ecc", "semi_major_axis": "a0_mas",
                          "semi_major_axis_error": "e_amaj", "significance": "Signi", "gof": "goodness"})
    d["ecc"] = d.ecc.fillna(0.0)  # null = circular (data model 10.8); e_ecc stays null, as for v2.2's DR3 rows
    d["parallax_over_error"] = d.parallax / d.parallax_error
    d["a0_AU"] = d.a0_mas / d.parallax
    d["period_yr"] = d.period_d / 365.25
    d["f_Msun"] = d.a0_AU**3 / d.period_yr**2
    ang = (np.radians(d[c]) for c in ("arg_periastron", "pos_ascending_node", "inclination"))
    d["A"], d["B"], d["F"], d["G"] = thiele_innes(d.a0_mas, *ang)
    R = [corr_sub(t, v, ("plx", "a0", "P")) for t, v in zip(d.solution_type, d.correlations)]
    bad = sum(isinstance(v, str) and bool(v.strip()) and corr_full(t, v) is None
              for t, v in zip(d.solution_type, d.correlations))
    if bad:  # never silent (referee): these rows get f_lo without correlations
        print(f"DEVIATION: {bad} of {len(d)} orbit rows have a correlations vector of unexpected size; "
              "their f_lo uses no correlations")
    for k, (a, b) in zip(RHO, [(0, 1), (0, 2), (1, 2)]):
        d[k] = [r[a, b] for r in R]
    d["corr_vec"] = np.nan  # m2's Thiele-Innes corr_vec path must never see a Campbell vector (both M = 12)
    d["mass_flame"] = np.nan  # FLAME masses are in ap_rvs only; not fetched (m2_flame is reported, not used)
    return d


def _grad(fn, x, h=1e-6):
    return np.array([(fn(*(x + h * e)) - fn(*x)) / h for e in np.eye(len(x))])


def dr3_as_dr4(d: pd.DataFrame) -> pd.DataFrame:
    """Thiele-Innes rows (m2 names) -> DR4's Campbell layout. The DR3 rehearsal uses it, and release day
    does too if DR4 ships Thiele-Innes for Orbital/AstroSpectroSB1 (then no corr block: diagonal errors).

    sigma(a0), sigma(i) and rho(plx, a0) are linearised from the corr_vec A..G block as in v2.2 (M2_PLAN.md
    v2.1); without a usable block sigma(a0) = e_amaj (or diagonal). P stays uncorrelated (DR3 position
    unverified). DR3 C, H are in AU (a1 sin i), giving K1 for AstroSpectroSB1.
    """
    inc = lambda *x: np.degrees(np.arccos(np.clip(cos_incl(*x, photocentre_a0(*x)), -1, 1)))  # noqa: E731
    rows = []
    for r in d.itertuples():
        x = np.array([r.A, r.B, r.F, r.G])
        s = np.array([r.e_ATI, r.e_BTI, r.e_FTI, r.e_GTI])
        ga, gi = _grad(photocentre_a0, x) * s, _grad(inc, x) * s
        C = corr_matrix(r.corr_vec) if isinstance(r.corr_vec, str) and r.corr_vec else np.eye(1)
        rho = 0.0
        if len(C) == (15 if r.solution_type == "AstroSpectroSB1" else 12):
            Cb = C[np.ix_(*[[CORR_POS[k] for k in "ABFG"]] * 2)]
            sa0, si = np.sqrt(ga @ Cb @ ga), np.sqrt(gi @ Cb @ gi)
            rho = C[CORR_POS["parallax"], [CORR_POS[k] for k in "ABFG"]] @ ga / sa0
        else:
            e_amaj = getattr(r, "e_amaj", np.nan)
            sa0, si = (e_amaj if pd.notna(e_amaj) else np.sqrt(ga @ ga)), np.sqrt(gi @ gi)
        wp, wm = np.arctan2(r.B - r.F, r.A + r.G), np.arctan2(-r.B - r.F, r.A - r.G)  # w + W, w - W
        cC, eC, cH, eH = (getattr(r, k, np.nan) for k in ("c_thiele_innes", "c_thiele_innes_error",
                                                          "h_thiele_innes", "h_thiele_innes_error"))
        ch = np.hypot(cC, cH)
        K1 = 2 * np.pi * ch * AU_KM / (r.period_d * DAY_S * np.sqrt(1 - r.ecc**2))
        rows.append(dict(
            source_id=r.source_id, solution_type=r.solution_type, parallax=r.parallax,
            parallax_error=r.parallax_error, period=r.period_d, period_error=r.e_Per, eccentricity=r.ecc,
            eccentricity_error=r.e_ecc, semi_major_axis=photocentre_a0(*x), semi_major_axis_error=sa0,
            inclination=inc(*x), inclination_error=si, arg_periastron=np.degrees((wp + wm) / 2),
            pos_ascending_node=np.degrees((wp - wm) / 2), t_periastron=np.nan, semi_amplitude_primary=K1,
            semi_amplitude_primary_error=K1 * np.hypot(cC * eC, cH * eH) / ch**2,  # C, H only
            significance=r.Signi, gof=r.goodness,
            correlations=corr_vec_of(max(POS[r.solution_type].values()) + 1, {(2, 5): rho}),
            **{k: getattr(r, k, np.nan) for k in SRC}))
    return pd.DataFrame(rows, columns=NSS + list(SRC))


def rv_shape(t, P, e, w, tp):
    """cos(nu + w) + e cos w: the primary's RV curve per unit K (t, P, tp in d; w in rad)."""
    M = 2 * np.pi * (((t - tp) / P) % 1.0)
    E = M.copy() if e < 0.8 else np.full_like(M, np.pi)
    for _ in range(50):
        E -= (E - e * np.sin(E) - M) / (1 - e * np.cos(E))
    nu = 2 * np.arctan2(np.sqrt(1 + e) * np.sin(E / 2), np.sqrt(1 - e) * np.cos(E / 2))
    return np.cos(nu + w) + e * np.cos(w)


def fit_k(ep: pd.DataFrame, o, ref_epoch: float):
    """Weighted LSQ of RV = gamma + K * rv_shape on epoch RVs, orbit fixed. K's sign is free (the
    astrometric node is ambiguous by 180 deg); sigma_K is scaled by sqrt(max(1, reduced chi2))."""
    t, y, s = (ep[c].to_numpy(float) for c in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
    tp = (ref_epoch - 2010.0) * 365.25 + o.t_periastron  # obs_time_rv: d since J2010.0 (BJD TCB - 2455197.5)
    X = np.c_[np.ones_like(t), rv_shape(t, o.period_d, o.ecc, np.radians(o.arg_periastron), tp)]
    w = 1 / s**2
    cov = np.linalg.inv(X.T @ (X * w[:, None]))
    beta = cov @ (X.T @ (w * y))
    chi2 = np.sum(w * (y - X @ beta) ** 2) / (len(y) - 2)
    return abs(beta[1]), np.sqrt(cov[1, 1] * max(1.0, chi2)), chi2


def rv_check(o, ep=None, ref_epoch=np.nan) -> dict:
    """DR4_PLAN.md criterion 5: do the RVs move at least as much as a dark companion's orbit predicts?

    K_pred is the primary's K if the companion is dark (a1 = a0). A fainter-per-unit-mass companion only
    shrinks a0, so K < K_pred beyond the errors contradicts the orbit; K > K_pred means a luminous companion,
    and f from a0 stays a lower bound. AstroSpectroSB1: the fitted K1. Orbital: K fitted to epoch RVs.
    FAIL needs both z < -Z_RV and K/K_pred < RATIO_RV, so modestly underestimated errors cannot refute.
    """
    keys = ("plx", "a0", "i", "e", "P")
    inc = np.radians(o.inclination)
    Kp = 2 * np.pi * KMS * o.a0_AU * np.sin(inc) / (o.period_yr * np.sqrt(1 - o.ecc**2))
    dln = np.array([-1 / o.parallax, 1 / o.a0_mas, 1 / np.tan(inc), o.ecc / (1 - o.ecc**2), -1 / o.period_d])
    sig = np.array([o.parallax_error, o.e_amaj, np.radians(o.inclination_error), o.e_ecc, o.e_Per])
    h = np.nan_to_num(-Kp * dln * sig)  # change in K - K_pred per 1-sigma step of each orbit parameter
    out = dict(K_pred=Kp, K_obs=np.nan, K_ratio=np.nan, z_rv=np.nan, rv_check="untestable")
    if o.solution_type == "AstroSpectroSB1":
        K, sK, how, chi2 = o.semi_amplitude_primary, o.semi_amplitude_primary_error, "fitted K1", np.nan
        C = corr_sub(o.solution_type, o.correlations, ("K",) + keys)
    elif ep is not None and len(ep) >= N_EPOCH_MIN and pd.notna(o.t_periastron):
        K, sK, chi2 = fit_k(ep, o, ref_epoch)
        how = f"{len(ep)} epoch RVs, chi2_nu {chi2:.1f}"
        C = np.eye(6)
        C[1:, 1:] = corr_sub(o.solution_type, o.correlations, keys)
    else:
        return out
    if not (np.isfinite(K) and np.isfinite(sK)):
        return out
    g = np.r_[sK, h]
    z = (K - Kp) / np.sqrt(g @ C @ g)
    fail = z < -Z_RV and K / Kp < RATIO_RV
    # A mis-phased model also gives K ~ 0, but fits badly; a star that really does not move fits a constant.
    label = "pass" if not fail else "untestable (model fits RVs badly)" if chi2 > CHI2_MAX else "FAIL"
    return dict(K_pred=Kp, K_obs=K, K_ratio=K / Kp, z_rv=z, rv_check=f"{label} ({how})")


def fetch_epochs(ids, name: str) -> dict:
    """DR4 epoch RVs (DataLink EPOCH_PARAMETERS_RVS_SINGLE), saved to data/; valid non-outlier transits."""
    if not len(ids):
        return {}
    path = DATA / name
    if not path.exists():
        from astroquery.gaia import Gaia
        res = Gaia.load_data(ids=[str(i) for i in ids], data_release="Gaia DR4", format="csv",
                             retrieval_type="EPOCH_PARAMETERS_RVS_SINGLE", data_structure="DATAMODEL_STANDARD")  # DEVIATION 2026-12-05: ESA dropped INDIVIDUAL
        pd.concat([t.to_pandas() for tabs in res.values() for t in tabs]).to_csv(path, index=False)
    ep = pd.read_csv(path)
    ok = (ep.rv_validity_flag.astype(str).str.lower().isin(["true", "1"])
          & np.isfinite(ep.radial_velocity) & (ep.radial_velocity_error > 0))
    if "outlier_status" in ep:
        ok &= ~ep.outlier_status.isin(OUTLIER)
    else:  # guard: the draft (17.2) defines it; without it, DR4 still invalidates outliers (rv_invalid_reason bit 9)
        print("DEVIATION: epoch RVs have no outlier_status column; transits filtered by rv_validity_flag only")
    return {i: g for i, g in ep[ok].groupby("source_id")}


def _epochs(ids, name: str):
    try:
        return fetch_epochs(ids, name), ""
    except Exception as e:  # noqa: BLE001  reported as a deviation; the check is then untestable
        msg = f"epoch RV fetch failed: {str(e)[:100]}"
        print("DEVIATION:", msg)
        return {}, msg


def pick_match(nb: pd.DataFrame) -> dict:
    """DR3 id -> DR4 id: nearest listed DR4 neighbour, rejected if |dG| > 0.3 mag (DR4_PLAN.md Inputs)."""
    best = nb.sort_values("angular_distance").groupby("dr3_source_id").head(1)
    best = best[best.magnitude_difference.abs() <= 0.3]
    return dict(zip(best.dr3_source_id, best.source_id))


def assess(o, s, P3, T, ep=None):
    """Arm A verdict (DR4_PLAN.md). o: one to_m2 row (Series) or None; s: the star's source row."""
    if o is None:
        return ("REFUTED" if s.ruwe < 1.4 else "UNTESTABLE"), {}
    f_lo = f_lower(o, np.random.default_rng(2))  # documented (plx, a0, P) block; M1_lo = 0, so M2_min = f_lo
    f_diag = f_lower(o.drop(RHO), np.random.default_rng(2))  # same draws, no correlations (reported)
    rv = rv_check(o, ep, s.ref_epoch)
    two_k = 2 * rv["K_pred"]
    testable = pd.notna(s.rv_amplitude_robust) and s.rv_nb_transits >= 2 and np.isfinite(two_k)  # NaN: i null
    ratio = s.rv_amplitude_robust / two_k if testable else np.nan
    pl = p_low(o.period_d, o.ecc, int(s.rv_nb_transits), ratio, T=T) if testable else np.nan
    p_ok = pd.isna(P3) or abs(o.period_d - P3) / P3 < (0.10 if P3 < T_BASE else 0.25)
    c1_fail = pl < 0.01 and ratio < RATIO_RV  # same 0.5 guard as criterion 5 (BH1: 2K_pred ~1.2x too big)
    if not p_ok or c1_fail or rv["rv_check"].startswith("FAIL"):
        v = "REFUTED"
    elif f_lo > M2_CUT:
        v = "CONFIRMED"
    else:  # f_lo <= 3: refuted only if the central f is <= 3 too; else the orbit is too loose to say
        v = "UNTESTABLE" if o.f_Msun > M2_CUT else "REFUTED"
    return v, dict(
        solution_type=o.solution_type, P4=o.period_d, e4=o.ecc, a0_mas=o.a0_mas, parallax=o.parallax,
        f=o.f_Msun, M2_min=f_lo, f_lo_diag=f_diag, period_ok=p_ok, two_K_pred=two_k,
        rv_ratio=ratio, p_low=pl, **rv)


def note(i3, verdict, has_orbit, f, z_rv=np.nan) -> str:
    """Report-only notes (DR4_PLAN.md How to read); verdicts unchanged."""
    out = []
    if i3 == RANK19 and verdict == "CONFIRMED" and f > F_IMPLAUSIBLE:
        out.append("orbit reproduced, mass implausible")
    if has_orbit and verdict == "UNTESTABLE":
        out.append("orbit too uncertain: f > 3 but f_lo <= 3")
    if not has_orbit and verdict == "REFUTED":
        out.append("no-orbit RUWE rule; weaker than stated (rank 19: DR3 RUWE 1.85 at a0 7.3 mas)")
    if z_rv > Z_RV:
        out.append("RVs exceed a dark companion's: companion may be luminous (f still a lower bound)")
    return "; ".join(out)


def _dr3_orbits(extra=None) -> pd.DataFrame:
    """Rehearsal input: the v2.2 DR3 rows (VizieR I/357 + cached corr_vec and gaia_source), DR4-shaped."""
    raw = compute(load_orbits())
    d = raw[(raw.parallax > 0) & (raw.parallax_over_error > 5) & (raw.f_Msun > F_FETCH)
            & raw.solution_type.isin(KEEP4)]
    d = d.merge(pd.read_csv(DATA / "gaiadr3_m2_inputs.csv"), on=["source_id", "solution_type"], how="left")
    if extra is not None:
        d = d.merge(extra, on=["source_id", "solution_type"], how="left")
    return dr3_as_dr4(d)


def arm_a(dr4: bool, tag: str):
    ids3 = list(NAMES)
    if dr4:
        nb = _q(f"SELECT source_id, dr3_source_id, angular_distance, magnitude_difference, probable_match "
                f"FROM {S4}.dr3_neighbourhood WHERE dr3_source_id IN ({_ids(ids3)})")
        nb.to_csv(RESULTS / f"{tag}_neighbourhood.csv", index=False)
        match = pick_match(nb)
        ids4 = _ids(match.values())
        nss = _q(f"SELECT {', '.join(NSS)} FROM {S4}.nss_two_body_orbit WHERE source_id IN ({ids4})")
        src = _q(f"SELECT a.source_id, {SEL} FROM {S4}.all_source_astrometry AS a {JOINS} "
                 f"WHERE a.source_id IN ({ids4})")
    else:  # rehearsal: DR3 plays DR4, ids need no match
        match = {i: i for i in ids3}
        ch = _q("SELECT source_id, nss_solution_type AS solution_type, c_thiele_innes, c_thiele_innes_error, "
                "h_thiele_innes, h_thiele_innes_error FROM gaiadr3.nss_two_body_orbit "
                f"WHERE source_id IN ({_ids(ids3)})", TAP)
        nss = _dr3_orbits(ch)
        nss = nss[nss.source_id.isin(ids3)]
        src = _q("SELECT source_id, ref_epoch, ruwe, rv_amplitude_robust, rv_nb_transits "
                 f"FROM gaiadr3.gaia_source WHERE source_id IN ({_ids(ids3)})", TAP).assign(grvs=np.nan)
    nss.to_csv(RESULTS / f"{tag}_nss_raw.csv", index=False)  # every solution for the four stars
    src = src.set_index("source_id")
    assert src.index.is_unique, "a source-table join returned two rows for one source"
    orb = to_m2(nss[nss.solution_type.isin(KEEP4)])
    assert orb.a0_mas.notna().all(), "KEEP4 row without semi_major_axis: schema differs (DR4_PLAN.md fallback)"
    orb = orb.sort_values("solution_type", key=lambda t: t != "AstroSpectroSB1").groupby("source_id").head(1)
    need = orb.source_id[(orb.solution_type == "Orbital") & (orb.source_id.map(src.grvs) <= 14)].tolist()
    eps, err = _epochs(need, f"{tag}_rvs_epochs.csv")

    m2c = pd.read_csv(RESULTS / "m2_candidates.csv").set_index("source_id")  # frozen v2.2 output
    rows = []
    for i3 in ids3:
        i4 = match.get(i3)
        row = dict(name=NAMES[i3], dr3_source_id=i3, source_id=i4, P3=m2c.period_d.get(i3, np.nan),
                   f_lo_dr3_corr=m2c.f_lo.get(i3, np.nan))
        if i4 is None:
            rows.append(row | dict(verdict="UNTESTABLE", note="unmatched"))
            continue
        s = src.loc[i4]
        o = orb[orb.source_id == i4]
        o = o.iloc[0] if len(o) else None
        v, nums = assess(o, s, row["P3"], T_DR4 if dr4 else T_BASE, eps.get(i4))
        if i3 == BH3 and o is None:
            v = "UNTESTABLE"  # BH3's prediction row: no orbit -> untestable, whatever the RUWE
        if err and i4 in need:
            nums["rv_check"] += f" ({err})"
        row |= dict(verdict=v, note=note(i3, v, o is not None, nums.get("f", np.nan), nums.get("z_rv", np.nan)),
                    ruwe=s.ruwe, rv_amp=s.rv_amplitude_robust, rv_n=s.rv_nb_transits, **nums)
        if i3 == BH2 and o is not None:
            row["P4_nearer_spec"] = abs(nums["P4"] - BH2_P_SPEC) < abs(nums["P4"] - row["P3"])
        rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / (f"{tag}.csv" if not dr4 else "dr4_verdicts.csv"), index=False)
    print(out.drop(columns=["source_id"]).T.to_string(float_format=lambda x: f"{x:.4g}"))
    return match


def arm_b(dr4: bool, tag: str, match: dict) -> None:
    """Frozen v2.2 triage over every DR4 orbit (DR4_PLAN.md Arm B). S1: BH1, BH2, BH3 in Tier A or B."""
    if dr4:
        path = DATA / "gaiadr4_armB.csv"
        if not path.exists():
            print(f"Arm B: async query on {DR4_TAP}; it can sit QUEUED for hours (Arm A is already saved)")
            cols = ", ".join([f"n.{c}" for c in NSS] + [SEL])
            _q(f"SELECT {cols} FROM {S4}.nss_two_body_orbit AS n JOIN {S4}.all_source_astrometry AS a "
               f"ON a.source_id = n.source_id {JOINS} WHERE n.solution_type IN ('Orbital', 'AstroSpectroSB1') "
               f"AND n.parallax > 5 * n.parallax_error "
               f"AND POWER(n.semi_major_axis / n.parallax, 3) > {F_FETCH} * POWER(n.period / 365.25, 2)",
               sync=False).to_csv(path, index=False)
        n4 = pd.read_csv(path)
        print(f"Arm B: {len(n4)} DR4 orbit rows fetched (DR3's equivalent cut: 371)")
        if len(n4) and len(n4) % 1000 == 0:  # ponytail: TAP row caps are round (ARI async: 100000)
            print(f"DEVIATION: Arm B row count {len(n4)} is round: possibly truncated by a server row cap")
    else:
        n4 = _dr3_orbits()
    d = to_m2(n4[n4.solution_type.isin(KEEP4)]).sort_values("f_Msun", ascending=False).reset_index(drop=True)
    d.insert(0, "m1_rank", d.index + 1)
    side = ["corr_vec", "mass_flame", *SRC]
    t = triage(d.drop(columns=side), d[["source_id", "solution_type", *side]], T=T_DR4 if dr4 else T_BASE,
               keep=KEEP4, c1_ratio=RATIO_RV)  # C1 0.5 guard: a logged change from v2.2 (user's choice)
    c = t[t.tier != "fail"].copy()
    c["f_lo_diag"] = [f_lower(r.drop(RHO), np.random.default_rng(2)) for _, r in c.iterrows()]
    need = c.source_id[(c.solution_type == "Orbital") & (c.grvs <= 14)].tolist()
    eps, err = _epochs(need, f"{tag}_armB_rvs_epochs.csv")
    rv = pd.DataFrame([rv_check(r, eps.get(r.source_id), r.ref_epoch) for _, r in c.iterrows()], index=c.index)
    c = c.join(rv)
    if err:
        c.loc[c.source_id.isin(need), "rv_check"] += f" ({err})"
    cols = ["m1_rank", "source_id", "solution_type", "tier", "flags", "f_Msun", "f_lo", "f_lo_diag", "on_ms",
            "m1_lo", "m2_min", "m2_central", "period_d", "ecc", "a0_mas", "parallax", "parallax_5p", "M_G", "bp_rp",
            "logg_gspphot", "ag_gspphot", "no_AG", "ruwe", "Signi", "goodness", "rv_amplitude_robust",
            "rv_nb_transits", "two_K_pred", "rv_ratio", "p_low", "K_pred", "K_obs", "K_ratio", "z_rv", "rv_check"]
    c[cols].to_csv(RESULTS / f"{tag}_armB_candidates.csv", index=False)
    for stage in ["A1", "A2", "B1", "C1"]:
        print(f"Arm B fail {stage}: {(t.fail == stage).sum()}")
    print(t.tier.value_counts().to_string())
    print(c[["m1_rank", "source_id", "solution_type", "tier", "flags", "f_lo", "m2_min", "rv_check"]]
          .to_string(index=False))
    s1 = []
    for i3, name in [(BH1, "Gaia BH1"), (BH2, "Gaia BH2"), (BH3, "Gaia BH3")]:
        r = t[t.source_id == match.get(i3)]  # a source can have several DR4 solutions: any in A/B counts
        s1.append(r.tier.isin(["A", "B"]).any())
        print(f"S1 {name}: " + ("; ".join(f"{a.solution_type} {a.tier} {a.fail}" for a in r.itertuples())
                                 or "no KEEP4 orbit with f > 0.5"))
    print(f"S1 {'PASS' if all(s1) else 'FAIL'}")
    if not dr4:  # rehearsal: same tiers as the frozen v2.2 output, for its Orbital/AstroSpectroSB1 rows
        v22 = pd.read_csv(RESULTS / "m2_candidates.csv")
        v22 = v22[v22.solution_type.isin(KEEP4 & KEEP_TYPES)].set_index("source_id").tier
        same = v22.sort_index().equals(c.set_index("source_id").tier.sort_index())
        print(f"rehearsal: Arm B tiers {'match' if same else 'DIFFER FROM'} v2.2 ({len(v22)} rows)")


def main(rel: str = "dr4") -> None:
    dr4 = rel == "dr4"
    tag = "dr4" if dr4 else "dr4_rehearsal_dr3"
    if dr4:
        print("DR4 TAP:", DR4_TAP)  # logged: a mirror (DR4_TAP env var) is a deviation
    match = arm_a(dr4, tag)
    arm_b(dr4, tag, match)
    if dr4:
        try:  # reported, not used (Inputs)
            m = _q(f"SELECT * FROM {S4}.nss_masses WHERE source_id IN ({_ids(match.values())})")
            m.to_csv(RESULTS / "dr4_nss_masses.csv", index=False)
            print(f"nss_masses: {len(m)} rows saved")
        except Exception as e:  # noqa: BLE001
            print(f"nss_masses not read: {str(e)[:120]}")


def preflight(url: str = DR4_TAP, schema: str = S4) -> bool:
    """Release day, after the freeze: every table and column this script reads exists, and the correlations
    arrays parse to the documented size. Prints what is missing; True if nothing is."""
    alias = dict(g="gaia_source", a="all_source_astrometry", p="all_source_photometry", r="all_source_rvs",
                 x="ap_xp")
    need = {"nss_two_body_orbit": set(NSS), "nss_masses": {"source_id"},
            "dr3_neighbourhood": {"source_id", "dr3_source_id", "angular_distance", "magnitude_difference",
                                  "probable_match"}}
    for v in SRC.values():
        a, c = v.split(".")
        need.setdefault(alias[a], {"source_id"}).add(c)
    tabs = ", ".join(f"'{schema}.{t}'" for t in need)  # named tables only: a sync row limit can't truncate it
    have = _q(f"SELECT table_name, column_name FROM TAP_SCHEMA.columns WHERE table_name IN ({tabs})", url)
    tab = have.table_name.str.lower().str.split(".").str[-1]
    print(f"preflight TAP_SCHEMA: {len(have)} column rows for {len(need)} tables (0 = table_name format differs)")
    ok = True
    for t, cols in need.items():
        miss = sorted(cols - set(have.column_name.str.lower()[tab == t]))
        ok &= not miss
        print(f"preflight {schema}.{t}: " + (f"MISSING {miss}" if miss else "ok"))
    ti = "a_thiele_innes" in set(have.column_name.str.lower()[tab == "nss_two_body_orbit"])
    for t in sorted(KEEP4):  # each type on its own: ASB1 (BH2) has a different layout from Orbital
        try:
            s = _q(f"SELECT TOP 20 correlations, semi_major_axis{', a_thiele_innes' if ti else ''} "
                   f"FROM {schema}.nss_two_body_orbit WHERE solution_type = '{t}'", url)
        except Exception as e:  # noqa: BLE001
            print(f"preflight {t} sample: query failed: {str(e)[:150]}")
            ok = False
            continue
        good = sum(not np.allclose(corr_sub(t, v, ("plx", "a0")), np.eye(2)) for v in s.correlations)
        n_ti = int(s.a_thiele_innes.notna().sum()) if ti else 0
        n_a0 = int(s.semi_major_axis.notna().sum())
        # Thiele-Innes Orbital has the same 66 entries with A at position 5: Campbell must be the filled set
        ok_t = len(s) > 0 and good > len(s) // 2 and n_ti == 0 and n_a0 == len(s)
        ok &= ok_t
        print(f"preflight {t} sample: {good}/{len(s)} rho(plx, a0) != 0; semi_major_axis filled {n_a0}; "
              f"a_thiele_innes filled {n_ti}" + ("" if ok_t else
              " -> FAIL (Thiele-Innes filled: the plan's Thiele-Innes fallback, logged)" if n_ti else " -> FAIL"))
    print("PREFLIGHT", "PASS" if ok else "FAIL", "at", url)
    return ok


def _syn(**kw) -> pd.Series:
    """One BH1-like DR4 Orbital row, through to_m2."""
    r = dict(source_id=1, solution_type="Orbital", parallax=2.1, parallax_error=0.02, period=185.8,
             period_error=0.3, eccentricity=0.45, eccentricity_error=0.03, semi_major_axis=3.0,
             semi_major_axis_error=0.05, inclination=126.0, inclination_error=2.0, arg_periastron=12.0,
             pos_ascending_node=97.0, t_periastron=30.0, semi_amplitude_primary=np.nan,
             semi_amplitude_primary_error=np.nan, significance=60.0, gof=1.0,
             correlations=corr_vec_of(12, {(2, 5): 0.3}))
    return to_m2(pd.DataFrame([r | kw])).iloc[0]


def _selfcheck() -> None:
    nb = pd.DataFrame(dict(dr3_source_id=[1, 1, 2], source_id=[10, 11, 20],
                           angular_distance=[0.5, 0.1, 0.2], magnitude_difference=[0.0, 0.1, 0.5]))
    assert pick_match(nb) == {1: 11}  # nearest kept; star 2 rejected on |dG|
    v14 = corr_vec_of(14, {(2, 5): 0.3, (5, 12): -0.2})
    assert corr_matrix(v14)[12, 5] == -0.2 and corr_sub("AstroSpectroSB1", v14, ("plx", "a0", "P"))[1, 2] == -0.2
    assert (corr_sub("Orbital", v14, ("plx", "a0")) == np.eye(2)).all()  # wrong size -> uncorrelated
    assert corr_sub("AstroSpectroSB1", v14 + " nan" * 140, ("plx", "a0", "P"))[1, 2] == -0.2  # TAP padding
    import contextlib, io
    with contextlib.redirect_stdout(buf := io.StringIO()):
        _syn(correlations=v14)  # a 14-parameter vector on an Orbital row: fallback, reported
    assert "DEVIATION: 1 of 1 orbit rows" in buf.getvalue()
    s0 = pd.Series(dict(ruwe=5.0, ref_epoch=2017.5, rv_amplitude_robust=2.0, rv_nb_transits=60))
    circ = [assess(_syn(eccentricity=e, eccentricity_error=np.nan), s0, 185.6, T_DR4) for e in (0.0, np.nan)]
    assert circ[0][0] == circ[1][0] == "REFUTED"  # null e (Circular subtype) must not skip C1
    # Thiele-Innes -> Campbell -> Thiele-Innes round trip (the rehearsal adapter and to_m2)
    A, B, F, G = thiele_innes(2.5, 0.7, 1.9, 1.1)
    ti = pd.DataFrame([dict(source_id=1, solution_type="Orbital", A=A, B=B, F=F, G=G, e_ATI=0.05, e_BTI=0.05,
                            e_FTI=0.05, e_GTI=0.05, corr_vec="", parallax=2.0, parallax_error=0.02, period_d=500.0,
                            e_Per=1.0, ecc=0.3, e_ecc=0.01, Signi=50.0, goodness=1.0, e_amaj=0.05)])
    back = to_m2(dr3_as_dr4(ti)).iloc[0]
    assert np.allclose([back.A, back.B, back.F, back.G], [A, B, F, G]) and np.isclose(back.inclination, 63.0254, 1e-4)

    o = _syn()
    assert o.rho_plx_a0 == 0.3 and o.rho_a0_P == 0.0 and np.isnan(o.corr_vec)
    assert f_lower(o, np.random.default_rng(2)) > f_lower(o.drop(RHO), np.random.default_rng(2))  # +rho raises
    s = pd.Series(dict(ruwe=7.6, rv_amplitude_robust=np.nan, rv_nb_transits=21.0, ref_epoch=2017.5))
    assert assess(None, s.copy().replace({7.6: 1.0}), 500.0, T_DR4)[0] == "REFUTED"
    assert assess(None, s, 500.0, T_DR4)[0] == "UNTESTABLE"
    v, n = assess(o, s, 185.8, T_DR4)
    assert v == "CONFIRMED" and n["M2_min"] > 3 and n["rv_check"] == "untestable", (v, n)
    assert assess(o, s, 150.0, T_DR4)[0] == "REFUTED"  # period off by 24% (> 10%)
    assert assess(o, s.copy().replace({np.nan: 1.0, 21.0: 30.0}), 185.8, T_DR4)[0] == "REFUTED"  # C1
    two_k = assess(o, s, 185.8, T_DR4)[1]["two_K_pred"]
    bh1 = s.copy()
    bh1[["rv_amplitude_robust", "rv_nb_transits"]] = 0.82 * two_k, 60.0  # BH1-like shortfall, p_low < 0.01
    v, n = assess(o, bh1, 185.8, T_DR4)
    assert n["p_low"] < 0.01 and v == "CONFIRMED", (v, n)  # the 0.5 guard keeps it
    bh1["rv_amplitude_robust"] = 0.3 * two_k
    assert assess(o, bh1, 185.8, T_DR4)[0] == "REFUTED"
    # mass rule: f_lo <= 3 refutes only if the central f <= 3 as well
    loose = _syn(semi_major_axis_error=1.0)
    v, n = assess(loose, s, 185.8, T_DR4)
    assert v == "UNTESTABLE" and n["f"] > 3 >= n["M2_min"], (v, n)
    assert note(BH1, v, True, n["f"]).startswith("orbit too uncertain")
    assert assess(_syn(semi_major_axis=1.5), s, 185.8, T_DR4)[0] == "REFUTED"  # f = 1.4

    # Orbital RV-curve check on synthetic epoch RVs (1 km/s noise)
    t = np.linspace(1700, 3600, 25)
    Kp = rv_check(o)["K_pred"]
    shape = rv_shape(t, o.period_d, o.ecc, np.radians(o.arg_periastron), 7.5 * 365.25 + o.t_periastron)
    noise = np.random.default_rng(0).normal(0, 1, len(t))
    ep = lambda y: pd.DataFrame(dict(obs_time_rv=t, radial_velocity=y, radial_velocity_error=1.0))  # noqa: E731
    good = rv_check(o, ep(5 + Kp * shape + noise), 2017.5)
    assert good["rv_check"].startswith("pass") and abs(good["K_ratio"] - 1) < 0.05, good
    assert rv_check(o, ep(5 - Kp * shape + noise), 2017.5)["rv_check"].startswith("pass")  # sign is free
    assert rv_check(o, ep(5 + noise), 2017.5)["rv_check"].startswith("FAIL")  # star does not move
    off = rv_shape(t, o.period_d, o.ecc, np.radians(o.arg_periastron), 7.5 * 365.25 + o.t_periastron + o.period_d / 4)
    assert not rv_check(o, ep(5 + Kp * off + noise), 2017.5)["rv_check"].startswith("FAIL")  # mis-phased
    assert assess(o, s, 185.8, T_DR4, ep(5 + noise))[0] == "REFUTED"
    assert rv_check(o, ep(5 + noise)[:5], 2017.5)["rv_check"] == "untestable"  # too few epochs
    import tempfile  # epoch filter: with outlier_status (draft 17.2) and without it (guard)
    with tempfile.TemporaryDirectory() as td:
        p = f"{td}/ep.csv"  # absolute: DATA / p is p
        e3 = pd.DataFrame(dict(source_id=1, rv_validity_flag=[True, True, False], radial_velocity=[1.0, 2, 3],
                               radial_velocity_error=1.0))
        e3.to_csv(p, index=False)
        with contextlib.redirect_stdout(buf := io.StringIO()):
            assert len(fetch_epochs([1], p)[1]) == 2
        assert "no outlier_status" in buf.getvalue()
        e3.assign(outlier_status=[0, 9, 0]).to_csv(p, index=False)
        assert len(fetch_epochs([1], p)[1]) == 1
    # AstroSpectroSB1: fitted K1 against K_pred
    asb = dict(solution_type="AstroSpectroSB1", semi_amplitude_primary_error=0.5, correlations=corr_vec_of(14, {}))
    assert rv_check(_syn(**asb, semi_amplitude_primary=Kp))["rv_check"].startswith("pass")
    assert rv_check(_syn(**asb, semi_amplitude_primary=0.3 * Kp))["rv_check"].startswith("FAIL")
    lum = rv_check(_syn(**asb, semi_amplitude_primary=1.5 * Kp))
    assert lum["rv_check"].startswith("pass") and lum["z_rv"] > Z_RV
    assert note(BH1, "CONFIRMED", True, 11.0, lum["z_rv"]).startswith("RVs exceed")

    assert note(RANK19, "CONFIRMED", True, 112.0) == "orbit reproduced, mass implausible"
    assert note(RANK19, "CONFIRMED", True, 20.0) == "" and note(BH1, "CONFIRMED", True, 112.0) == ""
    assert note(BH1, "REFUTED", False, np.nan).startswith("no-orbit RUWE rule")


if __name__ == "__main__":
    _selfcheck()
    arg = sys.argv[1] if len(sys.argv) > 1 else "dr4"
    if arg not in ("dr4", "dr3", "preflight"):
        sys.exit(f"unknown argument {arg!r}: use dr4, dr3 or preflight")
    if arg == "preflight":
        sys.exit(0 if preflight() else 1)
    main(arg)

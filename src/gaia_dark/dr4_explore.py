"""EXPLORATORY (not pre-registered): a closer look at DR4 Arm B's Tier B rows, after seeing DR4.

Nothing here changes a verdict. Every cut and diagnostic below was chosen after the release-night run,
so it is exploratory under AGENTS.md. Imports the frozen dr4.py; writes only results/explore_* and
data/explore_* (query caches; delete one to refetch).

Per Tier B row:
- epoch RVs on their own terms: does the astrometric orbit fit them, or does another period dominate?
- the proper-motion test: DR3's single-star fit (34 months) absorbs part of a long orbit into its proper
  motion. Integrating the DR4 orbit over DR3's window predicts that offset; a real orbit reproduces
  DR3 - DR4 proper motion, a spurious one has no reason to. BH2 and BH3 calibrate it.
- DR3's record (orbit? RUWE? RVs?), DR4 quality columns (blends, double lines), and SIMBAD.
Beyond Arm B: sb1_sweep() reads every DR4 SB1 / AstroSpectroSB1 orbit with a parallax-free spectroscopic
mass function f_K >= 3 Msun, which Arm B (astrometric orbits, M1-based M2) cannot see.
Run: uv run python -m gaia_dark.dr4_explore
"""
import re

import numpy as np
import pandas as pd
from astropy.timeseries import LombScargle

from gaia_dark.dr4 import (DATA, F_FETCH, JOINS, NSS, RESULTS, S4, SEL, _q, fetch_epochs, fit_k, thiele_innes,
                           to_m2)
from gaia_dark.m2 import ms_ridge
from gaia_dark.watch import simbad

OUT = RESULTS / "explore_dr4_tierB.csv"
SB1_OUT = RESULTS / "explore_dr4_sb1_sweep.csv"
DR3_WIN = (2014.5626, 2017.4071)  # DR3 data span (J2014.5626 to J2017.4071); its ref epoch is 2016.0


def cached(name: str, fn) -> pd.DataFrame:
    path = DATA / name
    if not path.exists():
        DATA.mkdir(exist_ok=True)  # git ignores data/, so a fresh clone has none
        fn().to_csv(path, index=False)
    return pd.read_csv(path)


def arm_b_input() -> pd.DataFrame:
    """Every DR4 orbit Arm B judged. The release-night run left it in data/, which git ignores, so a fresh
    clone refills it here with the query of the frozen dr4.arm_b, word for word."""
    cols = ", ".join([f"n.{c}" for c in NSS] + [SEL])
    d = cached("gaiadr4_armB.csv", lambda: _q(
        f"SELECT {cols} FROM {S4}.nss_two_body_orbit AS n JOIN {S4}.all_source_astrometry AS a "
        f"ON a.source_id = n.source_id {JOINS} WHERE n.solution_type IN ('Orbital', 'AstroSpectroSB1') "
        f"AND n.parallax > 5 * n.parallax_error "
        f"AND POWER(n.semi_major_axis / n.parallax, 3) > {F_FETCH} * POWER(n.period / 365.25, 2)", sync=False))
    ms_ridge()  # refills too: without it m2.triage falls back to M1_lo = 0, which release night didn't
    return d


def f_k(K, P, e):
    """Spectroscopic mass function (Msun) from K (km/s), P (d), e: a hard floor on M2 sin^3 i, no parallax."""
    return 1.0361e-7 * (1 - e**2) ** 1.5 * K**3 * P


def vari(ids) -> pd.DataFrame:
    """DR4 variability: ellipsoidal compact-companion candidate? eclipsing? classifier's best classes.
    An eclipse means the companion blocks light: a star, not a black hole."""
    il = ", ".join(map(str, ids))
    a = cached("explore_dr4_vari_cc.csv", lambda: _q(
        "SELECT source_id, period AS ell_p, mod_min_mass_ratio AS ell_q_min, mod_min_mass_ratio_three_sigma AS "
        f"ell_q_min_3s FROM gaiadr4.vari_compact_companion WHERE source_id IN ({il})"))
    b = cached("explore_dr4_vari_cls.csv", lambda: _q(
        "SELECT source_id, classifier_best_class_name AS cls, classifier_best_class_prob AS cls_p, prob_ell, prob_ecl "
        f"FROM gaiadr4.vari_classifier_result WHERE source_id IN ({il})"))
    c = cached("explore_dr4_vari_ecl.csv", lambda: _q(
        "SELECT source_id, 1 / frequency AS ecl_p, derived_primary_ecl_depth AS ecl_depth "
        f"FROM gaiadr4.vari_eclipsing_binary WHERE source_id IN ({il})"))
    d = cached("explore_dr4_vari_lpv.csv", lambda: _q(
        "SELECT source_id, model_phot_frequency AS f_phot, model_rv_frequency AS f_rv, model_g_amplitude AS g_amp "
        f"FROM gaiadr4.vari_long_period_variable WHERE source_id IN ({il})"))
    # array columns arrive as text; keep the leading term. Phot P = RV P/2 is ellipsoidal (tides), = RV P pulsation
    lead = lambda x: float(m[0]) if isinstance(x, str) and (m := re.findall(r"\d[\d.eE+-]*", x)) else np.nan  # noqa: E731
    d = d.assign(lpv_phot_p=1 / d.f_phot.map(lead), lpv_rv_p=1 / d.f_rv.map(lead), lpv_g_amp=d.g_amp.map(lead))
    b = b.assign(cls=b.cls.fillna("-") + ":" + b.cls_p.fillna(0).round(2).astype(str)).groupby("source_id").agg(
        cls=("cls", "/".join), prob_ell=("prob_ell", "max"), prob_ecl=("prob_ecl", "max"))
    return a.set_index("source_id").join(b, how="outer").join(c.set_index("source_id"), how="outer").join(
        d.set_index("source_id")[["lpv_phot_p", "lpv_rv_p", "lpv_g_amp"]], how="outer")


def rv_diag(ep: pd.DataFrame, o) -> dict:
    """Epoch-RV diagnostics: constant, astrometric-orbit (fit_k) and best-periodogram fits."""
    t, y, s = (ep[c].to_numpy(float) for c in ("obs_time_rv", "radial_velocity", "radial_velocity_error"))
    w = 1 / s**2
    K, sK, chi2_orb = fit_k(ep, o, o.ref_epoch)
    ls = LombScargle(t, y, s)
    f, p = ls.autopower(minimum_frequency=1 / 4000, maximum_frequency=2.0, samples_per_peak=20)
    yfit = ls.model(t, f[np.argmax(p)])
    return dict(n_ep=len(y), rv_ptp=np.ptp(y), med_err=np.median(s),
                chi2_const=np.sum(w * (y - np.average(y, weights=w)) ** 2) / (len(y) - 1),
                K_orb=K, eK_orb=sK, chi2_orb=chi2_orb, P_ls=1 / f[np.argmax(p)],
                fap_ls=ls.false_alarm_probability(p.max(), maximum_frequency=2.0, method="naive"),  # no scipy
                chi2_ls=np.sum(w * (y - yfit) ** 2) / (len(y) - 3))


def dpm_pred(o, n: int = 400, win=DR3_WIN) -> np.ndarray:
    """Proper-motion offset (mas/yr; alpha*, delta) a linear fit over DR3's window takes from the photocentre
    orbit (win: another release's span). Uniform sampling: Gaia's real scan times differ, so expect ~20-30% scatter."""
    A, B, F, G = thiele_innes(o.a0_mas, *np.radians([o.arg_periastron, o.pos_ascending_node, o.inclination]))
    t = np.linspace(*win, n)
    M = 2 * np.pi * ((((t - o.ref_epoch) * 365.25 - o.t_periastron) / o.period_d) % 1.0)
    E = M.copy()
    for _ in range(50):
        E -= (E - o.ecc * np.sin(E) - M) / (1 - o.ecc * np.cos(E))
    X, Y = np.cos(E) - o.ecc, np.sqrt(1 - o.ecc**2) * np.sin(E)
    return np.array([np.polyfit(t - 2016.0, B * X + G * Y, 1)[0], np.polyfit(t - 2016.0, A * X + F * Y, 1)[0]])


def main() -> None:
    c = pd.read_csv(RESULTS / "dr4_armB_candidates.csv")
    d = to_m2(arm_b_input().merge(c[["source_id", "solution_type"]]))
    ids = c.source_id.tolist()
    il = ", ".join(map(str, ids))

    eps = fetch_epochs(ids, "dr4_armB_rvs_epochs.csv")  # reads the release-night cache; fetches nothing
    rv = pd.DataFrame([dict(source_id=o.source_id, **rv_diag(eps[o.source_id], o)) for o in d.itertuples()
                       if len(eps.get(o.source_id, ())) >= 6])  # ponytail: never empty, BH1/BH2 are Arm B rows

    q4 = cached("explore_dr4_quality.csv", lambda: _q(
        "SELECT n.source_id, n.solution_type, n.ra, n.dec, n.pmra AS pmra4, n.pmdec AS pmdec4, "
        "n.bootstrap_probability, n.highest_peaks_ratio, n.n_significant_periods, n.largest_gap_in_phase, "
        "n.astrometric_jitter, g.ipd_frac_multi_peak, g.ipd_gof_harmonic_amplitude, g.blended, "
        "g.unreliable_astrometry, g.fraction_double_lined, g.rv_assumed_sb2, g.vbroad, g.teff, g.logg, g.mh, "
        "g.phot_variable_flag, g.rvs_spec_sig_to_noise, g.radial_velocity AS rv4, g.rv_invalid_reason AS rv_bad4 "
        "FROM gaiadr4.nss_two_body_orbit AS n JOIN gaiadr4.gaia_source AS g ON g.source_id = n.source_id "
        f"WHERE n.source_id IN ({il})"))
    q3 = cached("explore_dr3_source.csv", lambda: _q(
        "SELECT source_id, pmra AS pmra3, pmdec AS pmdec3, pmra_error AS e_pmra3, pmdec_error AS e_pmdec3, "
        "ruwe AS ruwe3, ipd_frac_multi_peak AS ipd_mp3, radial_velocity AS rv3, radial_velocity_error AS e_rv3, "
        "rv_amplitude_robust AS rvamp3, rv_nb_transits AS rvn3, rv_chisq_pvalue AS rv_p3 "
        f"FROM gaiadr3.gaia_source WHERE source_id IN ({il})"))
    o3 = cached("explore_dr3_nss.csv", lambda: _q(
        "SELECT source_id, nss_solution_type AS dr3_type, period AS dr3_P, eccentricity AS dr3_e, "
        f"significance AS dr3_signi FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({il})"))
    o3 = o3.groupby("source_id").agg(lambda x: "/".join(map(str, x)) if x.dtype == object else x.iloc[0])

    pm = d.merge(q4[["source_id", "solution_type", "pmra4", "pmdec4"]]).merge(q3, how="left")
    pm[["dpm_ra_pred", "dpm_dec_pred"]] = np.array([dpm_pred(o) for o in pm.itertuples()])
    pm["dpm_ra_obs"], pm["dpm_dec_obs"] = pm.pmra3 - pm.pmra4, pm.pmdec3 - pm.pmdec4
    P, O = pm[["dpm_ra_pred", "dpm_dec_pred"]].to_numpy(), pm[["dpm_ra_obs", "dpm_dec_obs"]].to_numpy()
    pm["dpm_pred"], pm["dpm_obs"] = np.hypot(*P.T), np.hypot(*O.T)
    pm["dpm_proj"] = (P * O).sum(1) / pm.dpm_pred**2  # 1 = DR3 offset exactly as the orbit predicts
    pm["dpm_angle"] = np.degrees(np.arccos(np.clip((P * O).sum(1) / (pm.dpm_pred * pm.dpm_obs), -1, 1)))
    pm = pm[["source_id", "solution_type", "dpm_pred", "dpm_obs", "dpm_proj", "dpm_angle", "ruwe3", "ipd_mp3",
             "rv3", "e_rv3", "rvamp3", "rvn3"]]

    try:
        from astroquery.simbad import Simbad
        names = ", ".join(f"'Gaia DR3 {s}'" for s in ids)
        sb = Simbad.query_tap("SELECT i.id, b.main_id, b.otype, b.sp_type, b.nbref FROM ident AS i "
                              f"JOIN basic AS b ON b.oid = i.oidref WHERE i.id IN ({names})").to_pandas()
        sb["source_id"] = sb["id"].str.split().str[-1].astype("int64")
        refs = simbad([str(s) for s in ids])
        sb = sb.drop(columns="id").set_index("source_id")
        sb["refs"] = [" | ".join(r["key"] for r in refs[("simbad", str(s))]) for s in sb.index]
    except Exception as e:  # noqa: BLE001  CDS outages: the query stays as written, re-run later (AGENTS.md)
        print(f"SIMBAD unavailable, re-run later: {str(e)[:120]}")
        sb = pd.DataFrame(columns=["main_id", "otype", "sp_type", "nbref", "refs"], index=pd.Index([], name="source_id"))

    keep = ["m1_rank", "source_id", "solution_type", "flags", "f_lo", "m2_min", "period_d", "ecc", "M_G", "bp_rp",
            "ruwe", "rv_amplitude_robust", "two_K_pred", "K_pred", "rv_check"]
    out = (c[keep].merge(rv, how="left").merge(pm, how="left").merge(q4.drop(columns=["pmra4", "pmdec4"]), how="left")
           .join(o3, on="source_id").join(pd.read_csv(RESULTS / "m2_triage.csv").set_index("source_id")[["tier", "fail"]]
                                          .add_prefix("dr3_v22_"), on="source_id").join(sb, on="source_id"))
    k = d[["source_id", "solution_type", "semi_amplitude_primary", "semi_amplitude_primary_error"]].copy()
    k["f_K"] = f_k(k.semi_amplitude_primary, d.period_d, d.ecc.fillna(0))
    out = out.merge(k.rename(columns={"semi_amplitude_primary": "K1", "semi_amplitude_primary_error": "e_K1"}), how="left")
    out = out.join(vari_all(), on="source_id")
    out.insert(0, "label", "EXPLORATORY")
    out.to_csv(OUT, index=False)
    pd.set_option("display.width", 250)
    pd.set_option("display.max_columns", 80)
    print(out.drop(columns=["label", "refs"]).round(3).to_string(index=False))


def vari_all() -> pd.DataFrame:
    """vari() over Tier B and the SB1 sweep's survivors together (one cache)."""
    return vari(pd.concat([pd.read_csv(RESULTS / "dr4_armB_candidates.csv").source_id,
                           pd.read_csv(SB1_OUT).source_id]).unique())


def sb1_sweep() -> None:
    """Every DR4 SB1 / AstroSpectroSB1 orbit with f_K >= 3 Msun that survives post-hoc quality cuts."""
    # Server-side cut K^3 P > 9.65e6 is f_K > 1 with e = 0, a superset (COALESCE in async ADQL gave HTTP 500).
    t = cached("explore_dr4_sb1_f1.csv", lambda: _q(
        "SELECT n.source_id, n.solution_type, n.period, n.eccentricity, n.semi_amplitude_primary AS K1, "
        "n.semi_amplitude_primary_error AS e_K1, n.significance, n.gof, n.rv_n_good_obs_primary AS n_rv, "
        "n.flags AS nss_flags, n.parallax AS plx_nss, n.semi_major_axis AS a0_mas, n.inclination, "
        "g.phot_g_mean_mag AS G, g.bp_rp, g.parallax, g.parallax_error, g.ruwe, g.teff, g.logg, g.mh, g.ag, "
        "g.grvs_mag, g.vbroad, g.fraction_double_lined, g.rv_assumed_sb2, g.ipd_frac_multi_peak, "
        "g.phot_variable_flag, g.ra, g.dec FROM gaiadr4.nss_two_body_orbit AS n "
        "JOIN gaiadr4.gaia_source AS g ON g.source_id = n.source_id "
        "WHERE n.solution_type IN ('SB1', 'AstroSpectroSB1') "
        "AND n.semi_amplitude_primary * n.semi_amplitude_primary * n.semi_amplitude_primary * n.period > 9.65e6",
        sync=False))
    t.columns = t.columns.str.lower()
    e = t.eccentricity.fillna(0)
    t["f_K"] = f_k(t.k1, t.period, e)
    # smallest photocentre wobble (mas) a dark companion implies: a1 sin i (AU) x parallax
    t["alpha_min"] = t.k1 * t.period * 86400 * np.sqrt(1 - e**2) / (2 * np.pi) / 1.495978707e8 * t.parallax
    t["M_G"] = t.g + 5 * np.log10(t.parallax.clip(1e-3) / 100) - t.ag.fillna(0)
    s = t[(t.f_K >= 3) & (t.k1 / t.e_k1 >= 5) & (t.parallax / t.parallax_error > 5) & (t.significance >= 20)
          # a dark companion this heavy must wobble the star: Gaia saw it (AstroSpectroSB1, RUWE) or it is too small
          & ((t.solution_type == "AstroSpectroSB1") | (t.ruwe > 1.4) | (t.alpha_min < 0.3))].copy()
    s["ms_like"] = (s.logg >= 3.8) & (s.M_G > 2.5)  # a main-sequence star can't hide a luminous companion of f_K
    s = s.join(vari_all(), on="source_id")
    il = ", ".join(map(str, s.source_id))
    s = s.merge(cached("explore_dr3_sweep.csv", lambda: _q(
        "SELECT g.source_id, g.radial_velocity AS rv3, g.rv_amplitude_robust AS rvamp3, g.rv_nb_transits AS rvn3, "
        "g.ruwe AS ruwe3, n.nss_solution_type AS dr3_type, n.period AS dr3_p, n.semi_amplitude_primary AS dr3_k1 "
        "FROM gaiadr3.gaia_source AS g LEFT JOIN gaiadr3.nss_two_body_orbit AS n ON n.source_id = g.source_id "
        f"WHERE g.source_id IN ({il})")).drop_duplicates("source_id"), how="left")
    s.insert(0, "label", "EXPLORATORY")
    s.sort_values("f_K", ascending=False).to_csv(SB1_OUT, index=False)
    print(f"SB1 sweep: {len(t)} with K^3 P cut, {(t.f_K >= 3).sum()} f_K >= 3, {len(s)} kept, {s.ms_like.sum()} MS-like")
    print(s.sort_values("f_K", ascending=False)[["source_id", "solution_type", "period", "eccentricity", "k1", "f_K",
          "significance", "M_G", "teff", "logg", "ruwe", "alpha_min", "ms_like"]].round(2).to_string(index=False))


def _selfcheck():
    """Face-on circular orbit, P = 4 yr: over DR3's 2.84 yr a linear fit takes a large share of the
    orbital speed (2 pi a / P) into the proper motion; P = 0.1 yr averages out."""
    o = pd.Series(dict(a0_mas=1.0, arg_periastron=0.0, pos_ascending_node=0.0, inclination=0.0, ecc=0.0,
                       ref_epoch=2016.0, t_periastron=0.0, period_d=4 * 365.25))
    v = np.hypot(*dpm_pred(o))
    assert 0.3 * 2 * np.pi / 4 < v < 2 * np.pi / 4, v
    assert np.hypot(*dpm_pred(o.copy().replace({4 * 365.25: 36.525}))) < 0.05
    assert abs(f_k(66.7, 185.6, 0.45) - 4.0) < 0.2  # Gaia BH1 (El-Badry+ 2023): f(M) ~ 4 Msun


if __name__ == "__main__":
    _selfcheck()
    main()
    sb1_sweep()

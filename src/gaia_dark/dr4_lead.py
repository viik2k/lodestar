"""EXPLORATORY (not pre-registered): every check public Gaia data allows on one DR4 lead, after seeing DR4.

Default lead: Arm B Tier B rank 23, Gaia DR4 2898663433685425024 (AstroSpectroSB1 around an F dwarf,
f_K 7.4 Msun). Nothing here changes a verdict; every test was chosen after seeing the star.
Caches: data/explore_lead_<id>_*.csv (delete one to refetch). Epoch products come from DataLink and are
read only if their cache exists (fetch: Gaia.load_data, retrieval types EPOCH_PARAMETERS_RVS_SINGLE and
EPOCH_PHOTOMETRY, format csv, data_structure DATAMODEL_STANDARD, saved as explore_lead_<id>_<type>.csv).
Run: uv run python -m gaia_dark.dr4_lead [source_id]
"""
import sys

import numpy as np
import pandas as pd
from astropy.timeseries import LombScargle

from gaia_dark.dr4 import DATA, RESULTS, _q, fetch_epochs, fit_k, rv_shape, to_m2
from gaia_dark.dr4_explore import cached, dpm_pred, f_k, rv_diag

DR2_WIN = (2014.5626, 2016.3836)  # DR2 data span, 25 Jul 2014 to 23 May 2016
RSUN_AU, SCHW_KM, AU_KM = 215.032, 2.953, 1.495978707e8  # Rsun per AU; Schwarzschild radius of 1 Msun


def ms_lum(m):
    """Main-sequence luminosity (Lsun) for m Msun. ponytail: L = 1.4 M^3.5, good to ~2x over 2-20 Msun;
    the margins it is used for are far larger. Use an isochrone if a margin ever gets close."""
    return 1.4 * m**3.5


def m2_of(f, m1):
    """Companion mass (Msun) from a mass function f = M2^3 / (M1 + M2)^2: the cubic's real root."""
    if not np.isfinite([f, m1]).all():  # FLAME gives no mass for some stars
        return np.nan
    r = np.roots([1, -f, -2 * f * m1, -f * m1**2])
    return float(max(x.real for x in r if abs(x.imag) < 1e-9))


def row(sid, table, cols="*") -> pd.Series:
    return cached(f"explore_lead_{sid}_{table}.csv",
                  lambda: _q(f"SELECT {cols} FROM gaiadr4.{table} WHERE source_id = {sid}")).iloc[0]


def nss_cols() -> str:
    c = _q("SELECT column_name FROM TAP_SCHEMA.columns WHERE table_name = 'gaiadr4.nss_two_body_orbit'")
    return ", ".join(x for x in c.column_name if x != "original_solution_types")  # its VOTable breaks astropy


def orbit_rv(t_yr, o):
    """Primary RV (km/s) at decimal years t_yr from the DR4 orbit (gamma + K1 * shape)."""
    tp = (o.ref_epoch - 2010.0) * 365.25 + o.t_periastron
    return o.center_of_mass_velocity + o.semi_amplitude_primary * rv_shape(
        (np.asarray(t_yr) - 2010.0) * 365.25, o.period_d, o.ecc, np.radians(o.arg_periastron), tp)


def main(sid: int) -> dict:
    g, x, s, r = (row(sid, t) for t in ("gaia_source", "ap_xp", "ap_rvs", "all_source_rvs"))
    a = row(sid, "all_source_astrometry")
    n = cached(f"explore_lead_{sid}_nss_two_body_orbit.csv",
               lambda: _q(f"SELECT {nss_cols()} FROM gaiadr4.nss_two_body_orbit WHERE source_id = {sid}"))
    o = to_m2(n.assign(ref_epoch=g.ref_epoch)).iloc[0]
    d3 = cached(f"explore_lead_{sid}_dr3.csv", lambda: _q(
        "SELECT pmra, pmdec, parallax, ruwe, radial_velocity, rv_amplitude_robust, rv_nb_transits, rv_chisq_pvalue "
        f"FROM gaiadr3.gaia_source WHERE source_id = {sid}")).iloc[0]
    d2 = cached(f"explore_lead_{sid}_dr2.csv", lambda: _q(
        "SELECT pmra, pmdec, parallax, radial_velocity, radial_velocity_error, rv_nb_transits "
        f"FROM gaiadr2.gaia_source WHERE source_id = {sid}")).iloc[0]
    nb = cached(f"explore_lead_{sid}_neighbours.csv", lambda: _q(
        "SELECT source_id, phot_g_mean_mag, bp_rp, parallax, "
        f"DISTANCE(POINT(ra, dec), POINT({g.ra}, {g.dec})) * 3600 AS sep FROM gaiadr4.gaia_source "
        f"WHERE 1 = CONTAINS(POINT(ra, dec), CIRCLE({g.ra}, {g.dec}, 0.0056))"))
    out = {}

    # 1. Distance: the orbit's parallax against GSP-Phot's photometric distance, which never sees the orbit
    out |= dict(d_orbit_pc=1000 / o.parallax, d_gspphot_pc=x.distance_gspphot,
                d_gspphot_lo=x.distance_gspphot_lower, d_gspphot_hi=x.distance_gspphot_upper,
                plx_5p=a.parallax, plx_5p_err=a.parallax_error)
    # 2. The visible star: a dwarf? (logg from XP, from RVS spectra three ways; absolute magnitude)
    out |= dict(teff_xp=x.teff_gspphot, logg_xp=x.logg_gspphot, teff_rvs=s.teff_gspspec,
                logg_rvs=s.logg_gspspec, logg_rvs_calib=s.logg_gspspec_calib, logg_rvs_ann=s.logg_gspspec_ann,
                M_G=g.phot_g_mean_mag + 5 * np.log10(o.parallax / 100) - x.ag_gspphot,
                m1=x.mass_flame, m1_lo=x.mass_flame_lower, m1_hi=x.mass_flame_upper, m1_spec=s.mass_flame_spec,
                r1=x.radius_flame, l1=x.lum_flame, vbroad=r.vbroad)
    # 3. Companion mass two ways: astrometric f (needs parallax) and spectroscopic f_K with the orbit's sin i
    sini = np.sin(np.radians(o.inclination))
    fK = f_k(o.semi_amplitude_primary, o.period_d, o.ecc)
    out |= dict(P_d=o.period_d, e=o.ecc, i_deg=o.inclination, K1=o.semi_amplitude_primary,
                f_astro=o.f_Msun, f_K=fK, sin3i_from_f=fK / o.f_Msun, sin3i_orbit=sini**3,
                m2_astro=m2_of(o.f_Msun, x.mass_flame), m2_spec=m2_of(fK / sini**3, x.mass_flame),
                m2_floor=m2_of(fK, x.mass_flame_lower), m2_astro_m1spec=m2_of(o.f_Msun, s.mass_flame_spec))
    # 4. Could the companion be a star? A main-sequence star (or two) of the floor mass, against the light seen
    out |= dict(l_companion_ms=ms_lum(out["m2_floor"]), l_two_stars=2 * ms_lum(out["m2_floor"] / 2),
                l_seen=x.lum_flame)
    # 5. The RV swing in each release's own summary, against the orbit sampled over that release's span
    t3 = np.linspace(2014.5626, 2017.4071, 2000)
    t4 = 2014.5626 + np.linspace(0, r.rv_time_duration / 365.25, 2000)  # ponytail: assumes DR4 RVs start with DR3's
    t2 = np.linspace(*DR2_WIN, 2000)
    sig2 = np.sqrt(max(d2.radial_velocity_error**2 - 0.11**2, 0) * 2 * d2.rv_nb_transits / np.pi)  # DR2 eq. (Katz+19)
    out |= dict(dr2_rv_scatter=sig2, dr2_rv_n=d2.rv_nb_transits, orbit_rv_std_dr2=np.std(orbit_rv(t2, o)),
                dr3_rv_amp=d3.rv_amplitude_robust, dr3_rv_n=d3.rv_nb_transits, orbit_rv_ptp_dr3=np.ptp(orbit_rv(t3, o)),
                dr4_rv_amp=r.rv_amplitude_robust, dr4_rv_n=r.rv_nb_stat_transits_robust,
                orbit_rv_ptp_dr4=np.ptp(orbit_rv(t4, o)), dr4_rv_scan_angle_sig=r.scan_angle_signal_significance)
    # 6. Proper-motion leak: DR2's and DR3's single-star fits each swallowed part of the orbit in their window
    for tag, d, win in (("dr2", d2, DR2_WIN), ("dr3", d3, (2014.5626, 2017.4071))):
        obs = np.array([d.pmra - o.pmra, d.pmdec - o.pmdec])
        pred = dpm_pred(o, win=win)
        out |= {f"dpm_{tag}_obs": np.hypot(*obs), f"dpm_{tag}_pred": np.hypot(*pred),
                f"dpm_{tag}_proj": obs @ pred / (pred @ pred),
                f"dpm_{tag}_angle": np.degrees(np.arccos(obs @ pred / np.hypot(*obs) / np.hypot(*pred)))}
    # 7. Geometry: near edge-on, does the companion pass in front of the star (eclipse or self-lensing)?
    a_rel = o.a0_AU * (x.mass_flame + out["m2_astro"]) / out["m2_astro"]
    nu = np.radians([90.0, 270.0]) - np.radians(o.arg_periastron)
    sep = a_rel * (1 - o.ecc**2) / (1 + o.ecc * np.cos(nu))  # AU, at the two conjunctions
    out |= dict(a_rel_AU=a_rel, impact_min_rstar=float(min(sep) * abs(np.cos(np.radians(o.inclination)))
                                                       * RSUN_AU / x.radius_flame),
                einstein_r_rstar=float(np.sqrt(2 * SCHW_KM * out["m2_astro"] * max(sep) * AU_KM)
                                       / (x.radius_flame * 6.957e5)))
    out |= dict(n_neighbours_20as=len(nb) - 1, brightest_neighbour_dG=float(
        (nb[nb.source_id != sid].phot_g_mean_mag.min() - g.phot_g_mean_mag) if len(nb) > 1 else np.nan))
    # 8. Epoch RVs on their own: the fixed orbit's K, the free periodogram, and chi2 against trial periods
    rvs = DATA / f"explore_lead_{sid}_epoch_parameters_rvs_single.csv"
    if rvs.exists():
        ep = fetch_epochs([sid], rvs.name)[sid]
        out |= rv_diag(ep, o)
        t = ep.obs_time_rv.to_numpy(float)
        ph = np.sort(((t - ((o.ref_epoch - 2010.0) * 365.25 + o.t_periastron)) / o.period_d) % 1.0)
        out |= dict(span_over_P=np.ptp(t) / o.period_d, max_phase_gap=np.max(np.diff(np.r_[ph, ph[0] + 1])))
        Ps = np.geomspace(300, 6000, 600)
        chi = [fit_k(ep, o.copy().replace({o.period_d: p}), o.ref_epoch)[2] for p in Ps]
        out |= dict(P_best_fixed_shape=Ps[int(np.argmin(chi))], chi2_at_P=fit_k(ep, o, o.ref_epoch)[2],
                    chi2_min_scan=min(chi))
    # 9. Epoch photometry: flat, as an F dwarf with a dark companion should be, or eclipses / ellipsoidal?
    phot = DATA / f"explore_lead_{sid}_epoch_photometry.csv"
    if phot.exists():
        out |= photometry(pd.read_csv(phot))
    # 10. Forecast: the RV a spectrum should find, quarter by quarter, and the next periastron (fastest swing)
    from astropy.time import Time
    tp_jd = 2455197.5 + (o.ref_epoch - 2010.0) * 365.25 + o.t_periastron
    now = Time.now().jd
    out["next_periastron"] = Time(tp_jd + np.ceil((now - tp_jd) / o.period_d) * o.period_d, format="jd").iso[:10]
    q = Time(pd.date_range("2027-01-01", "2031-12-31", freq="QS").to_pydatetime())
    pd.DataFrame(dict(date=[d[:10] for d in q.iso], rv_kms=orbit_rv(q.jyear, o).round(1))).to_csv(
        RESULTS / f"explore_lead_{sid}_rv_forecast.csv", index=False)
    pd.Series(out, name="value").rename_axis("check").to_csv(RESULTS / f"explore_lead_{sid}.csv")
    return out


def photometry(lc: pd.DataFrame) -> dict:
    """G light curve: scatter, the strongest periodogram peak, and the deepest single dip."""
    lc = lc[lc.band.astype(str).str.strip().str.upper() == "G"] if "band" in lc else lc
    lc = lc[np.isfinite(lc.mag) & ~lc.get("rejected_by_photometry", False).astype(bool)]
    t, m = lc.time.to_numpy(float), lc.mag.to_numpy(float)
    ls = LombScargle(t, m)
    f, p = ls.autopower(minimum_frequency=1 / 3000, maximum_frequency=5.0, samples_per_peak=10)
    k = int(np.argmax(p))
    mad = 1.4826 * np.median(np.abs(m - np.median(m)))
    return dict(phot_n=len(m), phot_std_mmag=1e3 * np.std(m), phot_mad_mmag=1e3 * mad, phot_P_ls=1 / f[k],
                phot_amp_mmag=1e3 * np.ptp(ls.model(np.linspace(t.min(), t.max(), 2000), f[k])) / 2,
                phot_fap=ls.false_alarm_probability(p[k], maximum_frequency=5.0, method="naive"),
                phot_deepest_dip_sigma=(m.max() - np.median(m)) / mad)


def _selfcheck():
    assert abs(m2_of(1.0, 1.0) ** 3 / (1.0 + m2_of(1.0, 1.0)) ** 2 - 1.0) < 1e-9
    assert abs(m2_of(8.0, 0.93) - 9.62) < 0.1  # Gaia BH1 (El-Badry+ 2023): M1 0.93, M2 9.62 -> f = 8.0
    o = pd.Series(dict(ref_epoch=2016.0, t_periastron=0.0, period_d=100.0, ecc=0.0, arg_periastron=0.0,
                       center_of_mass_velocity=5.0, semi_amplitude_primary=30.0))
    v = orbit_rv(2016.0 + np.linspace(0, 100 / 365.25, 400), o)
    assert abs(v.max() - 35) < 0.1 and abs(v.min() + 25) < 0.1


if __name__ == "__main__":
    _selfcheck()
    res = main(int(sys.argv[1]) if len(sys.argv) > 1 else 2898663433685425024)
    print("EXPLORATORY: not pre-registered")
    for k, v in res.items():
        print(f"{k:26s} {v:.4g}" if isinstance(v, (int, float, np.floating)) else f"{k:26s} {v}")

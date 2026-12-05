"""EXPLORATORY (not pre-registered): which of our DR4 candidates are on nobody's list yet?

Pools every system Lodestar's DR4 work flagged and removes those DPAC already graded in
`gaiadr4.bh_two_body_orbit` (any confidence level, arXiv:2612.04279):
- armB: release-night Arm B Tier A/B rows (frozen method);
- armB_relaxed: Arm B re-run without A2's parallax_over_error > 20000/P sub-cut, the DR3-calibrated cut
  that dropped 9 of DPAC's 26 solids (EXPLORE_DR4.md). Chosen after seeing DR4, so exploratory;
- sweep: dr4_explore.py's SB1 sweep (f_K >= 3).
Writes results/explore_dr4_new_candidates.csv. Run: uv run python -m gaia_dark.dr4_new
"""
import numpy as np
import pandas as pd

from gaia_dark.dr4 import RESULTS
from gaia_dark.dr4_dpac import arm_b_stages, dpac

KEEP = ["source_id", "origin", "m1_rank", "tier", "flags", "solution_type", "period_d", "ecc", "f_Msun",
        "f_lo", "m2_min", "m2_central", "M_G", "bp_rp", "logg_gspphot", "ag_gspphot", "ruwe", "goodness",
        "phot_g_mean_mag", "parallax", "parallax_over_error"]


def pools() -> pd.DataFrame:
    strict, relax = arm_b_stages(), arm_b_stages(relax_plx=True)
    a = strict[strict.tier != "fail"].assign(origin="armB")
    r = relax[(relax.tier != "fail") & ~relax.source_id.isin(a.source_id)].assign(origin="armB_relaxed")
    s = pd.read_csv(RESULTS / "explore_dr4_sb1_sweep.csv").drop(columns="parallax").rename(  # keep the orbit's
        columns={"period": "period_d", "eccentricity": "ecc", "g": "phot_g_mean_mag", "plx_nss": "parallax"})
    # the sweep's M_G is dereddened (dr4_explore.py), Arm B's is not (m2.py): put A_G back so vet() treats both alike
    s = s.assign(origin="sweep", logg_gspphot=s.logg, ag_gspphot=s.ag, M_G=s.M_G + s.ag.fillna(0))
    cols = [*KEEP, "f_K", "teff", "ms_like", "cls", "ecl_p", "ell_p"]
    return pd.concat([x[[c for c in cols if c in x]] for x in (a, r, s)], ignore_index=True)


def vet(d: pd.DataFrame) -> pd.DataFrame:
    """First-pass screens, chosen after looking (exploratory). A row 'survives' only if a stellar companion
    of its mass floor would outshine the whole system, nothing says the companion eclipses, and the visible
    star is not a known RV impostor class (Be, sdB)."""
    d = d.copy()
    d["m_floor"] = d.f_K.fillna(d.m2_min)  # sweep: f_K (no parallax); Arm B: m2_min
    # ponytail: Arm B's F7 rule (two stars sharing the mass, L ~ M^4, G ~ bolometric). Lenient above
    # ~5 Msun, where hot companions' G-band light is ~1-2 mag below M^4; those survivors need a colour check
    d["pair_MG"] = 4.67 - 2.5 * np.log10(2 * (d.m_floor / 2) ** 4)
    d["lum_excl"] = (d.M_G - d.ag_gspphot.fillna(0)) > d.pair_MG
    cls = d.cls.fillna("")
    d["eclipsing"] = cls.str.contains("ECL") | d.get("ecl_p", pd.Series(np.nan, d.index)).notna()
    d["impostor_class"] = cls.str.contains("BE|SDB|CEP|RR")
    d["ecc_short_P"] = (d.period_d < 10) & (d.ecc > 0.1)  # tides circularise these; high e hints at a bad fit
    d["survives"] = d.lum_excl & ~d.eclipsing & ~d.impostor_class
    return d


def main() -> pd.DataFrame:
    b = dpac()
    p = pools().merge(b[["source_id", "gaia_black_hole_name", "confidence_level"]], on="source_id", how="left")
    for o, g in p.groupby("origin", sort=False):
        print(f"{o:13s} {len(g):3d} rows; on DPAC's list: {g.confidence_level.notna().sum()} "
              f"(solid {(g.confidence_level == 1).sum()}, candidate {(g.confidence_level == 2).sum()}, "
              f"refuted {(g.confidence_level == 3).sum()})")
    new = vet(p[p.confidence_level.isna()].drop_duplicates("source_id"))
    new.insert(0, "label", "EXPLORATORY")
    new.to_csv(RESULTS / "explore_dr4_new_candidates.csv", index=False)
    print(f"not on DPAC's list: {len(new)} -> results/explore_dr4_new_candidates.csv; "
          f"luminosity excludes a stellar companion: {new.lum_excl.sum()}; also not eclipsing or Be/sdB: "
          f"{new.survives.sum()}")
    # self-check: the relaxed pass recovers 8 of the 9 solids the parallax sub-cut dropped; the 9th, BH17
    # (P 21.6 d), also fails A2's e_ecc sub-cut, whose limit 0.079 ln P - 0.244 is <= 0 for P < 22 d
    rel = p[(p.origin == "armB_relaxed") & (p.confidence_level == 1)]
    assert len(rel) == 8, f"relaxed pass recovered {len(rel)} parallax-cut solids, expected 8"
    return new


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    n = main()
    cols = ["source_id", "origin", "period_d", "ecc", "m_floor", "M_G", "ag_gspphot", "pair_MG", "bp_rp",
            "logg_gspphot", "teff", "phot_g_mean_mag", "ruwe", "cls", "ecc_short_P"]
    print(n[n.survives][cols].round(2).to_string(index=False))

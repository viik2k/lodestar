"""EXPLORATORY (not pre-registered): Arm B against DPAC's own DR4 black-hole list.

DPAC published `gaiadr4.bh_two_body_orbit` with the DR4 black-hole paper (Gaia Collaboration,
Mazeh et al., arXiv:2612.04279): 126 rows, confidence_level 1 ('solid', 26 rows, BH1-3 among them),
2 (candidate) and 3 (refuted). This compares it with the frozen Arm B output after the fact, so it is
exploratory and changes no verdict. It re-runs the frozen triage offline on the cached Arm B input
(data/gaiadr4_armB.csv) to name the stage at which each DPAC row Arm B did not keep dropped out.
Run: uv run python -m gaia_dark.dr4_dpac
"""
import numpy as np
import pandas as pd

from gaia_dark.dr4 import DATA, KEEP4, RATIO_RV, RESULTS, SRC, T_DR4, _q, to_m2
from gaia_dark.dr4_explore import cached
from gaia_dark.m2 import triage

COLS = ("source_id, gaia_black_hole_name, confidence_level, solution_type, special_solution_flag, "
        "combination_method, period, eccentricity, m1, m2, phot_g_mean_mag, parallax")


def dpac() -> pd.DataFrame:
    # notes / refute_reason hold non-ASCII text that astropy's VOTable reader rejects: fetched as CSV
    def notes():
        from astroquery.gaia import Gaia
        p = DATA / "explore_dr4_bh_notes.csv"
        Gaia.launch_job("SELECT source_id, refute_reason, notes FROM gaiadr4.bh_two_body_orbit",
                        output_format="csv", dump_to_file=True, output_file=str(p))
        return pd.read_csv(p)
    b = cached("explore_dr4_bh_table.csv", lambda: _q(f"SELECT {COLS} FROM gaiadr4.bh_two_body_orbit"))
    return b.merge(cached("explore_dr4_bh_notes.csv", notes), on="source_id")


def arm_b_stages(relax_plx: bool = False) -> pd.DataFrame:
    """The frozen triage, as dr4.arm_b runs it, on the cached input: every row with its tier or fail stage.
    relax_plx (exploratory, dr4_new.py): drop A2's DR3-calibrated parallax_over_error > 20000/P sub-cut,
    the only place triage reads parallax_over_error."""
    n4 = pd.read_csv(DATA / "gaiadr4_armB.csv")
    d = to_m2(n4[n4.solution_type.isin(KEEP4)]).sort_values("f_Msun", ascending=False).reset_index(drop=True)
    if relax_plx:
        d["parallax_over_error"] = np.inf
    d.insert(0, "m1_rank", d.index + 1)
    side = ["corr_vec", "mass_flame", *SRC]
    t = triage(d.drop(columns=side), d[["source_id", "solution_type", *side]], T=T_DR4, keep=KEEP4,
               c1_ratio=RATIO_RV)
    P = t.period_d
    t["a2_why"] = np.select(  # first failing A2 sub-cut, in m2.triage's order
        [~(t.Signi > np.maximum(5, 158 / np.sqrt(P))), ~(t.goodness < 25),
         ~(t.parallax_over_error > 20000 / P), ~(t.e_ecc < 0.079 * np.log(P) - 0.244)],
        ["significance", "goodness", "parallax_over_error < 20000/P", "e_ecc"], "")
    return t


def main() -> pd.DataFrame:
    b, t = dpac(), arm_b_stages()
    kept = set(pd.read_csv(RESULTS / "dr4_armB_candidates.csv").source_id)
    assert set(t.source_id[t.tier != "fail"]) == kept, "offline triage must reproduce the release-night Arm B"
    t = t.drop_duplicates("source_id")
    m = b.merge(t[["source_id", "m1_rank", "tier", "fail", "a2_why", "m2_min", "flags"]], on="source_id", how="left")
    m["arm_b"] = np.where(m.tier.isna(), "not in Arm B input (no Orbital/AstroSpectroSB1 orbit with plx > 5 sigma "
                          "and f > 0.5)", np.where(m.tier == "fail", "fail " + m.fail.fillna("") + " " +
                                                   m.a2_why.fillna(""), "Tier " + m.tier.fillna("")))
    extra = t[t.tier != "fail"].loc[lambda x: ~x.source_id.isin(b.source_id), ["source_id", "m1_rank", "tier", "flags"]]
    out = pd.concat([m.assign(group="DPAC list"), extra.assign(group="Arm B only", arm_b="Tier " + extra.tier)])
    out.insert(0, "label", "EXPLORATORY")
    out.to_csv(RESULTS / "explore_dr4_dpac_vs_armB.csv", index=False)
    s = m[m.tier.isin(["A", "B"])]
    print(f"Arm B Tier A/B rows: {len(kept)}; on DPAC's list: {len(s)} "
          f"(level 1: {(s.confidence_level == 1).sum()}, 2: {(s.confidence_level == 2).sum()}, "
          f"refuted: {(s.confidence_level == 3).sum()}); not on it: {len(extra)}")
    for lvl in (1, 2, 3):
        g = m[m.confidence_level == lvl]
        print(f"\nDPAC level {lvl} ({len(g)}): " + ", ".join(f"{k} {v}" for k, v in g.arm_b.str.strip().value_counts().items()))
    return out


if __name__ == "__main__":
    pd.set_option("display.width", 250)
    o = main()
    miss = o[(o.confidence_level == 1) & ~o.tier.isin(["A", "B"])]
    print("\nDPAC solid black holes Arm B did not keep:")
    print(miss[["gaia_black_hole_name", "source_id", "solution_type", "special_solution_flag", "period",
                "phot_g_mean_mag", "parallax", "m2", "arm_b"]].to_string(index=False))

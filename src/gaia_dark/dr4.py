"""DR4 test of the M2 v2.2 shortlist, as frozen in DR4_PLAN.md (sha256 in comms/log.md).

Release day:       uv run python -m gaia_dark.dr4
Rehearsal on DR3:  uv run python -m gaia_dark.dr4 dr3
"""
import sys
from types import SimpleNamespace

import numpy as np
import pandas as pd

from gaia_dark.m1 import BH1, BH2, RESULTS, photocentre_a0
from gaia_dark.m2 import M2_CUT, T_BASE, TAP, _tap, a0_grad, cos_incl, f_lower, p_low

BH3 = 4318465066420528000
RANK19 = 4467000291193143808
NAMES = {BH1: "Gaia BH1", BH2: "Gaia BH2", RANK19: "rank 19", BH3: "Gaia BH3"}
BH2_P_SPEC = 1277.0  # d, El-Badry+2023b (DR4_PLAN.md predictions)
T_DR4 = 2005.0  # d, 25 Jul 2014 - 20 Jan 2020 (66 months)

# ponytail: DR4 schema and column names are DR3's by analogy (draft data model not read).
# Check them against the archive on release day; a missing column stops the run.
REL = {
    "dr4": dict(tap="https://gea.esac.esa.int/tap-server/tap", schema="gaiadr4", T=T_DR4),
    "dr3": dict(tap=TAP, schema="gaiadr3", T=T_BASE),  # rehearsal: DR3 plays DR4, ids need no match
}
ORBIT = {"nss_solution_type": "solution_type", "parallax": "parallax", "parallax_error": "parallax_error",
         "period": "period_d", "period_error": "e_Per", "eccentricity": "ecc",
         "a_thiele_innes": "A", "a_thiele_innes_error": "e_ATI", "b_thiele_innes": "B",
         "b_thiele_innes_error": "e_BTI", "f_thiele_innes": "F", "f_thiele_innes_error": "e_FTI",
         "g_thiele_innes": "G", "g_thiele_innes_error": "e_GTI", "semi_amplitude_primary": "K1"}


def pick_match(nb: pd.DataFrame) -> dict:
    """DR3 id -> DR4 id: nearest listed neighbour, rejected if |dG| > 0.3 mag (DR4_PLAN.md Inputs)."""
    best = nb.sort_values("angular_distance").groupby("dr3_source_id").head(1)
    best = best[best.magnitude_difference.abs() <= 0.3]
    return dict(zip(best.dr3_source_id, best.dr4_source_id))


def assess(o, ruwe, rv_amp, rv_n, P3, T, rng):
    """Verdict for one star (DR4_PLAN.md Verdict). o: dict of orbit values (ORBIT names) or None."""
    if o is None:
        return ("REFUTED" if ruwe < 1.4 else "UNTESTABLE"), {}
    a0 = photocentre_a0(o["A"], o["B"], o["F"], o["G"])
    # No correlations: there is no a0 error to check the corr_vec layout against (Method).
    r = SimpleNamespace(**o, a0_mas=a0, corr_vec="")
    r.e_amaj = float(np.sqrt(np.sum(a0_grad(r) ** 2)))  # linearised, uncorrelated
    f = (a0 / r.parallax) ** 3 / (r.period_d / 365.25) ** 2
    m2 = f_lower(r, rng)  # M1_lo = 0, so M2_min = f_lo
    sin_i = np.sqrt(1 - np.clip(cos_incl(r.A, r.B, r.F, r.G, a0), -1, 1) ** 2)
    two_k = 2 * 2 * np.pi * 4.7405 * (a0 / r.parallax) * sin_i / (r.period_d / 365.25 * np.sqrt(1 - r.ecc**2))
    testable = pd.notna(rv_amp) and pd.notna(rv_n) and rv_n >= 2
    pl = p_low(r.period_d, r.ecc, int(rv_n), rv_amp / two_k, T=T) if testable else np.nan
    p_ok = pd.isna(P3) or abs(r.period_d - P3) / P3 < (0.10 if P3 < T_BASE else 0.25)
    ok = p_ok and m2 > M2_CUT and not pl < 0.01
    return ("CONFIRMED" if ok else "REFUTED"), dict(
        solution_type=r.solution_type, P4=r.period_d, e4=r.ecc, a0_mas=a0, parallax=r.parallax, f=f,
        M2_min=m2, period_ok=p_ok, two_K_pred=two_k, rv_ratio=rv_amp / two_k if testable else np.nan, p_low=pl)


def main(rel: str = "dr4") -> None:
    c = REL[rel]
    q = lambda sql: _tap(sql, sync=True, url=c["tap"])  # noqa: E731
    ids3 = list(NAMES)
    if rel == "dr3":
        match = {i: i for i in ids3}
    else:
        nb = q("SELECT dr3_source_id, dr4_source_id, angular_distance, magnitude_difference FROM "
               f"{c['schema']}.dr3_neighbourhood WHERE dr3_source_id IN ({','.join(map(str, ids3))})")
        match = pick_match(nb)
    ids4 = ",".join(map(str, match.values()))
    orb = q(f"SELECT source_id, {', '.join(ORBIT)} FROM {c['schema']}.nss_two_body_orbit "
            f"WHERE source_id IN ({ids4})").rename(columns=ORBIT)
    orb = orb[orb.A.notna()]  # astrometric elements present
    # ponytail: Thiele-Innes only; if DR4 gives Campbell elements, use a0 and its error (Method).
    orb = orb.sort_values("K1", key=lambda s: s.isna()).groupby("source_id").head(1)  # prefer astro+spectro
    src = q(f"SELECT source_id, ruwe, rv_amplitude_robust, rv_nb_transits FROM {c['schema']}.gaia_source "
            f"WHERE source_id IN ({ids4})").set_index("source_id")
    P3 = pd.read_csv(RESULTS / "m2_candidates.csv").set_index("source_id").period_d  # frozen v2.2 output

    rng, rows = np.random.default_rng(2), []
    for i3 in ids3:
        i4 = match.get(i3)
        row = dict(name=NAMES[i3], dr3_source_id=i3, source_id=i4, P3=P3.get(i3, np.nan))
        if i4 is None:
            rows.append(row | dict(verdict="UNTESTABLE", reason="unmatched"))
            continue
        s = src.loc[i4]
        o = orb[orb.source_id == i4]
        o = o.drop(columns="source_id").iloc[0].to_dict() if len(o) else None
        v, nums = assess(o, s.ruwe, s.rv_amplitude_robust, s.rv_nb_transits, row["P3"], c["T"], rng)
        if i3 == BH3 and o is None:
            v = "UNTESTABLE"  # BH3's prediction row: no orbit -> untestable, whatever the RUWE
        row |= dict(verdict=v, ruwe=s.ruwe, rv_amp=s.rv_amplitude_robust, rv_n=s.rv_nb_transits, **nums)
        if i3 == BH2 and o is not None:
            row["P4_nearer_spec"] = abs(nums["P4"] - BH2_P_SPEC) < abs(nums["P4"] - row["P3"])
        rows.append(row)
    out = pd.DataFrame(rows)
    name = "dr4_verdicts.csv" if rel == "dr4" else "dr4_rehearsal_dr3.csv"
    out.to_csv(RESULTS / name, index=False)
    print(out.drop(columns=["source_id"]).to_string(index=False, float_format=lambda x: f"{x:.4g}"))

    try:  # reported, not used (Inputs)
        m = q(f"SELECT * FROM {c['schema']}.nss_masses WHERE source_id IN ({ids4})")
        m.to_csv(RESULTS / name.replace(".csv", "_nss_masses.csv"), index=False)
        print(f"nss_masses: {len(m)} rows saved")
    except Exception as e:  # noqa: BLE001
        print(f"nss_masses not read: {str(e)[:120]}")


def _selfcheck() -> None:
    nb = pd.DataFrame(dict(dr3_source_id=[1, 1, 2], dr4_source_id=[10, 11, 20],
                           angular_distance=[0.5, 0.1, 0.2], magnitude_difference=[0.0, 0.1, 0.5]))
    assert pick_match(nb) == {1: 11}  # nearest kept; star 2 rejected on |dG|
    rng = np.random.default_rng(0)
    assert assess(None, 1.0, np.nan, np.nan, 500.0, T_DR4, rng)[0] == "REFUTED"
    assert assess(None, 2.0, np.nan, np.nan, 500.0, T_DR4, rng)[0] == "UNTESTABLE"
    o = dict(solution_type="Orbital", parallax=2.1, parallax_error=0.02, period_d=185.8, e_Per=0.3, ecc=0.45,
             A=2.0, e_ATI=0.05, B=1.5, e_BTI=0.05, F=-1.0, e_FTI=0.05, G=1.8, e_GTI=0.05, K1=np.nan)
    v, n = assess(o, 7.6, np.nan, 21, 185.8, T_DR4, rng)
    assert v == "CONFIRMED" and n["M2_min"] > 3, (v, n)
    assert assess(o, 7.6, np.nan, 21, 150.0, T_DR4, rng)[0] == "REFUTED"  # period off by 24% (> 10%)
    assert assess(o, 7.6, 1.0, 30, 185.8, T_DR4, rng)[0] == "REFUTED"  # RV range far below 2K


if __name__ == "__main__":
    _selfcheck()
    main(*sys.argv[1:])

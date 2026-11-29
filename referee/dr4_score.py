"""Referee's independent DR4 scorer for DR4_PLAN.md (four stars: BH1, BH2, rank 19, BH3).

Built from the ESA DR4 *draft* data model (gaia-dr4-prerelease-draft-data-model, dated 20 May 2026,
section 10.8, bit_index tables), not from src/gaia_dark/dr4.py. Stdlib only.

Release-day inputs, fetched by the referee into one directory (gaiadr4 schema, ESA or ARI TAP):
  match.csv  SELECT source_id, dr3_source_id, angular_distance, magnitude_difference
             FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id IN (<the four DR3 ids>)
  nss.csv    SELECT source_id, solution_type, bit_index, period, period_error, eccentricity,
             inclination, parallax, parallax_error, semi_major_axis, semi_major_axis_error,
             a_thiele_innes, b_thiele_innes, f_thiele_innes, g_thiele_innes, a_thiele_innes_error,
             b_thiele_innes_error, f_thiele_innes_error, g_thiele_innes_error, significance, correlations
             FROM gaiadr4.nss_two_body_orbit WHERE source_id IN (<matched DR4 ids>)
  gs.csv     SELECT source_id, ruwe FROM gaiadr4.all_source_astrometry WHERE source_id IN (...)
             (single-star AGIS fit; gaia_source.ruwe is null when the astrometry comes from an NSS model)
  rvs.csv    SELECT source_id, rv_amplitude_robust, rv_nb_stat_transits_robust FROM gaiadr4.all_source_rvs ...
             (the DR3 pair was rv_amplitude_robust + rv_nb_transits)
Run: python3 -I referee/dr4_score.py <dir>     Self-check: python3 -I referee/dr4_score.py
"""
import csv
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from rv_range_mc import p_low  # noqa: E402

T3, T4 = 1038.0, 2005.0  # d, DR3 and DR4 spans
STARS = {  # DR3 source_id: (name, P3 in d from referee/data/nss.csv, or None)
    4373465352415301632: ("BH1", 185.7656578920495),
    5870569352746779008: ("BH2", 1352.2889370485916),
    4467000291193143808: ("rank 19", 1647.577972447332),
    4318465066420528000: ("BH3", None),
}
# Clarification 2.4 (A1 set) mapped to DR4 types; the re-frozen plan must confirm this set.
ORBIT_TYPES = ("AstroSpectroSB1", "Orbital")  # preference order: combined solution first
# Campbell positions in `correlations` (data model 10.8, bit_index tables): parallax, a0, period.
CAMPBELL = {"Orbital": (2, 5, 10), "OrbitalPoorlyConstrained": (2, 5, 10), "AstroSpectroSB1": (2, 5, 12)}


def num(r, k):
    v = r.get(k, "")
    return float(v) if v not in ("", "null", "NaN", "nan", None) else math.nan


def ci(i, j):  # column-major upper triangle without diagonal (data model, field `correlations`)
    i, j = min(i, j), max(i, j)
    return j * (j - 1) // 2 + i


def f_lo(mu, sd, R, N=20000, seed=1):
    """2.275th percentile of (a0/plx)^3/P_yr^2 over MVN draws of (plx, a0, P) with correlation R."""
    L = [[0.0] * 3 for _ in range(3)]  # Cholesky of R
    for i in range(3):
        for j in range(i + 1):
            s = R[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = math.sqrt(max(s, 1e-12)) if i == j else s / L[j][j]
    rng, fs = random.Random(seed), []
    for _ in range(N):
        z = [rng.gauss(0, 1) for _ in range(3)]
        w, a, p = (mu[i] + sd[i] * sum(L[i][k] * z[k] for k in range(i + 1)) for i in range(3))
        fs.append(0.0 if a <= 0 else math.inf if w <= 0 else (a / w) ** 3 / (p / 365.25) ** 2)
    fs.sort()
    return fs[int(0.02275 * N)]


def orbit_numbers(o):
    """f, f_lo (no corr), f_lo (corr or nan), sin i, source of a0."""
    plx, P, sP = num(o, "parallax"), num(o, "period"), num(o, "period_error")
    a0, sa0, inc = num(o, "semi_major_axis"), num(o, "semi_major_axis_error"), num(o, "inclination")
    src = "campbell"
    if math.isnan(a0):  # ponytail: Thiele-Innes fallback (draft text contradicts its tables); diag-only error
        x = [num(o, c + "_thiele_innes") for c in "abfg"]
        s = [num(o, c + "_thiele_innes_error") for c in "abfg"]
        u, v = sum(t * t for t in x) / 2, x[0] * x[3] - x[1] * x[2]
        a0 = math.sqrt(u + math.sqrt(max((u + v) * (u - v), 0.0)))
        h = 1e-6 * a0
        g = []
        for k in range(4):
            y = list(x)
            y[k] += h
            uu, vv = sum(t * t for t in y) / 2, y[0] * y[3] - y[1] * y[2]
            g.append((math.sqrt(uu + math.sqrt(max((uu + vv) * (uu - vv), 0.0))) - a0) / h)
        sa0 = math.sqrt(sum((gk * sk) ** 2 for gk, sk in zip(g, s)))
        inc, src = math.degrees(math.acos(max(-1.0, min(1.0, v / a0 ** 2)))), "thiele-innes"
    mu, sd = (plx, a0, P), (num(o, "parallax_error"), sa0, sP)
    I3 = [[1.0 if i == j else 0.0 for j in range(3)] for i in range(3)]
    f = (a0 / plx) ** 3 / (P / 365.25) ** 2
    lo = f_lo(mu, sd, I3)
    if src == "campbell" and not math.isnan(num(o, "a_thiele_innes")):
        src = "ambiguous"  # both element sets filled: the correlations layout can't be trusted -> diagonal
    lo_c, pos = math.nan, CAMPBELL.get(o.get("solution_type"))
    if pos and src == "campbell" and o.get("correlations"):
        C = [float(t) if t.lower() not in ("null", "") else math.nan
             for t in re.split(r"[,\s]+", o["correlations"].strip(" {}[]()"))]
        z = lambda x: 0.0 if math.isnan(x) else x  # DR4_PLAN: not-fitted (NaN) counts as uncorrelated
        R = [[1.0 if i == j else z(C[ci(pos[i], pos[j])]) for j in range(3)] for i in range(3)]
        lo_c = f_lo(mu, sd, R)
    return f, lo, lo_c, math.sin(math.radians(inc)), src


def score(dr3_id, match, nss, gs, rvs, use_corr=True):  # DR4_PLAN draft: verdict on correlated f_lo
    name, P3 = STARS[dr3_id]
    out = dict(star=name, dr3_source_id=dr3_id, dr4_source_id="", solution_type="", P3=P3, P4="", f="",
               f_lo="", f_lo_corr="", a0_from="", p_low="", ruwe="", verdict="", note="")
    m = sorted((r for r in match if int(r["dr3_source_id"]) == dr3_id), key=lambda r: num(r, "angular_distance"))
    if not m or abs(num(m[0], "magnitude_difference")) > 0.3:
        return {**out, "verdict": "UNTESTABLE", "note": "UNMATCHED"}
    sid = int(m[0]["source_id"])
    out["dr4_source_id"] = sid
    orbs = [r for r in nss if int(r["source_id"]) == sid and r.get("solution_type") in ORBIT_TYPES]
    orbs.sort(key=lambda r: ORBIT_TYPES.index(r["solution_type"]))
    ruwe = next((num(r, "ruwe") for r in gs if int(r["source_id"]) == sid), math.nan)
    out["ruwe"] = ruwe
    if not orbs:
        if ruwe < 1.4:
            return {**out, "verdict": "REFUTED", "note": "no DR4 orbit, RUWE < 1.4; RUWE rule weaker than stated (rank 19: DR3 RUWE 1.85 at a0 = 7.3 mas)"}
        return {**out, "verdict": "UNTESTABLE", "note": "no DR4 orbit, RUWE >= 1.4 or missing"}
    o = orbs[0]
    f, lo, lo_c, sini, src = orbit_numbers(o)
    P4, e = num(o, "period"), num(o, "eccentricity")
    e = 0.0 if math.isnan(e) else e  # Circular subtype: e not fitted, fixed at 0 (as dr4.py)
    out.update(solution_type=o["solution_type"], P4=P4, f=f, f_lo=lo, f_lo_corr=lo_c, a0_from=src)
    m2_min = lo_c if use_corr and not math.isnan(lo_c) else lo  # M1_lo = 0, so M2_min = f_lo
    fails, loose = [], False
    if P3 is not None and abs(P4 - P3) / P3 >= (0.10 if P3 < T3 else 0.25):
        fails.append("period")
    if not m2_min > 3:  # user decision 2026-11-29: REFUTED on mass needs f <= 3 too
        if f <= 3:
            fails.append("M2_min")
        else:
            loose = True
    rv = next((r for r in rvs if int(r["source_id"]) == sid), {})
    amp, n = num(rv, "rv_amplitude_robust"), num(rv, "rv_nb_stat_transits_robust")
    if not math.isnan(amp) and n >= 2:
        a0, plx = num(o, "semi_major_axis"), num(o, "parallax")
        a0 = a0 if not math.isnan(a0) else (f * (P4 / 365.25) ** 2) ** (1 / 3) * plx
        twoK = 2 * 2 * math.pi * 4.7405 * (a0 / plx) * sini / ((P4 / 365.25) * math.sqrt(1 - e * e))
        if twoK > 0:  # False for NaN (null inclination, Faceon subtype) and for i = 0
            out["p_low"] = p_low(P4, e, int(n), amp / twoK, T=T4)
            if out["p_low"] < 0.01 and amp / twoK < 0.5:  # user decision 2026-11-29: C1 guard
                fails.append("C1")
    notes = [] if not (lo_c == lo_c) or (lo > 3) == (lo_c > 3) else ["f_lo with/without correlations straddle 3"]
    if out["p_low"] == "":
        notes.append("C1 untestable (no RV amplitude or no predicted 2K)")
    if src == "ambiguous":
        notes.append("Campbell and Thiele-Innes both filled; correlations not used")
    if name == "rank 19" and not fails and not loose and f > 33:
        notes.append("orbit reproduced, mass implausible")
    if fails:
        verdict = "REFUTED (" + ", ".join(fails) + ")"
    elif loose:
        verdict = "UNTESTABLE"
        notes.append("orbit too uncertain (f > 3 >= f_lo)")
    else:
        verdict = "CONFIRMED"
    # ponytail: criterion 5 (RV-curve check) not implemented here yet (offer 5)
    return {**out, "verdict": verdict, "note": "; ".join(notes)}


def main(d):
    rd = lambda n: list(csv.DictReader(open(Path(d) / n)))
    match, nss, gs, rvs = rd("match.csv"), rd("nss.csv"), rd("gs.csv"), rd("rvs.csv")
    rows = [score(i, match, nss, gs, rvs) for i in STARS]
    w = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)


def _selfcheck():
    assert [ci(0, 1), ci(0, 2), ci(1, 2), ci(0, 3)] == [0, 1, 2, 3]
    n = 12 * 11 // 2  # Orbital: 12 parameters
    C = ["0"] * n
    C[ci(2, 5)] = "0.3"
    bh1 = dict(source_id="1", solution_type="Orbital", parallax="2.09", parallax_error="0.02",
               semi_major_axis="3.0", semi_major_axis_error="0.03", period="185.6", period_error="0.1",
               eccentricity="0.45", inclination="126", correlations="{" + ",".join(C) + "}")
    f, lo, lo_c, sini, src = orbit_numbers(bh1)
    assert src == "campbell" and abs(f - (3.0 / 2.09) ** 3 / (185.6 / 365.25) ** 2) < 1e-9 and 3 < lo < f
    assert lo_c > lo  # positive plx-a0 correlation narrows a0/plx, so the lower bound rises
    C2 = list(C)
    C2[ci(2, 10)] = "NaN"  # a not-fitted entry: uncorrelated, the rest of the block still used
    assert orbit_numbers({**bh1, "correlations": "[" + " ".join(C2) + "]"})[2] == lo_c  # space-separated too
    assert math.isnan(orbit_numbers({**bh1, "a_thiele_innes": "1.0"})[2])  # ambiguous layout -> no corr
    match = [dict(source_id="1", dr3_source_id="4373465352415301632", angular_distance="1", magnitude_difference="0.01")]
    gs = [dict(source_id="1", ruwe="8")]
    rvs = [dict(source_id="1", rv_amplitude_robust="140", rv_nb_stat_transits_robust="30")]  # 2K here is about 152 km/s
    sc = lambda nss, gs=gs, rvs=rvs, m=match: score(4373465352415301632, m, nss, gs, rvs)["verdict"]
    assert sc([bh1]) == "CONFIRMED"
    assert sc([{**bh1, "period": "250"}]) == "REFUTED (period)"
    assert sc([{**bh1, "semi_major_axis": "1.0"}]).startswith("REFUTED (M2_min")
    lo_rv = [dict(source_id="1", rv_amplitude_robust="1", rv_nb_stat_transits_robust="30")]
    assert sc([bh1], rvs=lo_rv) == "REFUTED (C1)"
    assert sc([{**bh1, "eccentricity": ""}], rvs=lo_rv) == "REFUTED (C1)"  # Circular subtype: e = 0, C1 still live
    r = score(4373465352415301632, match, [{**bh1, "inclination": ""}], gs, lo_rv)  # Faceon: no sin i
    assert r["verdict"] == "CONFIRMED" and r["p_low"] == "" and "C1 untestable" in r["note"]
    # C1 guard: ratio 0.82 at n = 60 has p_low < 0.01 but ratio >= 0.5, so it passes
    assert sc([bh1], rvs=[dict(source_id="1", rv_amplitude_robust="125", rv_nb_stat_transits_robust="60")]) == "CONFIRMED"
    assert sc([{**bh1, "semi_major_axis_error": "0.75"}]) == "UNTESTABLE"  # f 11.5 > 3 >= f_lo: too uncertain
    assert sc([{**bh1, "solution_type": "OrbitalAlternative"}]) == "UNTESTABLE"  # not counted, RUWE 8
    assert sc([], gs=[dict(source_id="1", ruwe="1.1")]) == "REFUTED"
    assert sc([bh1], m=[{**match[0], "magnitude_difference": "0.5"}]) == "UNTESTABLE"
    print("selfcheck ok")


if __name__ == "__main__":
    main(sys.argv[1]) if len(sys.argv) > 1 else _selfcheck()

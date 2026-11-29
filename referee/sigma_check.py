"""Referee re-check of the main agent's sigma(a0) claim (DR4 review point 3), on DR3 data.

Input: referee/data/sigma/nss_f05.csv (ARI DR3 TAP, astrometric orbits pre-filtered so that
f > 0.5 is possible). VizieR (e_amaj) was unreachable, so the reference error is DR3's own
`significance` = a0 / sigma(a0); the check is whether my correlated sigma reproduces it.
Run: python3 -I referee/sigma_check.py
"""
import csv
import math
import random
import sys
from pathlib import Path

PAR, ABFG = 2, (5, 6, 7, 8)  # DR3 corr_vec positions (ra, dec, parallax, pmra, pmdec, A, B, F, G, ...)
TIER_B = {4373465352415301632: "BH1", 5870569352746779008: "BH2", 4467000291193143808: "rank 19"}


def ci(i, j):  # column-major upper triangle, no diagonal: C[0]=(0,1), C[1]=(0,2), C[2]=(1,2), ...
    i, j = min(i, j), max(i, j)
    return j * (j - 1) // 2 + i


def a0_ti(A, B, F, G):
    u, v = (A * A + B * B + F * F + G * G) / 2, A * G - B * F
    return math.sqrt(u + math.sqrt(max((u + v) * (u - v), 0.0)))


def grad(x):
    g = []
    for k in range(4):
        h = 1e-6 * max(abs(x[k]), 1e-3)
        p, m = list(x), list(x)
        p[k] += h
        m[k] -= h
        g.append((a0_ti(*p) - a0_ti(*m)) / (2 * h))
    return g


def f_lo(plx, splx, a0, sa0, P, sP, rho, N=20000, seed=1):
    rng, fs = random.Random(seed), []
    for _ in range(N):
        z1, z2 = rng.gauss(0, 1), rng.gauss(0, 1)
        w = plx + splx * z1
        a = a0 + sa0 * (rho * z1 + math.sqrt(1 - rho * rho) * z2)
        p = (P + sP * rng.gauss(0, 1)) / 365.25
        fs.append(0.0 if a <= 0 else math.inf if w <= 0 else (a / w) ** 3 / p ** 2)
    fs.sort()
    return fs[int(0.02275 * N)]


def main(path):
    rows, stars = {}, {}
    for r in csv.DictReader(open(path)):
        if not all(r[c + "_thiele_innes_error"] for c in "abfg"):
            continue  # ponytail: rows without errors can't be checked
        x = [float(r[c + "_thiele_innes"]) for c in "abfg"]
        s = [float(r[c + "_thiele_innes_error"]) for c in "abfg"]
        plx, P = float(r["parallax"]), float(r["period"])
        a0 = a0_ti(*x)
        f = (a0 / plx) ** 3 / (P / 365.25) ** 2
        if f <= 0.5 or not r["corr_vec"]:
            continue
        C = [float(t) for t in r["corr_vec"].strip("{}").split(",")]
        gs = [gk * sk for gk, sk in zip(grad(x), s)]  # gradient in sigma units
        R = lambda i, j: 1.0 if i == j else C[ci(i, j)]
        var = sum(gs[a] * gs[b] * R(ABFG[a], ABFG[b]) for a in range(4) for b in range(4))
        s_corr, s_diag = math.sqrt(var), math.sqrt(sum(g * g for g in gs))
        rho = sum(R(PAR, ABFG[k]) * gs[k] for k in range(4)) / s_corr
        sig = float(r["significance"])
        rows.setdefault(r["nss_solution_type"], []).append((s_diag / s_corr, abs(a0 / s_corr / sig - 1)))
        sid = int(r["source_id"])
        if sid in TIER_B:
            stars[sid] = (plx, float(r["parallax_error"]), a0, s_corr, s_diag, P, float(r["period_error"]), rho, f)

    print("type                      n   sig-check max|a0/s_corr/significance-1|   s_diag/s_corr p10/p50/p90   frac<1")
    for t, v in sorted(rows.items()):
        q = sorted(a for a, _ in v)
        pc = lambda p: q[min(int(p * len(q)), len(q) - 1)]
        print(f"{t:24s} {len(v):4d}   {max(b for _, b in v):.1e}   {pc(.1):.2f} / {pc(.5):.2f} / {pc(.9):.2f}   {sum(a < 1 for a in q) / len(q):.0%}")
    print("\nstar      f      s_diag/s_corr  rho(plx,a0)  f_lo: diag,no-rho  corr,no-rho  corr+rho")
    for sid, (plx, splx, a0, sc, sd, P, sP, rho, f) in stars.items():
        lo = [f_lo(plx, splx, a0, sd, P, sP, 0.0), f_lo(plx, splx, a0, sc, P, sP, 0.0), f_lo(plx, splx, a0, sc, P, sP, rho)]
        print(f"{TIER_B[sid]:8s} {f:6.1f}   {sd / sc:.2f}          {rho:+.2f}        {lo[0]:6.2f}        {lo[1]:6.2f}      {lo[2]:6.2f}")


if __name__ == "__main__":
    assert [ci(0, 1), ci(0, 2), ci(1, 2), ci(0, 3), ci(2, 3)] == [0, 1, 2, 3, 5]  # data-model layout
    assert abs(a0_ti(1, 0, 0, 1) - 1) < 1e-12  # face-on circle, a0 = 1
    main(sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).parent / "data/sigma/nss_f05.csv"))

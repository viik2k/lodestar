"""Referee pre-release checks for offers 7 and 8 (no DR4 data). Stdlib.

1. BH1 C1 risk: p_low on a BH1-like orbit (P 185.8 d, e 0.45, T = 2005 d) over observed/predicted 2K and n.
2. Partial orbit (P > T): f_lo/f against a0 significance when a0 and P move together along
   a0 ~ P^2 (fixed curvature), with and without that correlation. Generic; uses no BH3 numbers.
Run: python3 -I referee/prior_checks.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from dr4_score import f_lo  # noqa: E402
from rv_range_mc import p_low  # noqa: E402

ns = (15, 20, 30, 40, 60)
print("1. BH1-like p_low, T = 2005 d\nratio " + "".join(f"  n={n:<5d}" for n in ns))
for ratio in (0.70, 0.75, 0.80, 0.85, 0.90):
    print(f"{ratio:.2f} " + "".join(f"  {p_low(185.8, 0.45, n, ratio, T=2005.0, N=20000):.4f} " for n in ns))

print("\n2. f_lo/f with sigma(plx)/plx = 4%, sigma(ln P) = sigma(ln a0)/2; min f for f_lo > 3 in brackets")
print("a0/sigma(a0)  rho(a0,P)=0.95   rho=0")
mu = (1.0, 10.0, 3000.0)
f = (mu[1] / mu[0]) ** 3 / (mu[2] / 365.25) ** 2
R = lambda r: [[1, 0, 0], [0, 1, r], [0, r, 1]]
for sig in (5, 7, 10, 15, 20, 30):
    sd = (0.04, mu[1] / sig, mu[2] / sig / 2)
    q = [f_lo(mu, sd, R(r)) / f for r in (0.95, 0.0)]
    print(f"{sig:>6d}        " + "   ".join(f"{x:.3f} ({3 / x:5.1f})" for x in q))

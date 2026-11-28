"""How often does a REAL Keplerian orbit show a small Gaia RV range?

Model: n epochs uniform in [0, T], random periastron time and omega, no noise.
Noise widens the range; clustered Gaia transits narrow the effective n. So the numbers
are a rough guide, and real false-reject rates are probably higher than shown.

p_low(P, e, n, ratio) = probability that range / (2K) <= ratio for a real orbit.
Run: python3 -I referee/rv_range_mc.py
"""
import math
import random

T_DR3 = 1038.0  # d, DR3 baseline


def _v(t, P, e, w, tp):
    M = 2 * math.pi * (((t - tp) / P) % 1.0)
    E = M if e < 0.8 else math.pi
    for _ in range(50):
        E -= (E - e * math.sin(E) - M) / (1 - e * math.cos(E))
    nu = 2 * math.atan2(math.sqrt(1 + e) * math.sin(E / 2), math.sqrt(1 - e) * math.cos(E / 2))
    return math.cos(nu + w) + e * math.cos(w)  # units of K


def p_low(P, e, n, ratio, T=T_DR3, N=20000, seed=1):
    rng = random.Random(seed)
    bad = 0
    for _ in range(N):
        w, tp = rng.uniform(0, 2 * math.pi), rng.uniform(0, P)
        vs = [_v(rng.uniform(0, T), P, e, w, tp) for _ in range(n)]
        bad += (max(vs) - min(vs)) / 2 <= ratio
    return bad / N


if __name__ == "__main__":
    assert p_low(100, 0.0, 30, 0.5, N=2000) < 0.01  # well-sampled circular orbit: never < K
    print("P(range < K) = p_low(ratio=0.5)")
    for PT in (0.5, 1.0, 1.5, 2.0, 3.0):
        for e in (0.0, 0.3, 0.6):
            row = "  ".join(f"n={n}:{p_low(PT * T_DR3, e, n, 0.5, N=4000):.3f}" for n in (3, 5, 8, 12, 20, 30))
            print(f"P/T={PT} e={e}: {row}")

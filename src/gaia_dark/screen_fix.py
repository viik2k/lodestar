"""EXPLORATORY: redo the 5 % sample's tail for the 33 chunks ESA cut at 50,000 rows (EXPLORE_SCREEN.md, Correction).

For each capped chunk: a server-side COUNT(*) and the z_pm >= 5, dv_t > 10 km/s tail, which is all BH3's rank needs.
Run: uv run python -m gaia_dark.screen_fix
"""
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

from gaia_dark.dr4 import BH3
from gaia_dark.m1 import DATA, RESULTS
from gaia_dark.screen import (FRAC, N_CHUNKS, QUERY, ROW_CAP, SCALE, SID_MAX, _poisson_hi, _poisson_lo, cached_ok, bh,
                              score)
from gaia_dark.screen_full import QA, _cached, _cut

COUNT = "SELECT COUNT(*) AS n " + QUERY[QUERY.index("FROM"):]


def main() -> None:
    width = SID_MAX // FRAC
    starts = [int(s) for s in (np.arange(N_CHUNKS) * (SID_MAX // N_CHUNKS)).astype(np.int64)]
    path = {s: DATA / "explore_screen_chunks" / f"{s}_{s + width}.csv" for s in starts}
    bad = [s for s in starts if not cached_ok(path[s])]

    def one(s):  # _cached splits on failure; the parts of a COUNT add up
        return (_cached("cnt", COUNT, s, s + width).n.sum(),
                score(_cached("Afix", QA + _cut("d3.parallax"), s, s + width).assign(chunk=s)))
    with ThreadPoolExecutor(4) as ex:
        got = list(ex.map(one, bad))
    good = [score(pd.read_csv(path[s])).assign(chunk=s) for s in starts if s not in bad]
    s3 = bh().set_index("source_id").score[BH3]
    n = sum(map(len, good)) + int(sum(g[0] for g in got))
    # control: in the capped chunks, the old 50,000 rows must be a subset of the new tail
    for s, (_, t) in zip(bad, got):
        old = score(pd.read_csv(path[s]))
        assert set(old.source_id[(old.score > 10.001)]) <= set(t.source_id), s
    tail = pd.concat([g[g.score > s3] for g in good] + [t[t.score > s3] for _, t in got], ignore_index=True)
    k, kc = len(tail), int((tail.ruwe4 <= 30).sum())
    print(f"capped chunks {len(bad)}: held {len(bad) * ROW_CAP:,} rows, really {sum(int(g[0]) for g in got):,}")
    print(f"sample {n:,} stars; above BH3: {k} (top {k / n:.5%}); full sky ~{k * SCALE:.0f} "
          f"(95 %: {_poisson_lo(k) * SCALE:.0f}-{_poisson_hi(k) * SCALE:.0f}); DR4 RUWE <= 30: {kc} -> ~{kc * SCALE:.0f}")
    tail.sort_values("score", ascending=False).to_csv(RESULTS / "explore_screen_tail_fixed.csv", index=False)


if __name__ == "__main__":
    main()

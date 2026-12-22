"""EXPLORATORY (ROADMAP.md §4.1): the cheap DR3 -> DR4 proper-motion screen, full sky.

Plan written first, in EXPLORE_SCREEN.md § Full-sky run (commit 5f794b1). Imports screen.py / dr4.py and changes
nothing in them. Run: uv run python -m gaia_dark.screen_full
"""
from concurrent.futures import ThreadPoolExecutor

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from gaia_dark.dr4 import BH3, NAMES, _q, pick_match
from gaia_dark.m1 import BH1, BH2, DATA, PLOTS, RESULTS
from gaia_dark.screen import SID_MAX, Z_MIN, cached_ok, q_all, score

N_CHUNKS, DV_MIN, RUWE_BROKEN = 500, 10.0, 30.0
CACHE = DATA / "explore_screen_full_chunks"
NSS = ("gaiadr3.nss_two_body_orbit", "gaiadr3.nss_acceleration_astro")
NSS4 = ("nss_two_body_orbit", "nss_acceleration_astro", "bh_two_body_orbit", "nss_multiple_orbits",
        "nss_two_body_orbit_supp", "nss_acceleration_astro_supp", "nss_multiple_orbits_supp")

COLS = """d3.source_id, nb.source_id AS dr4_id, d3.phot_g_mean_mag AS g, {plx} AS plx, {poe} AS poe, d3.ruwe AS ruwe3,
 d3.pmra AS pmra3, d3.pmra_error AS pmra_e3, d3.pmdec AS pmdec3, d3.pmdec_error AS pmdec_e3,
 a.ruwe AS ruwe4, a.pmra AS pmra4, a.pmra_error AS pmra_e4, a.pmdec AS pmdec4, a.pmdec_error AS pmdec_e4"""
JOIN = """JOIN gaiadr4.dr3_neighbourhood AS nb ON nb.dr3_source_id = d3.source_id
JOIN gaiadr4.all_source_astrometry AS a ON a.source_id = nb.source_id
WHERE nb.probable_match = 'true' AND a.pmra IS NOT NULL"""


def _cut(plx: str) -> str:  # the plan's pre-filter: z_pm >= 5 and dv_t > 10 km/s, for this pair and this parallax
    dra, ddec = "(a.pmra - d3.pmra)", "(a.pmdec - d3.pmdec)"
    z2 = (f"POWER({dra},2)/(POWER(d3.pmra_error,2)+POWER(a.pmra_error,2)) + "
          f"POWER({ddec},2)/(POWER(d3.pmdec_error,2)+POWER(a.pmdec_error,2))")
    return f" AND {z2} >= {Z_MIN**2} AND 4.74047*SQRT(POWER({dra},2)+POWER({ddec},2)) > {DV_MIN} * {plx}"


QA = (f"SELECT {COLS.format(plx='d3.parallax', poe='d3.parallax_over_error')} FROM gaiadr3.gaia_source AS d3 {JOIN}"
      " AND d3.parallax_over_error > 10")
QB = ("SELECT " + COLS.format(plx="n.parallax", poe="n.parallax/n.parallax_error") + ", '{t}' AS nss3 FROM {t} AS n"
      " JOIN gaiadr3.gaia_source AS d3 ON d3.source_id = n.source_id " + JOIN + " AND n.parallax/n.parallax_error > 10")


def _cached(name: str, sql: str, lo: int, hi: int) -> pd.DataFrame:
    """One source_id range. ESA aborts anonymous jobs at 60 s: halve on failure (screen.py's pattern)."""
    path = CACHE / f"{name}_{lo}_{hi}.csv"
    if cached_ok(path):
        return pd.read_csv(path)
    try:
        d = q_all(sql + f" AND d3.source_id BETWEEN {lo} AND {hi}")
    except Exception as e:  # noqa: BLE001
        if hi - lo < 10**13:
            raise
        print(f"  {name} {lo}-{hi}: {str(e)[:80]}; splitting", flush=True)
        mid = (lo + hi) // 2
        d = pd.concat([_cached(name, sql, lo, mid), _cached(name, sql, mid + 1, hi)])
    CACHE.mkdir(parents=True, exist_ok=True)
    d.to_csv(path, index=False)
    return d


def _sweep(name: str, sql: str, n: int) -> pd.DataFrame:
    edges = np.linspace(0, SID_MAX, n + 1, dtype=np.int64)
    done = [0]

    def one(i):
        d = _cached(name, sql, int(edges[i]) + (i > 0), int(edges[i + 1]))
        done[0] += 1
        if done[0] % 25 == 0:
            print(f"  {name}: {done[0]}/{n} chunks", flush=True)
        return d
    with ThreadPoolExecutor(4) as ex:  # ponytail: 4 parallel ESA jobs, as screen.py
        return pd.concat(list(ex.map(one, range(n))), ignore_index=True)


def nss_ids() -> set:
    """Every DR3 star in population B (astrometric NSS solution with NSS parallax/error > 10)."""
    ids = [_sweep(f"ids{i}", f"SELECT d3.source_id FROM {t} AS d3 WHERE d3.parallax/d3.parallax_error > 10", 20)
           for i, t in enumerate(NSS)]
    return set(pd.concat(ids).source_id)


def neighbours(ids) -> pd.DataFrame:
    """All dr3_neighbourhood rows for these DR3 stars (for the frozen pick_match)."""
    path = DATA / "explore_screen_full_nb.csv"
    have = pd.read_csv(path) if path.exists() else pd.DataFrame(columns=["dr3_source_id"])
    todo = sorted(set(ids) - set(have.dr3_source_id))
    parts = [have] + [_q("SELECT dr3_source_id, source_id, angular_distance, magnitude_difference FROM "
                         f"gaiadr4.dr3_neighbourhood WHERE dr3_source_id IN ({','.join(map(str, todo[i:i + 500]))})",
                         sync=False) for i in range(0, len(todo), 500)]
    nb = pd.concat(parts, ignore_index=True)
    nb.to_csv(path, index=False)
    return nb


def combine(a: pd.DataFrame, b: pd.DataFrame, bset: set) -> tuple[pd.DataFrame, int]:
    """Population A ∪ B with B's parallax winning, then one DR4 match per star by pick_match."""
    a = a[~a.source_id.isin(bset)].assign(nss3="")
    b = b.sort_values("poe", ascending=False).drop_duplicates(["source_id", "dr4_id"])
    d = pd.concat([a, b], ignore_index=True)
    pick = pick_match(neighbours(d.source_id.unique()))
    keep = d.dr4_id == d.source_id.map(pick)
    lost = d.source_id.nunique() - d[keep].source_id.nunique()
    d = score(d[keep].copy())
    d["dr4_broken"] = d.ruwe4 > RUWE_BROKEN
    return d, lost


def bh_rows(bset: set) -> pd.DataFrame:
    """The three known BHs through the same pipeline, without the pre-filter or the parallax cuts."""
    ids = ",".join(str(s) for s in (BH1, BH2, BH3))
    path = DATA / "explore_screen_full_bh.csv"
    if not path.exists():
        qa = QA.replace(" AND d3.parallax_over_error > 10", "")
        qb = [QB.format(t=t).replace(" AND n.parallax/n.parallax_error > 10", "") for t in NSS]
        pd.concat([_q(qa + f" AND d3.source_id IN ({ids})").assign(nss3="")]
                  + [_q(q + f" AND d3.source_id IN ({ids})") for q in qb]).to_csv(path, index=False)
    d = pd.read_csv(path).fillna({"nss3": ""})
    a, b = d[d.nss3 == ""], d[(d.nss3 != "") & (d.poe > 10)]
    out, _ = combine(a, b, bset & set(b.source_id))
    return out


def dr4_nss(ids) -> pd.DataFrame:
    """DR4 source id -> which DR4 orbit/acceleration tables list it ('' = none)."""
    ids = sorted(set(int(i) for i in ids))
    hit = {i: [] for i in ids}
    for t in NSS4:
        for k in range(0, len(ids), 500):
            r = _q(f"SELECT DISTINCT source_id FROM gaiadr4.{t} WHERE source_id IN ({','.join(map(str, ids[k:k + 500]))})")
            for s in r.source_id:
                hit[int(s)].append(t)
    return pd.Series({k: " ".join(v) for k, v in hit.items()}, name="dr4_nss")


def excess_noise(ids) -> pd.Series:
    """DR4 source id -> astrometric_excess_noise (mas)."""
    ids = sorted(set(int(i) for i in ids))
    r = pd.concat([_q("SELECT source_id, astrometric_excess_noise AS n4 FROM gaiadr4.all_source_astrometry WHERE "
                      f"source_id IN ({','.join(map(str, ids[k:k + 500]))})", sync=False)
                   for k in range(0, len(ids), 500)])
    return r.set_index("source_id").n4


def orbit_like(d: pd.DataFrame) -> pd.Series:
    """EXPLORE_SCREEN.md, second amendment: DR3 already disturbed, and residual / PM change as an orbit makes it."""
    ratio = d.n4 / np.hypot(d.pmra4 - d.pmra3, d.pmdec4 - d.pmdec3)
    return (d.ruwe3 >= 1.4) & ratio.between(0.3, 0.9)


def main() -> None:
    bset = nss_ids()
    a = _sweep("A", QA + _cut("d3.parallax"), N_CHUNKS)
    b = pd.concat([_sweep(f"B{i}", QB.format(t=t) + _cut("n.parallax"), 20) for i, t in enumerate(NSS)])
    print(f"population B: {len(bset)} stars; pre-filtered pairs A {len(a)}, B {len(b)}", flush=True)
    d, lost = combine(a, b, bset)
    bh = bh_rows(bset)
    assert BH3 in set(bh.source_id), bh
    s3 = bh.set_index("source_id").score[BH3]
    assert BH3 in set(d.source_id) and np.isclose(d.set_index("source_id").score[BH3], s3), "BH3 lost: run broken"
    d["rank_raw"] = d.score.rank(ascending=False, method="min").astype(int)
    c = d[~d.dr4_broken]
    d["rank_clean"] = c.score.rank(ascending=False, method="min").reindex(d.index)
    top = d[(d.score > s3)]
    nss = dr4_nss(top.dr4_id)
    d["dr4_nss"] = d.dr4_id.map(nss)
    d["n4"] = d.dr4_id.map(excess_noise(pd.concat([top.dr4_id, d.dr4_id[d.source_id == BH3]])))  # down to BH3 only
    d["orbit_like"] = orbit_like(d)
    assert d.orbit_like[d.source_id == BH3].all(), "BH3 fails its own filter"
    ol = d[d.orbit_like & (d.score > s3)]
    print(f"orbit-like above BH3: {len(ol)}; with no DR4 NSS solution: {(ol.dr4_nss == '').sum()}")
    d.sort_values("score", ascending=False).to_csv(RESULTS / "explore_screen_full.csv", index=False)

    rows = []
    for r in bh.itertuples(index=False):
        raw, clean = int((d.score > r.score).sum()), int((c.score > r.score).sum())
        rows.append(dict(name=NAMES[r.source_id], source_id=r.source_id, nss3=r.nss3, plx=r.plx, poe=r.poe,
                         ruwe3=r.ruwe3, ruwe4=r.ruwe4, z_pm=r.z_pm, dv_t=r.dv_t, score=r.score,
                         above_raw=raw if r.score > DV_MIN else np.nan,
                         above_clean=clean if r.score > DV_MIN else np.nan))
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "explore_screen_full_bh.csv", index=False)
    print(f"stars after match rule: {len(d)} (lost to pick_match: {lost}); dr4_broken: {d.dr4_broken.sum()}")
    print(out.drop(columns=["source_id"]).to_string())
    n_raw, ct = int((d.score > s3).sum()), top[~top.dr4_broken]
    print(f"BH3 raw: {n_raw} above (compare the corrected sample, EXPLORE_SCREEN.md)")
    print(f"BH3 clean: {len(ct)} above; of these, no DR4 NSS solution: "
          f"{(ct.dr4_nss == '').sum()}; raw above with none: {(top.dr4_nss == '').sum()}")
    plot(d, out)


def plot(d: pd.DataFrame, bh: pd.DataFrame) -> None:
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    for sub, lab, col in ((d, "all (raw)", "#257de0"), (d[~d.dr4_broken], "DR4 RUWE ≤ 30 (clean)", "#1baa7d")):
        x = np.sort(sub.score.values)[::-1]
        ax.loglog(x, np.arange(1, len(x) + 1), color=col, lw=2, label=lab)
    for r in bh.itertuples(index=False):
        if r.score > DV_MIN:
            ax.axvline(r.score, color="#f47230" if r.source_id == BH3 else "0.5", lw=1.2, ls="--")
            ax.text(r.score, 1.2, " " + r.name, rotation=90, va="bottom", fontsize=8)
    ax.set_xlabel("Δv_t = 4.74 |μ_DR4 − μ_DR3| / ϖ  (km/s), z_pm ≥ 5")
    ax.set_ylabel("stars scoring at least this")
    ax.set_title("EXPLORATORY: DR3→DR4 proper-motion change, full sky (Δv_t > 10 km/s)", fontsize=10)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout()
    fig.savefig(PLOTS / "explore_screen_full.png", dpi=130)


if __name__ == "__main__":
    main()

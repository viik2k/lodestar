"""EXPLORATORY (ROADMAP.md §3): which of DR3's 168,065 astrometric orbits come back in DR4.

Not pre-registered. Nothing here changes a verdict in comms/log.md. It imports the frozen dr4.py / m1.py
and changes nothing in them. Write-up: EXPLORE_SURVIVAL.md.
Run: uv run python -m gaia_dark.survival
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from gaia_dark.dr4 import BH3, KEEP4, NAMES, RANK19, _q, pick_match
from gaia_dark.m1 import BH1, BH2, DATA, PLOTS, RESULTS, compute, load_orbits
from gaia_dark.m2 import F_FETCH, T_BASE

# One server-side join on ESA (both gaiadr3 and gaiadr4 live there), so no 168k-id upload.
# Every DR4 neighbour of every DR3 Orbital/AstroSpectroSB1 row, with whatever DR4 NSS solutions it has.
QUERY = """
SELECT d3.source_id AS dr3_source_id, d3.nss_solution_type AS st3, g3.ruwe AS ruwe3, g3.phot_g_mean_mag AS g3,
 nb.source_id AS dr4_source_id, nb.angular_distance, nb.magnitude_difference, nb.probable_match,
 a.ruwe AS ruwe4, n4.solution_type AS st4, n4.period AS p4, n4.period_error AS p4_err,
 n4.eccentricity AS e4, n4.significance AS sig4, n4.gof AS gof4, acc.solution_type AS acc4
FROM gaiadr3.nss_two_body_orbit AS d3
JOIN gaiadr3.gaia_source AS g3 ON g3.source_id = d3.source_id
LEFT JOIN gaiadr4.dr3_neighbourhood AS nb ON nb.dr3_source_id = d3.source_id
LEFT JOIN gaiadr4.all_source_astrometry AS a ON a.source_id = nb.source_id
LEFT JOIN gaiadr4.nss_two_body_orbit AS n4 ON n4.source_id = nb.source_id
LEFT JOIN gaiadr4.nss_acceleration_astro AS acc ON acc.source_id = nb.source_id
WHERE d3.nss_solution_type IN ('Orbital', 'AstroSpectroSB1')
"""
RAW = DATA / "explore_survival_raw.csv"
# What happened to each DR3 orbit in DR4, best first. "orbit" = a DR4 Orbital/AstroSpectroSB1 (KEEP4).
OUTCOMES = ["orbit", "other_two_body", "acceleration", "single_star", "no_match"]
BINS = {  # quantity -> bin edges (chosen for readability, before looking at survival)
    "Signi": [5, 10, 15, 20, 30, 50, 100, np.inf],
    "goodness": [-np.inf, 0, 1, 2, 3, 5, 10, np.inf],
    "P_over_T": [0, 0.05, 0.1, 0.25, 0.5, 1, 1.5, 2, np.inf],
    "a0_sig": [0, 5, 10, 20, 50, 100, np.inf],
    "ruwe3": [0, 1.0, 1.4, 2, 4, 8, np.inf],
    "parallax_over_error": [0, 5, 10, 20, 50, 100, np.inf],
}


SID_MAX = 6_917_528_997_577_384_320  # top of the source_id range (HEALPix level-12 index x 2**35)


def _chunk(lo: int, hi: int) -> pd.DataFrame:
    """One source_id range (a patch of sky). ESA aborts anonymous jobs at 60 s, so halve on failure."""
    path = DATA / "explore_survival_chunks" / f"{lo}_{hi}.csv"
    if path.exists():
        return pd.read_csv(path)
    try:
        d = _q(QUERY + f" AND d3.source_id BETWEEN {lo} AND {hi}", sync=False)
    except Exception as e:  # noqa: BLE001  ABORTED (time cap) or an archive hiccup: split and retry
        if hi - lo < 10**14:
            raise
        print(f"  {lo}-{hi}: {str(e)[:80]}; splitting")
        mid = (lo + hi) // 2
        d = pd.concat([_chunk(lo, mid), _chunk(mid + 1, hi)])
    path.parent.mkdir(exist_ok=True)
    d.to_csv(path, index=False)
    return d


def fetch(n: int = 100) -> pd.DataFrame:
    if not RAW.exists():
        edges = np.linspace(0, SID_MAX, n + 1).astype(np.int64)
        parts = [_chunk(int(lo) + (i > 0), int(hi)) for i, (lo, hi) in enumerate(zip(edges[:-1], edges[1:]))]
        pd.concat(parts).to_csv(RAW, index=False)
    raw = pd.read_csv(RAW)
    raw.columns = raw.columns.str.lower()  # ESA upper-cases SOURCE_ID (the release-night bug)
    return raw


def period_ok(p4, p3):
    """Arm A criterion 2 (dr4.assess): within 10% if P3 < the DR3 span, else 25%."""
    return (p4 - p3).abs() / p3 < np.where(p3 < T_BASE, 0.10, 0.25)


def label(raw: pd.DataFrame) -> pd.DataFrame:
    """One row per DR3 orbit (the 168,065), with its DR4 match and outcome."""
    dr3 = compute(load_orbits())
    dr3 = dr3[dr3.solution_type.isin(KEEP4)].copy()
    dr3["P_over_T"] = dr3.period_d / T_BASE
    dr3["a0_sig"] = dr3.a0_mas / dr3.e_amaj
    nb = raw.dropna(subset=["dr4_source_id"]).drop_duplicates(["dr3_source_id", "dr4_source_id"])
    match = pick_match(nb.rename(columns={"dr4_source_id": "source_id"}))  # frozen: nearest, |dG| <= 0.3
    side = raw.drop_duplicates("dr3_source_id")[["dr3_source_id", "ruwe3", "g3"]]
    dr3 = dr3.merge(side, left_on="source_id", right_on="dr3_source_id", how="left").drop(columns="dr3_source_id")
    dr3["dr4_source_id"] = dr3.source_id.map(match)

    m = raw[raw.dr4_source_id.isin(set(match.values()))]
    per4 = m.groupby("dr4_source_id").agg(ruwe4=("ruwe4", "first"), acc4=("acc4", "first"),
                                          st4_all=("st4", lambda s: ";".join(sorted(set(s.dropna())))))
    orb = m[m.st4.isin(KEEP4)][["dr4_source_id", "st4", "p4", "e4", "sig4", "gof4"]].drop_duplicates()
    dr3 = dr3.merge(per4, left_on="dr4_source_id", right_index=True, how="left")
    # several DR4 orbit rows per star are possible: keep the one whose period is closest to DR3's
    j = dr3[["source_id", "solution_type", "period_d", "dr4_source_id"]].merge(orb, on="dr4_source_id")
    j = j.loc[(j.p4 - j.period_d).abs().groupby([j.source_id, j.solution_type]).idxmin()]
    dr3 = dr3.merge(j.drop(columns=["period_d", "dr4_source_id"]), on=["source_id", "solution_type"], how="left")

    dr3["outcome"] = np.select(
        [dr3.dr4_source_id.isna(), dr3.st4.notna(), dr3.st4_all.fillna("") != "", dr3.acc4.notna()],
        ["no_match", "orbit", "other_two_body", "acceleration"], "single_star")
    dr3["survives"] = dr3.outcome == "orbit"
    dr3["survives_P"] = dr3.survives & period_ok(dr3.p4, dr3.period_d)
    keep = ["source_id", "solution_type", "period_d", "P_over_T", "ecc", "a0_mas", "a0_sig", "parallax",
            "parallax_over_error", "f_Msun", "Signi", "goodness", "ruwe3", "g3", "dr4_source_id", "outcome",
            "st4_all", "st4", "p4", "e4", "sig4", "gof4", "ruwe4", "acc4", "survives", "survives_P"]
    return dr3[keep]


def armb_like(t: pd.DataFrame) -> pd.Series:
    """DR3 rows that would enter Arm B's triage (dr4._dr3_orbits filter): the high-f end where noise fits live."""
    return (t.parallax > 0) & (t.parallax_over_error > 5) & (t.f_Msun > F_FETCH)


def binned(t: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for q, edges in BINS.items():
        for st, g in t.groupby("solution_type"):
            for b, h in g.groupby(pd.cut(g[q], edges, right=False), observed=True):
                rows.append(dict(quantity=q, solution_type=st, bin=str(b), lo=b.left, hi=b.right, n=len(h),
                                 survives=h.survives.mean(), survives_P=h.survives_P.mean(),
                                 **{f"frac_{o}": (h.outcome == o).mean() for o in OUTCOMES}))
    return pd.DataFrame(rows)


def plot(b: pd.DataFrame, path) -> None:
    colors = {"Orbital": "#257de0", "AstroSpectroSB1": "#f47230"}  # dataviz default slots 1, 2 (validated)
    titles = {"Signi": "DR3 significance", "goodness": "DR3 goodness of fit", "P_over_T": "P / 1038 d",
              "a0_sig": "a0 / σ(a0)", "ruwe3": "DR3 RUWE", "parallax_over_error": "parallax / σ"}
    fig, axs = plt.subplots(2, 3, figsize=(12, 6.5), sharey=True)
    for ax, (q, title) in zip(axs.flat, titles.items()):
        allb = b[b.quantity == q].drop_duplicates("bin").sort_values("lo")["bin"].tolist()
        for st, c in colors.items():
            s = b[(b.quantity == q) & (b.solution_type == st) & (b.n >= 30)]
            ax.plot([allb.index(x) for x in s["bin"]], s.survives_P, "-o", color=c, lw=2, ms=5, label=st)
        ax.set_xticks(range(len(allb)), [x.replace(", inf)", "+").replace("[-inf, ", "<").replace("[", "")
                                         .replace(")", "") for x in allb], rotation=40, fontsize=7)
        ax.set_title(title, fontsize=10)
        ax.set_ylim(0, 1)
        ax.grid(axis="y", color="0.9")
        for sp in ("top", "right"):
            ax.spines[sp].set_visible(False)
    axs[0, 0].set_ylabel("fraction back in DR4, same period")
    axs[1, 0].set_ylabel("fraction back in DR4, same period")
    axs[0, 0].legend(frameon=False, fontsize=8)
    fig.suptitle("EXPLORATORY: DR3 astrometric orbits recovered by DR4 (bins with n ≥ 30)", fontsize=11)
    fig.tight_layout()
    fig.savefig(path, dpi=130)


def known_answers(t: pd.DataFrame) -> None:
    """BH1 and BH2 are DR4 orbits with the DR3 period (Arm A, run 6); rank 19 has no DR4 orbit; BH3 had no DR3
    orbit. The DR3 -> DR4 matches must equal release night's for the stars Arm A matched."""
    by = t.drop_duplicates("source_id").set_index("source_id")
    for sid in (BH1, BH2):
        assert by.loc[sid, "survives_P"], NAMES[sid]
    assert not by.loc[RANK19, "survives"], "rank 19"
    assert BH3 not in by.index
    nb = pd.read_csv(RESULTS / "dr4_neighbourhood.csv")
    nb.columns = nb.columns.str.lower()
    for k, v in pick_match(nb).items():
        if k == BH3:  # no DR3 orbit, so not in this table
            continue
        assert by.loc[k, "dr4_source_id"] == v, k
    print("known answers: BH1, BH2 back with DR3 period; rank 19 no orbit; matches agree with release night")


def main() -> None:
    t = label(fetch())
    known_answers(t)
    t.to_csv(DATA / "explore_survival.csv", index=False)  # per orbit, ~30 MB: gitignored, regenerable
    b = binned(t)
    b.to_csv(RESULTS / "explore_survival_bins.csv", index=False)
    t[armb_like(t)].to_csv(RESULTS / "explore_survival_armB_dr3.csv", index=False)
    plot(b, PLOTS / "explore_survival.png")
    print(f"DR3 orbits: {len(t)}")
    for st, g in [("all", t), *t.groupby("solution_type")]:
        print(f"  {st:16s} n={len(g):6d}  orbit {g.survives.mean():.3f}  same P {g.survives_P.mean():.3f}  "
              + "  ".join(f"{o} {(g.outcome == o).mean():.3f}" for o in OUTCOMES))
    a = t[armb_like(t)]
    print(f"Arm-B-like DR3 rows (f > {F_FETCH}): n={len(a)}  orbit {a.survives.mean():.3f}  "
          f"same P {a.survives_P.mean():.3f}")
    print(a.outcome.value_counts().to_string())


if __name__ == "__main__":
    main()

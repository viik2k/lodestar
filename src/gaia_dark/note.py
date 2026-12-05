"""Numbers and figure for the draft note (NOTE_DRAFT.md). Exploratory bookkeeping: it reads the frozen
release-night outputs and the exploratory comparisons, recomputes every number the note quotes, and
asserts each one, so the text cannot drift from the data.
Writes results/note_fig1.png and .pdf. Run: uv run python -m gaia_dark.note
"""
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from gaia_dark.dr4 import RESULTS
from gaia_dark.dr4_dpac import arm_b_stages, dpac

INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
# dataviz reference palette, slots 1-4 in fixed order (validated light-mode; shapes carry identity too)
SERIES = [("DPAC solid, kept by Arm B", "#2a78d6", "o"),
          ("DPAC solid, dropped at the parallax cut", "#eb6834", "v"),
          ("DPAC candidate, kept by Arm B", "#1baf7a", "s"),
          ("kept by Arm B, not on DPAC's list", "#eda100", "D")]


def numbers() -> dict:
    t, b = arm_b_stages(), dpac()
    m = t.merge(b[["source_id", "gaia_black_hole_name", "confidence_level"]], on="source_id", how="left")
    kept = m[m.tier != "fail"]
    solid = b[b.confidence_level == 1]
    plx_miss = m[(m.confidence_level == 1) & (m.tier == "fail") & (m.a2_why == "parallax_over_error < 20000/P")]
    v = pd.read_csv(RESULTS / "dr4_verdicts.csv").set_index("name").verdict
    new = pd.read_csv(RESULTS / "explore_dr4_new_candidates.csv")
    n = dict(input=len(t), kept=len(kept), tier_a=(t.tier == "A").sum(),
             kept_solid=(kept.confidence_level == 1).sum(), kept_cand=(kept.confidence_level == 2).sum(),
             kept_refuted=(kept.confidence_level == 3).sum(), kept_unlisted=kept.confidence_level.isna().sum(),
             dpac=len(b), solid=len(solid), cand=(b.confidence_level == 2).sum(),
             refuted=(b.confidence_level == 3).sum(), plx_miss=len(plx_miss),
             not_in_input=(~solid.source_id.isin(t.source_id)).sum(),
             arm_a=v.to_dict(), unlisted=len(new), lum_excl=new.lum_excl.sum(), survives=new.survives.sum())
    # self-check: the numbers the note quotes (NOTE_DRAFT.md, WRITEUP_PLAN.md, comms/log.md run 6)
    want = dict(input=21632, kept=25, tier_a=0, kept_solid=16, kept_cand=6, kept_refuted=0, kept_unlisted=3,
                dpac=126, solid=26, cand=29, refuted=71, plx_miss=9, not_in_input=1, unlisted=56, lum_excl=4,
                survives=2, arm_a={"Gaia BH1": "CONFIRMED", "Gaia BH2": "CONFIRMED", "rank 19": "UNTESTABLE",
                                   "Gaia BH3": "CONFIRMED"})
    assert n == want, {k: (n[k], want[k]) for k in want if n[k] != want[k]}
    return dict(n=n, m=m, kept=kept, plx_miss=plx_miss)


def lamost() -> dict:
    """460498563758448512: LAMOST MRS nightly coadds (VizieR V/156, V/162; gathered by the helper session),
    circular fit at DR4's period. Exploratory."""
    L = pd.read_csv(RESULTS / "explore_lamost_460498563758448512.tsv", sep="\t")
    n = L[(L.type == "MRS") & (L.coadd == 1) & (L.rv.abs() < 300)].groupby("lamost_mjd").agg(  # drops one 600 km/s glitch
        rv=("rv", "mean"), s=("rv_err", "max"))
    P, e = 98.208937, 0.072006  # DR4 SB1 orbit
    w = 2 * np.pi * (n.index.values + 0.5) / P
    A = np.c_[np.ones_like(w), np.cos(w), np.sin(w)] / n.s.values[:, None]
    (g, a, b), *_ = np.linalg.lstsq(A, n.rv.values / n.s.values, rcond=None)
    K = np.hypot(a, b)
    f = 1.0361e-7 * (1 - e**2) ** 1.5 * K**3 * P  # Msun, K in km/s, P in days
    r = dict(nights=len(n), K=round(K, 1), gamma=round(g, 1), f=round(f, 1))
    assert r == dict(nights=9, K=61.9, gamma=-35.8, f=2.4), r  # self-check: NOTE_DRAFT.md section 5
    return r


def figure(d: dict) -> None:
    m, kept = d["m"], d["kept"]
    sets = [kept[kept.confidence_level == 1], d["plx_miss"], kept[kept.confidence_level == 2],
            kept[kept.confidence_level.isna()]]
    plt.rcParams.update({"font.size": 8, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                         "xtick.color": MUTED, "ytick.color": MUTED})
    fig, ax = plt.subplots(figsize=(3.5, 3.7), dpi=300)
    ax.scatter(m.period_d, m.f_Msun, s=1.5, c="#c3c2b7", lw=0, rasterized=True,
               label=f"Arm B input ({len(m):,} orbits)")
    for (lab, col, mk), s in zip(SERIES, sets):
        ax.scatter(s.period_d, s.f_Msun, s=22, c=col, marker=mk, edgecolors="#fcfcfb", linewidths=0.6,
                   label=f"{lab} ({len(s)})", zorder=3)
    offs = {"Gaia-BH1": (5, 2), "Gaia-BH2": (-5, -2), "Gaia-BH3": (5, 2)}  # placed by eye, clear of markers
    for _, r in m[m.gaia_black_hole_name.isin(offs)].iterrows():
        ax.annotate(r.gaia_black_hole_name.replace("Gaia-", ""), (r.period_d, r.f_Msun),
                    xytext=offs[r.gaia_black_hole_name], textcoords="offset points", fontsize=6.5, color=INK,
                    ha="right" if r.gaia_black_hole_name == "Gaia-BH2" else "left")
    ax.set(xscale="log", yscale="log", xlabel="orbital period (days)",
           ylabel="astrometric mass function $f$ (M$_\\odot$)")
    plain = matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}")
    ax.xaxis.set_major_formatter(plain)
    ax.yaxis.set_major_formatter(plain)
    ax.grid(True, which="major", color=GRID, lw=0.5)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(fontsize=6, frameon=False, loc="upper left", bbox_to_anchor=(-0.18, -0.16), handletextpad=0.3)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(RESULTS / f"note_fig1.{ext}", facecolor="white")


if __name__ == "__main__":
    d = numbers()
    print({k: v for k, v in d["n"].items()})
    print("LAMOST 460498563758448512:", lamost())
    figure(d)
    print("wrote results/note_fig1.png, .pdf")

"""EXPLORATORY (ROADMAP.md §4.2): how often the cheap screen sees an injected dark companion.

Setup written first, in EXPLORE_SIM.md § Injection. Run: uv run python -m gaia_dark.sim_screen
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from gaia_dark.dr4 import BH3
from gaia_dark.m1 import BH1, BH2, PLOTS, RESULTS
from gaia_dark.screen import K, Z_MIN
from gaia_dark.sim import DR3_END, DR4_END, SIM, design, elements, orbit, predict, transits

M1, SIG, N_CCD, BH3_DV, FLOOR, RUWE_BROKEN = 0.8, 0.15, 9, 30.6, 10.0, 30.0
MASSES = (0.6, 1.4, 3, 5, 10, 20, 33, 60)
PERIODS = np.geomspace(1000, 30000, 8)
N_CELL, N_TWIN, DISTS = 400, 4000, (0.6, 2.0)


class Sky:
    """One position: the two linear fits (DR3, DR4 windows) as matrices, so a batch of orbits is one product."""

    def __init__(self, tr: pd.DataFrame):
        self.t, self.s, self.c = tr.t.values, np.sin(tr.psi.values), np.cos(tr.psi.values)
        self.fits = []
        for end in (DR3_END, DR4_END):
            m = self.t < end
            X = design(tr)[m]
            self.fits.append((m, X, np.linalg.pinv(X), np.sqrt(np.diag(np.linalg.inv(X.T @ X))[3:])))

    def screen(self, el: dict, plx) -> pd.DataFrame:
        """el: arrays (n,), a in mas. Noise-free proper motions, with the errors Gaia would quote."""
        e = {k: np.asarray(v, float)[:, None] for k, v in el.items()}
        dx, dy = orbit(self.t[None, :], **e)
        al = dx * self.s + dy * self.c
        pm, var, rms = [], [], []
        for m, X, pinv, unit in self.fits:
            p = al[:, m] @ pinv.T
            r = np.sqrt(((al[:, m] - p @ X.T) ** 2).sum(1) / (m.sum() - 5))
            pm.append(p[:, 3:])
            var.append(((r**2 + SIG**2) / N_CCD)[:, None] * unit**2)
            rms.append(r)
        d = pm[1] - pm[0]
        return pd.DataFrame(dict(dv_t=K * np.hypot(d[:, 0], d[:, 1]) / plx,
                                 z_pm=np.sqrt((d**2 / (var[0] + var[1])).sum(1)),
                                 rms3=rms[0], rms4=rms[1], dpm=np.hypot(d[:, 0], d[:, 1]),
                                 ruwe3=np.sqrt(1 + rms[0]**2 / SIG**2), ruwe4=np.sqrt(1 + rms[1]**2 / SIG**2)))


def draw(rng, n, P, e=None):
    return dict(P=np.full(n, P), e=rng.uniform(0, 0.9, n) if e is None else np.full(n, e),
                inc=np.arccos(rng.uniform(-1, 1, n)), om=rng.uniform(0, 2 * np.pi, n),
                Om=rng.uniform(0, 2 * np.pi, n), tp=rng.uniform(0, P, n))


def over_sky(rng, skies, n, plx, a_mas, P, e=None) -> pd.DataFrame:
    each = -(-n // len(skies))
    return pd.concat([s.screen(draw(rng, each, P, e) | dict(a=np.full(each, a_mas)), plx) for s in skies],
                     ignore_index=True)


def rates(d: pd.DataFrame) -> dict:
    hit = (d.z_pm >= Z_MIN) & (d.dv_t > BH3_DV)
    return dict(n=len(d), rec_bh3=hit.mean(), rec_floor=((d.z_pm >= Z_MIN) & (d.dv_t > FLOOR)).mean(),
                med_dv=d.dv_t.median(), broken_of_rec=(d.ruwe4[hit] > RUWE_BROKEN).mean() if hit.any() else np.nan)


def main() -> None:
    rng = np.random.default_rng(5)
    s4 = pd.read_csv(SIM / "src4.csv").set_index("source_id")
    o = pd.read_csv(RESULTS / "dr4_nss_raw.csv").dropna(subset=["semi_major_axis"]).set_index("source_id")
    for sid, tag in ((BH1, "bh1"), (BH2, "bh2"), (BH3, "bh3")):  # batch code = sim.predict; quoted sigma_pm vs Gaia's
        tr, el = transits(s4.ra[sid], s4.dec[sid], tag), elements(o.loc[sid])
        sky, p = Sky(tr), predict(tr, el)
        r = sky.screen({k: [v] for k, v in el.items()}, o.parallax[sid]).iloc[0]
        assert np.isclose(r.dv_t, K * np.hypot(p["dpmra"], p["dpmdec"]) / o.parallax[sid])
        q = sky.fits[1][3] * np.sqrt((p["rms4"]**2 + SIG**2) / N_CCD)
        print(f"{tag}: sigma_pm DR4 predicted {q.round(3)}, Gaia {s4.pmra_error[sid]:.3f} {s4.pmdec_error[sid]:.3f}")
    pos = pd.read_csv(RESULTS / "explore_sim_positions.csv")
    skies = [Sky(transits(r.ra, r.dec, f"p{r.Index:02d}")) for r in pos.itertuples()]
    print(f"{len(skies)} positions, transits {min(len(s.t) for s in skies)}-{max(len(s.t) for s in skies)}")

    b = o.loc[BH3]
    twin = over_sky(rng, skies, N_TWIN, b.parallax, b.semi_major_axis, b.period, b.eccentricity)
    print("BH3 twins:", {k: round(float(v), 3) for k, v in rates(twin).items()})
    tw = twin.dv_t.quantile([.05, .25, .5, .75, .95])
    print("BH3 twins dv_t quantiles:", tw.round(1).to_dict())

    rows = []
    for dist in DISTS:
        for m2 in MASSES:
            for P in PERIODS:
                a1 = ((M1 + m2) * (P / 365.25) ** 2) ** (1 / 3) * m2 / (M1 + m2)  # AU; dark: photocentre = star
                rows.append(dict(dist_kpc=dist, m2=m2, P=P) | rates(over_sky(rng, skies, N_CELL, 1 / dist, a1 / dist, P)))
    g = pd.DataFrame(rows)
    pd.concat([pd.DataFrame([dict(dist_kpc=1 / b.parallax, m2=np.nan, P=b.period) | rates(twin)]), g]).to_csv(
        RESULTS / "explore_sim_screen.csv", index=False)
    for dist in DISTS:
        for col in ("rec_bh3", "rec_floor", "broken_of_rec"):
            print(f"\n{col}, d = {dist} kpc (rows M2, columns P in days)")
            print(g[g.dist_kpc == dist].assign(P=g.P.round()).pivot(index="m2", columns="P", values=col).round(2).to_string())

    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    n = g[g.dist_kpc == DISTS[0]]
    for m2, col in ((5, "#a9cdf5"), (10, "#6faaee"), (20, "#257de0"), (33, "#1558a5"), (60, "#0b2f5c")):
        q = n[n.m2 == m2]
        ax.plot(q.P, q.rec_bh3, color=col, lw=2, label=f"{m2} M☉")
    ax.plot([b.period], [rates(twin)["rec_bh3"]], "o", color="#f47230", ms=9, label="BH3 twins")
    ax.axvline(DR4_END - 1701, color="0.6", lw=1, ls="--")
    ax.text((DR4_END - 1701) * 1.03, 0.97, "DR4 span", fontsize=8, color="0.4", va="top")
    ax.set(xscale="log", ylim=(0, 1), xlabel="orbital period (days)", ylabel="share scoring above Gaia BH3")
    ax.set_title("EXPLORATORY: injected dark companions the cheap screen ranks above BH3", fontsize=10)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    ax.legend(frameon=False, fontsize=8, title="companion mass")
    fig.tight_layout()
    fig.savefig(PLOTS / "explore_sim_screen.png", dpi=130)


if __name__ == "__main__":
    main()

"""Milestone 1: rank Gaia DR3 astrometric orbits by astrometric mass function.

Run: uv run python -m gaia_dark.m1
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from astropy import units as u
from astropy.coordinates import SkyCoord
from astroquery.vizier import Vizier

ROOT = Path(__file__).resolve().parents[2]
DATA, RESULTS, PLOTS = ROOT / "data", ROOT / "results", ROOT / "plots"

# ponytail: CDS Strasbourg is serving "Page unavailable" (Gaia DR4 release load);
# the CfA mirror holds the same VizieR catalogues. Switch back if the mirror lags.
VIZIER_SERVER = "vizier.cfa.harvard.edu"

# nss_two_body_orbit is split by nss_solution_type in VizieR. These six are the
# astrometric ones, i.e. the ones with Thiele-Innes A,B,F,G and a parallax.
ORBIT_TABLES = {
    "tbooc": "Orbital",
    "tboasb1c": "AstroSpectroSB1",
    "tbooac": "OrbitalAlternative",
    "tbooavc": "OrbitalAlternativeValidated",
    "tbootsc": "OrbitalTargetedSearch",
    "tbootsvc": "OrbitalTargetedSearchValidated",
}
COLUMNS = [
    "Source", "NSSmodel", "RA_ICRS", "DE_ICRS", "Plx", "e_Plx",
    "ATI", "e_ATI", "BTI", "e_BTI", "FTI", "e_FTI", "GTI", "e_GTI",
    "Per", "e_Per", "ecc", "e_ecc", "NAL", "Signi", "goodness", "eff", "Flags",
    "amaj", "e_amaj",
]

BH1 = 4373465352415301632
BH2 = 5870569352746779008  # El-Badry et al. 2023, arXiv:2302.07880v2, Sec. 2 "Discovery"
DAYS_PER_YEAR = 365.25


def load_orbits() -> pd.DataFrame:
    """All astrometric two-body orbits, downloaded once and cached to data/."""
    DATA.mkdir(exist_ok=True)
    frames = []
    for table, soltype in ORBIT_TABLES.items():
        path = DATA / f"I_357_{table}.csv"
        if not path.exists():
            v = Vizier(columns=COLUMNS, row_limit=-1, vizier_server=VIZIER_SERVER, timeout=900)
            v.get_catalogs(f"I/357/{table}")[0].to_pandas().to_csv(path, index=False)
            print(f"downloaded {path.name}")
        df = pd.read_csv(path)
        df["vizier_table"], df["solution_type"] = table, soltype
        frames.append(df)
    return pd.concat(frames, ignore_index=True)


def add_photometry(top: pd.DataFrame) -> pd.DataFrame:
    """G, BP-RP, RUWE from Gaia DR3 gaia_source (VizieR I/355), cached to data/."""
    path = DATA / "I_355_gaiadr3_top50.csv"
    if not path.exists():
        v = Vizier(columns=["Source", "Gmag", "BP-RP", "RUWE"], row_limit=-1,
                   vizier_server=VIZIER_SERVER, timeout=300)
        # ponytail: one cone per source; a single multi-cone query 504s on the mirror.
        rows = [v.query_region(SkyCoord(ra, de, unit="deg"), radius=1 * u.arcsec,
                               catalog="I/355/gaiadr3")[0].to_pandas()
                for ra, de in zip(top.RA_ICRS, top.DE_ICRS)]
        pd.concat(rows)[["Source", "Gmag", "BP-RP", "RUWE"]].to_csv(path, index=False)
    phot = pd.read_csv(path).rename(columns={"Source": "source_id", "BP-RP": "bp_rp", "RUWE": "ruwe_5p"})
    out = top.merge(phot.drop_duplicates("source_id"), on="source_id", how="left")
    out["M_G"] = out.Gmag + 5 * np.log10(out.parallax) - 10  # no extinction correction
    return out


def photocentre_a0(A, B, F, G):
    """Photocentre semi-major axis from Thiele-Innes elements (same units as inputs)."""
    u = (A**2 + B**2 + F**2 + G**2) / 2
    v = A * G - B * F
    return np.sqrt(u + np.sqrt(u**2 - v**2))


def compute(df: pd.DataFrame) -> pd.DataFrame:
    out = df.rename(columns={"Source": "source_id", "Plx": "parallax", "e_Plx": "parallax_error",
                             "ATI": "A", "BTI": "B", "FTI": "F", "GTI": "G", "Per": "period_d"})
    out["parallax_over_error"] = out.parallax / out.parallax_error
    out["a0_mas"] = photocentre_a0(out.A, out.B, out.F, out.G)
    out["a0_AU"] = out.a0_mas / out.parallax
    out["period_yr"] = out.period_d / DAYS_PER_YEAR
    out["f_Msun"] = out.a0_AU**3 / out.period_yr**2
    # ponytail: first-order error, ignores a0-parallax-period correlations (corvec has them).
    out["f_frac_err"] = np.sqrt((3 * out.e_amaj / out.a0_mas) ** 2
                                + (3 / out.parallax_over_error) ** 2
                                + (2 * out.e_Per / out.period_d) ** 2)
    return out


def main() -> None:
    raw = load_orbits()
    print(f"astrometric orbits: {len(raw)} rows, {raw.Source.nunique()} unique sources")
    df = compute(raw)

    # Sanity: our a0 must equal VizieR's Campbell 'amaj' (independently derived from A,B,F,G).
    rel = (df.a0_mas / df.amaj - 1).abs()
    print(f"a0 vs VizieR amaj: median |rel diff| {rel.median():.1e}, max {rel.max():.1e}")

    cut = df[(df.parallax > 0) & (df.parallax_over_error > 5)]
    print(f"after parallax > 0 & parallax_over_error > 5: {len(cut)}")
    ranked = cut.sort_values("f_Msun", ascending=False).reset_index(drop=True)
    ranked.insert(0, "rank", ranked.index + 1)

    keep = ["rank", "source_id", "solution_type", "f_Msun", "f_frac_err", "a0_mas", "a0_AU",
            "period_d", "period_yr", "ecc", "parallax", "parallax_error", "parallax_over_error",
            "A", "B", "F", "G", "e_amaj", "e_Per", "Signi", "goodness", "eff", "NAL", "Flags",
            "RA_ICRS", "DE_ICRS"]
    RESULTS.mkdir(exist_ok=True)
    ranked[keep].to_csv(RESULTS / "ranked.csv", index=False)
    add_photometry(ranked[keep].head(50)).to_csv(RESULTS / "top50.csv", index=False)

    marks = {}
    for name, sid in [("Gaia BH1", BH1), ("Gaia BH2", BH2)]:
        hit = ranked[ranked.source_id == sid]
        if hit.empty:
            print(f"{name} {sid}: NOT in ranked list (in raw: {sid in set(raw.Source)})")
            continue
        r = hit.iloc[0]
        marks[name] = r.f_Msun
        print(f"{name} {sid}: rank {r['rank']} / {len(ranked)}  f={r.f_Msun:.2f} Msun  "
              f"a0={r.a0_mas:.3f} mas  P={r.period_d:.1f} d  plx={r.parallax:.3f}  {r.solution_type}")

    PLOTS.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.hist(np.log10(ranked.f_Msun), bins=200, color="0.4")
    for (name, f), c in zip(marks.items(), ["tab:red", "tab:blue"]):
        ax.axvline(np.log10(f), color=c, lw=1.5, label=f"{name}  f={f:.1f} M$_\\odot$")
    ax.set_yscale("log")
    ax.set_xlabel(r"$\log_{10}\, f\ [M_\odot]$  (astrometric mass function, $a_{0}^3/P^2$)")
    ax.set_ylabel("sources")
    ax.set_title(f"Gaia DR3 astrometric orbits, parallax_over_error > 5 (N={len(ranked)})")
    ax.legend()
    fig.tight_layout()
    fig.savefig(PLOTS / "logf_hist.png", dpi=150)


def _selfcheck() -> None:
    """a0 formula recovers a known semi-major axis from Campbell elements."""
    a, w, W, i = 2.5, 0.7, 1.9, 1.1
    A = a * (np.cos(w) * np.cos(W) - np.sin(w) * np.sin(W) * np.cos(i))
    B = a * (np.cos(w) * np.sin(W) + np.sin(w) * np.cos(W) * np.cos(i))
    F = -a * (np.sin(w) * np.cos(W) + np.cos(w) * np.sin(W) * np.cos(i))
    G = -a * (np.sin(w) * np.sin(W) - np.cos(w) * np.cos(W) * np.cos(i))
    assert np.isclose(photocentre_a0(A, B, F, G), a)


if __name__ == "__main__":
    _selfcheck()
    main()

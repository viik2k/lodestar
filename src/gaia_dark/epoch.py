"""EXPLORATORY (ROADMAP.md §4.2): read DR4 epoch astrometry (DataLink EPOCH_ASTROMETRY). Notes: EXPLORE_EPOCH.md.

Run: uv run python -m gaia_dark.epoch ID [ID ...]   (fills data/epoch/, one table per star)
"""
import sys

import numpy as np
import pandas as pd
from astropy.table import Table
from astroquery.gaia import Gaia

from gaia_dark.m1 import DATA

EPOCH = DATA / "epoch"


def fetch(ids, chunk: int = 50) -> None:
    """Cache each star's EPOCH_ASTROMETRY table. Stars ESA returns nothing for are simply absent."""
    EPOCH.mkdir(parents=True, exist_ok=True)
    todo = [str(i) for i in ids if not (EPOCH / f"{i}.ecsv").exists()]
    for k in range(0, len(todo), chunk):
        res = Gaia.load_data(ids=todo[k:k + chunk], data_release="Gaia DR4", format="csv",
                             retrieval_type="EPOCH_ASTROMETRY", data_structure="DATAMODEL_STANDARD")
        for name, tabs in res.items():
            t = tabs[0].to_table() if hasattr(tabs[0], "to_table") else tabs[0]
            t.write(EPOCH / f"{name.split('_')[-1].split('.')[0]}.ecsv", overwrite=True, format="ascii.ecsv")
        print(f"epoch: {min(k + chunk, len(todo))}/{len(todo)}", flush=True)


def _vec(s) -> np.ndarray:
    """'(1.0, NaN, true)' -> floats; anything unreadable is NaN."""
    out = []
    for x in str(s).strip("()[] ").split(","):
        x = x.strip().lower()
        try:
            out.append({"true": 1.0, "false": 0.0}.get(x) if x in ("true", "false") else float(x))
        except ValueError:
            out.append(np.nan)
    return np.array(out)


def load(sid) -> pd.DataFrame:
    """Per transit: t (days since 2010.0, barycentric), psi (rad), pf, al (mas), err (mas), n CCDs, g."""
    rows = []
    for r in Table.read(EPOCH / f"{sid}.ecsv", format="ascii.ecsv"):
        tcb, psi, al, er, use = (_vec(r[c]) for c in ("obs_time_tcb", "scan_pos_angle", "centroid_pos_al",
                                                       "centroid_pos_error_al", "used_by_agis_al"))
        ok = (use == 1) & np.isfinite(al) & np.isfinite(er) & (er > 0)
        if not ok.any():
            continue
        w = 1 / er[ok] ** 2
        m = (w * al[ok]).sum() / w.sum()
        e = w.sum() ** -0.5
        if ok.sum() > 2:  # the CCDs' own scatter, if larger than their quoted errors
            e *= max(1.0, np.sqrt((w * (al[ok] - m) ** 2).sum() / (ok.sum() - 1)))
        rows.append(dict(t=(tcb[ok].mean() + float(r["obs_time_bary_corr"])) / 86400e9, psi=np.radians(psi[ok].mean()),
                         pf=float(r["parallax_factor_al"]), al=m, err=e, n=int(ok.sum()), g=float(r["g_mag"])))
    return pd.DataFrame(rows).sort_values("t").reset_index(drop=True)


if __name__ == "__main__":
    fetch(sys.argv[1:])

"""EXPLORATORY (ROADMAP.md §4.2): read DR4 epoch astrometry (DataLink EPOCH_ASTROMETRY). Notes: EXPLORE_EPOCH.md.

Run: uv run python -m gaia_dark.epoch ID [ID ...]   (fills data/epoch/, one table per star)
"""
import io
import sys
import zipfile
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import requests
from astropy.table import Table

from gaia_dark.m1 import DATA

EPOCH = DATA / "epoch"
URL = "https://gea.esac.esa.int/data-server/data"


def have(sid) -> bool:
    return any((EPOCH / f"{sid}.{x}").exists() for x in ("csv", "ecsv"))


def _one(sid) -> int:
    path = EPOCH / f"{sid}.csv"
    if path.exists() or (EPOCH / f"{sid}.ecsv").exists():
        return 1
    try:
        r = requests.get(URL, timeout=300, params=dict(RETRIEVAL_TYPE="EPOCH_ASTROMETRY", ID=sid, FORMAT="csv",
                         DATA_STRUCTURE="DATAMODEL_STANDARD", RELEASE="Gaia DR4", USE_ZIP_ALWAYS="true"))
        r.raise_for_status()
        z = zipfile.ZipFile(io.BytesIO(r.content))
        name = next(n for n in z.namelist() if "EPOCH_ASTROMETRY" in n)
        path.write_bytes(z.read(name))
        return 1
    except (requests.RequestException, zipfile.BadZipFile, StopIteration) as e:
        print(f"  {sid}: {type(e).__name__} {str(e)[:80]}", flush=True)
        return 0


def fetch(ids, workers: int = 6) -> None:
    """Cache each star's EPOCH_ASTROMETRY table (~40 s a star, however many ids a request holds)."""
    EPOCH.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(workers) as ex:  # ponytail: 6 single-star requests at once; fewer if ESA slows down
        n = 0
        for k, ok in enumerate(ex.map(_one, [str(i) for i in ids]), 1):
            n += ok
            if k % 10 == 0:
                print(f"epoch: {n} cached of {k} tried", flush=True)


def _vec(s) -> np.ndarray:
    """'(1.0, NaN, true)' -> floats; anything unreadable is NaN."""
    out = []
    for x in str(s).strip("()[]{}\" ").split(","):
        x = x.strip().lower()
        try:
            out.append({"true": 1.0, "false": 0.0}.get(x) if x in ("true", "false") else float(x))
        except ValueError:
            out.append(np.nan)
    return np.array(out)


def load(sid) -> pd.DataFrame:
    """Per transit: t (days since 2010.0, barycentric), psi (rad), pf, al (mas), err (mas), n CCDs, g."""
    rows = []
    p = EPOCH / f"{sid}.csv"
    tab = pd.read_csv(p).to_dict("records") if p.exists() else Table.read(EPOCH / f"{sid}.ecsv", format="ascii.ecsv")
    for r in tab:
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

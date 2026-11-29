"""Release-day fetch for referee/dr4_score.py (column names from the DR4 draft data model).

  python3 -I referee/dr4_fetch.py OUTDIR            # gaiadr4 at ESA; only after the plan is re-frozen
  python3 -I referee/dr4_fetch.py OUTDIR --tap URL  # another TAP serving gaiadr4 (e.g. ARI)
  python3 -I referee/dr4_fetch.py OUTDIR --dry-run  # gaiadr3 at ARI, DR3 columns aliased to DR4 names

The dry run only tests the mechanics (endpoint, IN-lists, CSV/array parsing, timeouts). Its match
step uses gaiadr3.dr2_neighbourhood, so its distances and magnitude differences are DR3-vs-DR2.
Stdlib only.
"""
import argparse
import csv
import io
import sys
import urllib.parse
import urllib.request
from pathlib import Path

DR3_IDS = (4373465352415301632, 5870569352746779008, 4467000291193143808, 4318465066420528000)
ESA, ARI = "https://gea.esac.esa.int/tap-server/tap/sync", "https://gaia.ari.uni-heidelberg.de/tap/sync"
NSS_COMMON = ("source_id, period, period_error, eccentricity, inclination, parallax, parallax_error, "
              "a_thiele_innes, b_thiele_innes, f_thiele_innes, g_thiele_innes, a_thiele_innes_error, "
              "b_thiele_innes_error, f_thiele_innes_error, g_thiele_innes_error, significance, bit_index")
Q = {  # name: (DR4 query, DR3 dry-run query); {ids} is filled in
    "match": ("SELECT source_id, dr3_source_id, angular_distance, magnitude_difference, probable_match "
              "FROM gaiadr4.dr3_neighbourhood WHERE dr3_source_id IN ({ids})",
              "SELECT dr3_source_id AS source_id, dr3_source_id, angular_distance, magnitude_difference "
              "FROM gaiadr3.dr2_neighbourhood WHERE dr3_source_id IN ({ids})"),
    "nss": (f"SELECT {NSS_COMMON}, solution_type, semi_major_axis, semi_major_axis_error, correlations "
            "FROM gaiadr4.nss_two_body_orbit WHERE source_id IN ({ids})",
            f"SELECT {NSS_COMMON}, nss_solution_type AS solution_type, corr_vec AS correlations "
            "FROM gaiadr3.nss_two_body_orbit WHERE source_id IN ({ids})"),
    "gs": ("SELECT source_id, ruwe, astro_pipeline FROM gaiadr4.all_source_astrometry WHERE source_id IN ({ids})",
           "SELECT source_id, ruwe FROM gaiadr3.gaia_source WHERE source_id IN ({ids})"),
    "rvs": ("SELECT source_id, rv_amplitude_robust, rv_nb_stat_transits_robust, rv_amplitude, rv_nb_stat_transits, "
            "radial_velocity_single_is_valid FROM gaiadr4.all_source_rvs WHERE source_id IN ({ids})",
            "SELECT source_id, rv_amplitude_robust, rv_nb_transits AS rv_nb_stat_transits_robust "
            "FROM gaiadr3.gaia_source WHERE source_id IN ({ids})"),
}


def tap(url, query, timeout=300):
    data = urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=query)).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data), timeout=timeout) as r:
        text = r.read().decode()
    # ESA served an HTML maintenance page with HTTP 200 on 2026-11-29; never accept that as data.
    if text.lstrip()[:1] == "<" or not text.startswith("source_id"):
        raise SystemExit(f"not CSV from {url}:\n{text[:300]}")
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("outdir")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--tap")
    a = ap.parse_args()
    k = 1 if a.dry_run else 0
    url = a.tap or (ARI if a.dry_run else ESA)
    out = Path(a.outdir)
    out.mkdir(parents=True, exist_ok=True)
    ids = ",".join(map(str, DR3_IDS))
    text = tap(url, Q["match"][k].format(ids=ids))
    (out / "match.csv").write_text(text)
    new = sorted({r["source_id"] for r in csv.DictReader(io.StringIO(text))})
    if not new:
        raise SystemExit("no matches; nothing else fetched")
    for name in ("nss", "gs", "rvs"):
        t = tap(url, Q[name][k].format(ids=",".join(new)))
        (out / f"{name}.csv").write_text(t)
        print(name, len(t.splitlines()) - 1, "rows", file=sys.stderr)


if __name__ == "__main__":
    main()

"""EXPLORATORY (ROADMAP.md §3, second half): predict DR4 survival of a DR3 orbit from DR3-only numbers.

The plan (label, features, sky split, model, metric, success line) is in EXPLORE_SURVIVAL.md, committed in
24f87b5 before this file existed. Nothing here is tuned on fold 0. Reads the cached tables; no query.
Run: uv run --with scikit-learn python -m gaia_dark.survival_clf
"""
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.inspection import permutation_importance
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score

from gaia_dark.m1 import DATA, RESULTS
from gaia_dark.survival import armb_like

FEATURES = ["is_astrospec", "P_over_T", "p_relerr", "ecc", "a0_mas", "a0_sig", "Signi", "goodness", "eff", "NAL",
            "ruwe3", "g3", "parallax_over_error", "f_Msun"]  # is_astrospec = solution type. The plan says "13" but lists these 14; the list is what was meant
HP2 = 2**35 * 4**10  # source_id // HP2 = HEALPix level-2 pixel


def table() -> pd.DataFrame:
    t = pd.read_csv(DATA / "explore_survival.csv")
    d3 = pd.concat(pd.read_csv(DATA / f, usecols=["Source", "NSSmodel", "Per", "e_Per", "eff", "NAL"])
                   for f in ("I_357_tboasb1c.csv", "I_357_tbooc.csv"))
    d3 = d3.rename(columns={"Source": "source_id", "NSSmodel": "solution_type"})
    d3["p_relerr"] = d3.e_Per / d3.Per
    t = t.merge(d3[["source_id", "solution_type", "p_relerr", "eff", "NAL"]], on=["source_id", "solution_type"])
    t["is_astrospec"] = (t.solution_type == "AstroSpectroSB1").astype(int)
    t["lost"] = (~t.survives).astype(int)
    t["lost_P"] = (~t.survives_P).astype(int)
    t["fold"] = (t.source_id // HP2) % 5
    return t


def model() -> HistGradientBoostingClassifier:
    return HistGradientBoostingClassifier(learning_rate=0.05, max_iter=500, early_stopping=True,
                                          validation_fraction=0.1, random_state=0)


def single_feature_auc(train: pd.DataFrame, test: pd.DataFrame, y: str) -> pd.Series:
    """Fold-0 AUC of each feature alone, its sign picked on the training folds. NaN -> median of train."""
    out = {}
    for f in FEATURES:
        fill = train[f].median()
        sign = 1 if roc_auc_score(train[y], train[f].fillna(fill)) >= 0.5 else -1
        out[f] = roc_auc_score(test[y], sign * test[f].fillna(fill))
    return pd.Series(out).sort_values(ascending=False)


def run(t: pd.DataFrame, y: str) -> dict:
    tr, te = t[t.fold != 0], t[t.fold == 0]
    m = model().fit(tr[FEATURES], tr[y])
    p = m.predict_proba(te[FEATURES])[:, 1]
    base = single_feature_auc(tr, te, y)
    oof = pd.Series(np.nan, index=t.index)
    fold_auc = {}
    for k in range(5):
        mk = model().fit(t.loc[t.fold != k, FEATURES], t.loc[t.fold != k, y])
        oof[t.fold == k] = mk.predict_proba(t.loc[t.fold == k, FEATURES])[:, 1]
        fold_auc[k] = roc_auc_score(t.loc[t.fold == k, y], oof[t.fold == k])
    return dict(label=y, n_test=len(te), base_rate=te[y].mean(), auc=roc_auc_score(te[y], p),
                ap=average_precision_score(te[y], p), brier=brier_score_loss(te[y], p),
                best_single=base.index[0], best_single_auc=base.iloc[0], iters=m.n_iter_,
                fold_auc=fold_auc, singles=base, oof=oof, model=m, te=te)


def main() -> None:
    t = table()
    assert len(t) == 168_065 and t[FEATURES].shape[1] == 14
    rows = []
    for y in ("lost", "lost_P"):
        r = run(t, y)
        verdict = "useful" if r["auc"] >= r["best_single_auc"] + 0.02 else "no better than one column"
        print(f"\n== {y}: fold 0 n={r['n_test']} base rate {r['base_rate']:.4f}  iters {r['iters']}")
        print(f"   AUC {r['auc']:.4f}  AP {r['ap']:.4f}  Brier {r['brier']:.5f}  "
              f"best single {r['best_single']} AUC {r['best_single_auc']:.4f}  -> {verdict}")
        print("   per-fold out-of-fold AUC:", {k: round(v, 4) for k, v in r["fold_auc"].items()})
        print("   single-feature AUCs:", r["singles"].round(4).to_dict())
        rows.append({k: r[k] for k in ("label", "n_test", "base_rate", "auc", "ap", "brier", "best_single",
                                       "best_single_auc", "iters")} | {"verdict": verdict}
                    | {f"oof_auc_fold{k}": v for k, v in r["fold_auc"].items()})
        t[f"p_{y}"] = r["oof"]
        if y == "lost":
            te = r["te"]
            imp = permutation_importance(r["model"], te[FEATURES], te[y], scoring="roc_auc", n_repeats=5,
                                         random_state=0)
            imp = pd.Series(imp.importances_mean, FEATURES).sort_values(ascending=False)
            imp.rename("auc_drop").to_csv(RESULTS / "explore_survival_clf_importance.csv")
            print("   permutation importance (AUC drop):", imp.round(4).to_dict())
    pd.DataFrame(rows).to_csv(RESULTS / "explore_survival_clf_metrics.csv", index=False)

    a = t[armb_like(t)]
    print(f"\nArm-B-like rows n={len(a)}: mean OOF P(lost) {a.p_lost.mean():.3f}, observed {a.lost.mean():.3f}; "
          f"mean OOF P(lost_P) {a.p_lost_P.mean():.3f}, observed {a.lost_P.mean():.3f}")
    cols = ["source_id", "solution_type", "period_d", "f_Msun", "outcome", "p4", "survives_P", "p_lost", "p_lost_P"]
    a[cols].sort_values("p_lost", ascending=False).to_csv(RESULTS / "explore_survival_clf_armB.csv", index=False)
    m2 = pd.read_csv(RESULTS / "m2_candidates.csv")[["m1_rank", "source_id", "solution_type", "tier"]]
    m2 = m2.merge(t[cols], on=["source_id", "solution_type"], how="left")
    m2.to_csv(RESULTS / "explore_survival_clf_m2.csv", index=False)
    print("\nM2 shortlist (out-of-fold scores, information only):")
    print(m2[["m1_rank", "tier", "period_d", "outcome", "p_lost", "p_lost_P"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()

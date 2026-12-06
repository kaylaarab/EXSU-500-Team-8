"""
MIMIC step 3 (PROTOCOL.md, analyses B and C): models trained on MIMIC-IV, split by patient and time.

Patients are split by anchor_year_group: train 2008-2013, validation 2014-2016, test 2017-2022.
Logistic regression and CatBoost on (i) the shared variables and (ii) shared plus extra MIMIC variables.
Fixed settings, early stopping and Platt calibration on validation only, test scored once.
Also scores the transported UCI model (m02) on the same test patients for a paired comparison.
Outputs (aggregate only): results/mimic_models.csv, mimic_subgroups.csv, mimic_importance.csv
"""
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, Pool
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

import m02_external_validation as m02
from mimic_common import (DERIVED, EXTRA_CAT, EXTRA_NUM, SHARED, SHARED_CAT, SHARED_NUM, calibration, logit,
                          n_str, patient_boot, run_safely, save_table, sens_spec)

SPLIT = {"2008 - 2010": "train", "2011 - 2013": "train", "2014 - 2016": "val",
         "2017 - 2019": "test", "2020 - 2022": "test"}
SETS = {"shared": (SHARED_CAT, SHARED_NUM), "shared+extra": (SHARED_CAT + EXTRA_CAT, SHARED_NUM + EXTRA_NUM)}


def platt(p_va, y_va):
    cal = LogisticRegression(C=1e6).fit(logit(p_va).reshape(-1, 1), y_va)
    return lambda p: cal.predict_proba(logit(p).reshape(-1, 1))[:, 1]


def fit_catboost(d, cats, nums, y):
    cols = cats + nums
    pos_w = (y["train"] == 0).sum() / (y["train"] == 1).sum()
    m = CatBoostClassifier(depth=4, learning_rate=0.1, iterations=1000, loss_function="Logloss", eval_metric="AUC",
                           scale_pos_weight=pos_w, random_seed=42, verbose=False, early_stopping_rounds=50)
    pool = lambda k: Pool(d[k][cols], y[k], cat_features=cats)
    m.fit(pool("train"), eval_set=pool("val"))
    raw = {k: m.predict_proba(pool(k))[:, 1] for k in ("val", "test")}
    f = platt(raw["val"], y["val"])
    imp = pd.Series(m.get_feature_importance(), index=cols)
    return f(raw["val"]), f(raw["test"]), imp


def fit_logreg(d, cats, nums, y):
    pre = ColumnTransformer([
        ("num", make_pipeline(SimpleImputer(strategy="median", add_indicator=True), StandardScaler()), nums),
        ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=11), cats)])
    m = Pipeline([("pre", pre), ("clf", LogisticRegression(class_weight="balanced", max_iter=2000, C=1.0))])
    m.fit(d["train"][cats + nums], y["train"])
    raw = {k: m.predict_proba(d[k][cats + nums])[:, 1] for k in ("val", "test")}
    f = platt(raw["val"], y["val"])
    return f(raw["val"]), f(raw["test"])


def youden(y, p):
    fpr, tpr, th = roc_curve(y, p)
    return float(th[np.argmax(tpr - fpr)])


def main():
    c = pd.read_parquet(DERIVED / "cohort.parquet")
    for col in SHARED_CAT + EXTRA_CAT:
        c[col] = c[col].astype(str)
    c["split"] = c.anchor_year_group.map(SPLIT)
    d = {k: c[c.split == k].reset_index(drop=True) for k in ("train", "val", "test")}
    y = {k: v.readmit_30d.to_numpy() for k, v in d.items()}
    sizes = pd.DataFrame([{"split": k, "n_admissions": len(v), "n_patients": v.subject_id.nunique(),
                           "readmission_rate": round(v.readmit_30d.mean(), 4) if len(v) else None} for k, v in d.items()])
    save_table(sizes, "mimic_split_sizes.csv", count_cols=["n_admissions", "n_patients"])
    print(sizes.assign(n_admissions=sizes.n_admissions.map(n_str), n_patients=sizes.n_patients.map(n_str)).to_string(index=False))
    if min(len(v) for v in d.values()) < 200 or min(y[k].sum() for k in y) < 11:
        print("Too few admissions in a split to fit and test models; stopping (expected on the 100-patient demo).")
        return

    preds_va, preds_te, thr, imps = {}, {}, {}, []
    for sname, (cats, nums) in SETS.items():
        pv, pt = fit_logreg(d, cats, nums, y)
        preds_va[f"LogReg {sname}"], preds_te[f"LogReg {sname}"] = pv, pt
        pv, pt, imp = fit_catboost(d, cats, nums, y)
        preds_va[f"CatBoost {sname}"], preds_te[f"CatBoost {sname}"] = pv, pt
        imps.append(imp.rename(f"CatBoost {sname}"))
    _, predict_uci, thr_uci, *_ = m02.fit_uci()
    preds_te["UCI model transported"] = predict_uci(d["test"])
    preds_va["UCI model transported"] = predict_uci(d["val"])

    g = d["test"].subject_id.to_numpy()
    res = patient_boot(y["test"], preds_te, g, ref="CatBoost shared")
    extra = []
    for k in preds_te:
        t = thr_uci if k == "UCI model transported" else youden(y["val"], preds_va[k])
        extra.append({"model": k, "threshold": t, **calibration(y["test"], preds_te[k]), **sens_spec(y["test"], preds_te[k], t)})
    res = res.merge(pd.DataFrame(extra), on="model")
    # the protocol's second paired comparison: shared-variable CatBoost trained on MIMIC vs transported UCI model
    loc = patient_boot(y["test"], {k: preds_te[k] for k in ("UCI model transported", "CatBoost shared")}, g,
                       ref="UCI model transported")
    loc = loc[loc.model == "CatBoost shared"][["auroc_diff_vs_UCI model transported", "diff_lo", "diff_hi"]]
    res["local_vs_transported"] = ""
    res.loc[res.model == "CatBoost shared", "local_vs_transported"] = (
        f"{loc.iloc[0, 0]:+.3f} ({loc.iloc[0, 1]:+.3f} to {loc.iloc[0, 2]:+.3f})")
    save_table(res, "mimic_models.csv")
    save_table(pd.concat(imps, axis=1).reset_index(names="variable").sort_values("CatBoost shared+extra", ascending=False),
               "mimic_importance.csv")

    sub, age = [], d["test"].age_years.to_numpy()
    best = "CatBoost shared+extra"
    t = youden(y["val"], preds_va[best])
    for gname, gv in {"sex": d["test"].gender.to_numpy(),
                      "age band": np.where(age < 50, "under 50", np.where(age < 70, "50 to 69", "70 and over")),
                      "race": d["test"].race.to_numpy()}.items():
        for lev in sorted(set(gv)):
            k = gv == lev
            n_pos = int(y["test"][k].sum())
            row = {"model": best, "variable": gname, "group": lev, "n_admissions": int(k.sum()), "n_readmitted": n_pos}
            if n_pos >= 11 and k.sum() - n_pos >= 11:
                row.update({"auroc": roc_auc_score(y["test"][k], preds_te[best][k]), **sens_spec(y["test"][k], preds_te[best][k], t)})
            sub.append(row)
    save_table(pd.DataFrame(sub), "mimic_subgroups.csv", count_cols=["n_admissions", "n_readmitted"])

    pd.set_option("display.width", 250)
    cols = ["model", "auroc", "auroc_lo", "auroc_hi", "auprc", "calib_slope", "obs_exp", "sensitivity", "specificity",
            "auroc_diff_vs_CatBoost shared", "diff_lo", "diff_hi"]
    print(res[cols].round(3).to_string(index=False))
    print("CatBoost shared (MIMIC) minus transported UCI model:", res.loc[res.model == "CatBoost shared", "local_vs_transported"].iloc[0])


if __name__ == "__main__":
    run_safely(main)

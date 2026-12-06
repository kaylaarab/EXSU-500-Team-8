"""
MIMIC step 2 (PROTOCOL.md, analysis A and C): does the UCI model transport to MIMIC-IV?

1. Retrain the deployed CatBoost recipe on UCI with the shared variables only; Platt-calibrate on UCI validation.
2. Score the UCI test set (internal reference) and the whole MIMIC cohort (external), once each.
3. Recalibrate on MIMIC patients in 2008-2013 and check on patients from 2014 on.
4. Sensitivity analyses S1-S3, subgroups, and a case-mix comparison of the two datasets.
Outputs (aggregate only): results/external_*.csv, results/case_mix.csv, results/external_calibration.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, Pool
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve

from mimic_common import (DERIVED, RESULTS, SHARED, SHARED_CAT, SHARED_NUM, UCI_DATA, calibration, logit,
                          n_str, patient_boot, run_safely, save_table, sens_spec, uci_shared)

EARLY = ["2008 - 2010", "2011 - 2013"]


def fit_uci():
    tr, va, te = [pd.read_csv(UCI_DATA / f"{s}.csv", keep_default_na=False) for s in ("train", "val", "test")]
    X = {k: uci_shared(d) for k, d in (("tr", tr), ("va", va), ("te", te))}
    y = {k: d["readmit_30d"].to_numpy() for k, d in (("tr", tr), ("va", va), ("te", te))}
    m = CatBoostClassifier(depth=4, learning_rate=0.1, iterations=1000, loss_function="Logloss", eval_metric="AUC",
                           scale_pos_weight=(y["tr"] == 0).sum() / (y["tr"] == 1).sum(), random_seed=42,
                           verbose=False, early_stopping_rounds=50)
    m.fit(Pool(X["tr"], y["tr"], cat_features=SHARED_CAT), eval_set=Pool(X["va"], y["va"], cat_features=SHARED_CAT))
    cal = LogisticRegression(C=1e6).fit(logit(m.predict_proba(Pool(X["va"], cat_features=SHARED_CAT))[:, 1]).reshape(-1, 1), y["va"])
    predict = lambda X_: cal.predict_proba(logit(m.predict_proba(Pool(X_[SHARED], cat_features=SHARED_CAT))[:, 1]).reshape(-1, 1))[:, 1]
    p_va = predict(X["va"])
    fpr, tpr, th = roc_curve(y["va"], p_va)
    thr = float(th[np.argmax(tpr - fpr)])
    return m, predict, thr, X["te"], y["te"], te["patient_nbr"].to_numpy(), X["tr"]


def summary(name, y, p, groups, thr, n_boot=1000):
    b = patient_boot(y, {name: p}, groups, n_boot=n_boot).iloc[0].to_dict()
    b.update(calibration(y, p)); b.update(sens_spec(y, p, thr))
    b.update({"n_admissions": len(y), "n_patients": len(set(groups)), "readmission_rate": y.mean()})
    return b


def main():
    m, predict, thr, X_te, y_te, g_te, X_tr = fit_uci()
    c = pd.read_parquet(DERIVED / "cohort.parquet")
    for col in SHARED_CAT:
        c[col] = c[col].astype(str)
    p_m = predict(c)
    y_m, g_m = c.readmit_30d.to_numpy(), c.subject_id.to_numpy()

    rows = [summary("UCI test (internal, shared variables)", y_te, predict(X_te), g_te, thr),
            summary("MIMIC-IV cohort (external)", y_m, p_m, g_m, thr)]

    # recalibration: fit on early patients, check on late patients
    early = c.anchor_year_group.isin(EARLY).to_numpy()
    rc = LogisticRegression(C=1e6).fit(logit(p_m[early]).reshape(-1, 1), y_m[early])
    p_late_rc = rc.predict_proba(logit(p_m[~early]).reshape(-1, 1))[:, 1]
    rows.append(summary("MIMIC 2014 on, as transported", y_m[~early], p_m[~early], g_m[~early], thr))
    r = summary("MIMIC 2014 on, recalibrated on 2008-2013", y_m[~early], p_late_rc, g_m[~early], thr)
    r["threshold_note"] = "UCI threshold applied after recalibration"
    rows.append(r)

    # sensitivity analyses
    s1 = c.readmit_30d_unplanned.to_numpy()
    rows.append(summary("S1 unplanned readmissions only", s1, p_m, g_m, thr))
    k = c.died_30d_not_readmitted.to_numpy() == 0
    rows.append(summary("S2 without deaths within 30 days", y_m[k], p_m[k], g_m[k], thr))
    for v in (9, 10):
        k = c.icd_version.to_numpy() == v
        if k.sum() >= 200:
            rows.append(summary(f"S3 ICD-{v} era admissions", y_m[k], p_m[k], g_m[k], thr))
    out = pd.DataFrame(rows)
    out["threshold"] = thr
    save_table(out, "external_validation.csv", count_cols=["n_admissions", "n_patients"])

    # subgroups on the whole MIMIC cohort
    sub = []
    age = c.age_years.to_numpy()
    groups = {"sex": c.gender.to_numpy(), "age band": np.where(age < 50, "under 50", np.where(age < 70, "50 to 69", "70 and over")),
              "race": c.race.to_numpy()}
    for gname, gv in groups.items():
        for lev in sorted(set(gv)):
            k = gv == lev
            n_pos = int(y_m[k].sum())
            row = {"variable": gname, "group": lev, "n_admissions": int(k.sum()), "n_readmitted": n_pos}
            if n_pos >= 11 and k.sum() - n_pos >= 11:
                row.update({"auroc": roc_auc_score(y_m[k], p_m[k]), **sens_spec(y_m[k], p_m[k], thr),
                            "obs_exp": y_m[k].mean() / p_m[k].mean()})
            sub.append(row)
    save_table(pd.DataFrame(sub), "external_subgroups.csv", count_cols=["n_admissions", "n_readmitted"])

    # case mix: UCI training data vs MIMIC
    cm = []
    for col in SHARED_NUM:
        cm.append({"variable": col, "level": "median (IQR)",
                   "uci": f"{X_tr[col].median():g} ({X_tr[col].quantile(.25):g}-{X_tr[col].quantile(.75):g})",
                   "mimic": f"{c[col].median():g} ({c[col].quantile(.25):g}-{c[col].quantile(.75):g})"})
    for col in ["race", "gender", "age", "admission_type_id", "admission_source_id", "discharge_disposition_id",
                "A1Cresult", "insulin", "metformin", "diabetesMed", "diag_1_group"]:
        u, mm = X_tr[col].astype(str).value_counts(normalize=True), c[col].value_counts()
        for lev in sorted(set(u.index) | set(mm.index)):
            n = int(mm.get(lev, 0))
            cm.append({"variable": col, "level": lev, "uci": f"{100 * u.get(lev, 0):.1f}%",
                       "mimic": "<11" if 0 < n < 11 else f"{100 * n / len(c):.1f}%"})
    cm.append({"variable": "readmit_30d", "level": "rate", "uci": "11.4%", "mimic": f"{100 * y_m.mean():.1f}%"})
    save_table(pd.DataFrame(cm), "case_mix.csv")
    imp = pd.DataFrame({"variable": SHARED, "importance": m.get_feature_importance()}).sort_values("importance", ascending=False)
    save_table(imp, "external_model_importance.csv")

    # decile calibration plot (only bins with 11 or more admissions are drawn)
    fig, ax = plt.subplots(figsize=(5, 5))
    for name, yy, pp in (("UCI test", y_te, predict(X_te)), ("MIMIC, transported", y_m, p_m),
                         ("MIMIC 2014 on, recalibrated", y_m[~early], p_late_rc)):
        q = pd.qcut(pp, 10, labels=False, duplicates="drop")
        d = pd.DataFrame({"q": q, "y": yy, "p": pp}).groupby("q").agg(p=("p", "mean"), y=("y", "mean"), n=("y", "size"))
        d = d[d.n >= 11]
        ax.plot(d.p, d.y, "o-", label=name)
    lim = 0.45
    ax.plot([0, lim], [0, lim], "k--", lw=1)
    ax.set(xlim=(0, lim), ylim=(0, lim), xlabel="Predicted risk (decile mean)", ylabel="Observed readmission rate",
           title="Calibration: UCI model on MIMIC-IV")
    ax.legend(frameon=False, fontsize=8)
    fig.tight_layout(); fig.savefig(RESULTS / "external_calibration.png", dpi=200)

    pd.set_option("display.width", 250)
    cols = ["model", "n_admissions", "readmission_rate", "auroc", "auroc_lo", "auroc_hi", "auprc", "calib_intercept",
            "calib_slope", "obs_exp", "brier", "sensitivity", "specificity"]
    print(out[cols].assign(n_admissions=out.n_admissions.map(n_str)).round(3).to_string(index=False))


if __name__ == "__main__":
    run_safely(main)

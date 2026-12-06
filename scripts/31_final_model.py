"""
Step 31: Adopt the 0.687 feature set as the final model, re-evaluate it fully, and run a shuffled-label test.

Final model = CatBoost reference settings + the feature blocks that improved validation AUROC in script 26
(history, elix, ccs, anypos, rawicd, meds, agemid). All of them use only information available at discharge:
past stays of the same patient (ordered by encounter_id), diagnosis codes of this stay, drug fields and age.

  1. Fit on train (early stopping on validation), Platt calibration fitted on validation, Youden threshold and
     risk bands (40th / 80th validation percentiles) chosen on validation. Test set used once.
  2. Test metrics with patient-level bootstrap 95% CIs; paired comparison with the same pipeline on the original
     features.
  3. Subgroup audit (sex, race, age) at the operating threshold.
  4. Shuffled-label test (negative control): labels permuted within train and validation, five seeds, for both
     feature sets. An honest pipeline must fall to about 0.50 on the real test labels; a leak would not.

Outputs (5_results/final_model/): final_metrics.csv, final_vs_original.csv, risk_bands.csv, subgroups.csv,
shuffle_test.csv, calibration_bins.csv, catboost_final.cbm, final_config.json
The interface keeps its own simpler 8-input model (7_interface/model); see the README for why.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, Pool
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score, roc_curve

import ext_common as E

OUT = Path("5_results/final_model"); OUT.mkdir(parents=True, exist_ok=True)
BLOCKS = ["history", "elix", "ccs", "anypos", "rawicd", "meds", "agemid"]
T = E.TARGET
N_BOOT = 1000


def fit(tr, va, feats, cats, y_tr=None, y_va=None, seed=42):
    y_tr = tr[T] if y_tr is None else y_tr
    y_va = va[T] if y_va is None else y_va
    m = CatBoostClassifier(**E.cb_params(np.asarray(y_tr), seed=seed, thread_count=4, early_stopping_rounds=50))
    m.fit(Pool(tr[feats], y_tr, cat_features=cats), eval_set=Pool(va[feats], y_va, cat_features=cats))
    return m


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6); return np.log(p / (1 - p))


def ece(y, p, n=10):
    q = pd.qcut(p, n, duplicates="drop")
    d = pd.DataFrame({"p": p, "y": y, "b": q}).groupby("b", observed=True).agg(mean_pred=("p", "mean"), observed=("y", "mean"), n=("y", "size"))
    return float((d.n * (d.mean_pred - d.observed).abs()).sum() / d.n.sum()), d.reset_index(drop=True)


# ------------------------------------------------------------------ 1. fit final and original
trc, vac, tec, fc, cc = E.build(BLOCKS)
trb, vab, teb, fb, cb_ = E.build(())
assert (tec["patient_nbr"].to_numpy() == teb["patient_nbr"].to_numpy()).all()
m_fin, m_org = fit(trc, vac, fc, cc), fit(trb, vab, fb, cb_)
y_va, y = vac[T].to_numpy(), tec[T].to_numpy()
g = tec["patient_nbr"].to_numpy()

raw_va = m_fin.predict_proba(Pool(vac[fc], cat_features=cc))[:, 1]
raw_te = m_fin.predict_proba(Pool(tec[fc], cat_features=cc))[:, 1]
platt = LogisticRegression(C=1e6).fit(logit(raw_va).reshape(-1, 1), y_va)
cal = lambda r: platt.predict_proba(logit(r).reshape(-1, 1))[:, 1]
p_va, p_te = cal(raw_va), cal(raw_te)
fpr, tpr, thr = roc_curve(y_va, p_va)
t = float(thr[np.argmax(tpr - fpr)])
lo, hi = np.quantile(p_va, [0.4, 0.8])
p_org = m_org.predict_proba(Pool(teb[fb], cat_features=cb_))[:, 1]

# ------------------------------------------------------------------ 2. test metrics with CIs
def all_metrics(yy, pp):
    f = pp >= t
    return dict(auroc=roc_auc_score(yy, pp), auprc=average_precision_score(yy, pp), brier=brier_score_loss(yy, pp),
                ece=ece(yy, pp)[0], sensitivity=f[yy == 1].mean(), specificity=(~f[yy == 0]).mean(), ppv=yy[f].mean(),
                npv=1 - yy[~f].mean(), accuracy=(f == yy).mean(), share_flagged=f.mean())


point = all_metrics(y, p_te)
boot = pd.DataFrame([all_metrics(y[i], p_te[i]) for i in E.patient_boot_idx(g, N_BOOT)])
met = pd.DataFrame({"metric": list(point), "value": list(point.values()),
                    "ci_lo": [boot[k].quantile(.025) for k in point], "ci_hi": [boot[k].quantile(.975) for k in point]})
met.loc[len(met)] = ["threshold (Youden, validation)", t, np.nan, np.nan]
met.loc[len(met)] = ["prevalence (test)", y.mean(), np.nan, np.nan]
met.loc[len(met)] = ["always 'no' accuracy", 1 - y.mean(), np.nan, np.nan]
met.loc[len(met)] = ["trees (early stopping)", m_fin.get_best_iteration() + 1, np.nan, np.nan]
met.round(4).to_csv(OUT / "final_metrics.csv", index=False)
print(met.round(4).to_string(index=False), flush=True)

cmp = []
for name, fn in (("AUROC", roc_auc_score), ("AUPRC", average_precision_score)):
    d, dl, dh = E.paired_diff(y, p_org, raw_te, g, fn, n_boot=N_BOOT)
    cmp.append(dict(metric=name, original_features=fn(y, p_org), final_model=fn(y, raw_te), diff=d, diff_lo=dl, diff_hi=dh))
pd.DataFrame(cmp).round(4).to_csv(OUT / "final_vs_original.csv", index=False)
print(pd.DataFrame(cmp).round(4).to_string(index=False), flush=True)

_, bins = ece(y, p_te)
bins.round(4).to_csv(OUT / "calibration_bins.csv", index=False)
bands = []
for name, m in (("low", p_te < lo), ("moderate", (p_te >= lo) & (p_te < hi)), ("high", p_te >= hi)):
    bands.append(dict(band=name, cutoff_lo=[0, lo, hi][len(bands)], cutoff_hi=[lo, hi, 1][len(bands)], n=int(m.sum()),
                      share=m.mean(), observed_rate=y[m].mean()))
pd.DataFrame(bands).round(4).to_csv(OUT / "risk_bands.csv", index=False)
print(pd.DataFrame(bands).round(4).to_string(index=False), flush=True)

# ------------------------------------------------------------------ 3. subgroups
def age_group(a):
    lo_ = int(a[1:a.index("-")]); return "under 50" if lo_ < 50 else ("50-69" if lo_ < 70 else ("70-79" if lo_ < 80 else "80+"))


tec["age_group"] = tec["age"].map(age_group)
flag = p_te >= t
idx = list(E.patient_boot_idx(g, 300, seed=7))
sg = []
for col, label in (("gender", "sex"), ("race", "race"), ("age_group", "age")):
    for grp in sorted(tec[col].unique()):
        if grp == "Unknown/Invalid":
            continue
        mk = (tec[col] == grp).to_numpy()
        if y[mk].sum() < 2:
            continue
        a, s = [], []
        for r in idx:
            sel = r[mk[r]]
            if 0 < y[sel].sum() < len(sel):
                a.append(roc_auc_score(y[sel], p_te[sel])); s.append(flag[sel][y[sel] == 1].mean())
        sg.append(dict(attribute=label, group=grp, n=int(mk.sum()), positives=int(y[mk].sum()), auroc=roc_auc_score(y[mk], p_te[mk]),
                       auroc_lo=np.percentile(a, 2.5), auroc_hi=np.percentile(a, 97.5), sensitivity=flag[mk][y[mk] == 1].mean(),
                       sens_lo=np.percentile(s, 2.5), sens_hi=np.percentile(s, 97.5), mean_predicted=p_te[mk].mean(),
                       observed=y[mk].mean(), note="too few to conclude (under 30 readmissions)" if y[mk].sum() < 30 else ""))
pd.DataFrame(sg).round(4).to_csv(OUT / "subgroups.csv", index=False)
print(pd.DataFrame(sg).round(3).to_string(index=False), flush=True)

# ------------------------------------------------------------------ 4. shuffled-label test
sh = []
for setname, (tr_, va_, te_, f_, c_) in (("final (0.687 features)", (trc, vac, tec, fc, cc)), ("original features", (trb, vab, teb, fb, cb_))):
    for seed in range(5):
        rng = np.random.default_rng(100 + seed)
        m = fit(tr_, va_, f_, c_, y_tr=rng.permutation(tr_[T].to_numpy()), y_va=rng.permutation(va_[T].to_numpy()), seed=seed)
        a = roc_auc_score(te_[T], m.predict_proba(Pool(te_[f_], cat_features=c_))[:, 1])
        sh.append(dict(feature_set=setname, seed=seed, test_auroc_real_labels=a))
        print(f"shuffle {setname} seed {seed}: {a:.4f}", flush=True)
sh = pd.DataFrame(sh)
summ = sh.groupby("feature_set").test_auroc_real_labels.agg(["mean", "min", "max"]).reset_index()
pd.concat([sh, summ.rename(columns={"mean": "summary_mean", "min": "summary_min", "max": "summary_max"})]).round(4) \
  .to_csv(OUT / "shuffle_test.csv", index=False)
print(summ.round(4).to_string(index=False))

# ------------------------------------------------------------------ save
m_fin.save_model(str(OUT / "catboost_final.cbm"))
(OUT / "final_config.json").write_text(json.dumps(dict(
    blocks=BLOCKS, features=fc, categorical=cc, calibration=dict(coef=float(platt.coef_[0][0]), intercept=float(platt.intercept_[0])),
    threshold=t, band_cutoffs=dict(low=float(lo), high=float(hi)), test_auroc=point["auroc"],
    note="Built by scripts/31_final_model.py. Platt calibration and cut-offs fitted on validation."), indent=1))

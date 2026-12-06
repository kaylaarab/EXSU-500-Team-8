"""
Step 28: Modelling-rigour analyses for the final model (calibrated CatBoost in 7_interface/).
Every choice (thresholds, recalibration, conformal quantiles) is fitted on VALIDATION and applied once to test.

(a) Sex-sensitivity gap: mitigation options compared with the current single threshold
    F0  one global threshold (current; Youden on validation)
    F1  Fairlearn ThresholdOptimizer, constraint = true-positive-rate parity, fitted on validation
    F2  sex-specific thresholds chosen on validation so both sexes reach the overall validation sensitivity
    F3  sex-specific Platt recalibration on validation, then the global threshold
    F4  "fairness through unawareness": CatBoost refit WITHOUT the gender feature, own Platt + Youden threshold
    Reported: test sensitivity for women and men, gap with 95% patient-bootstrap CI, overall sensitivity,
    specificity, PPV and share flagged. Note F1-F3 use sex at prediction time, which needs ethical review.
(b) Calibration within subgroups (sex, age band): observed vs mean predicted, calibration intercept and slope,
    expected calibration error (10 bins).
(c) Conformal prediction (split conformal, calibration = validation, alpha = 0.10): marginal and Mondrian
    (class-conditional) versions. Reported on test: coverage overall, by true class and by sex; share of
    single-label vs "uncertain" (both labels) prediction sets.
(d) Pseudo-temporal validation: patients ordered by their first encounter_id (assumed chronological);
    earliest 70% train, next 15% validation, latest 15% test. Compared with a random patient split of the
    same sizes, same recipe.
(e) Pseudo-external validation: hold out one admission source at a time (emergency room, physician referral,
    transfer from another hospital). Patients with any held-out encounter are removed from training. AUROC on
    the held-out source vs AUROC of the main model on the same source in the main test set.

Outputs: 5_results/extended/sex_gap_mitigation.csv, subgroup_calibration.csv, conformal.csv, temporal_external.csv
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, Pool
from fairlearn.postprocessing import ThresholdOptimizer
from sklearn.base import BaseEstimator, ClassifierMixin
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.model_selection import GroupShuffleSplit

sys.path.insert(0, "scripts")
from ext_common import RAW, TARGET, cb_params, patient_boot_idx, prep  # noqa: E402

OUT = Path("5_results/extended"); OUT.mkdir(parents=True, exist_ok=True)
TH = 2
cfg = json.loads(Path("7_interface/model/config.json").read_text())
feats, cats = cfg["features"], cfg["categorical"]
model = CatBoostClassifier(); model.load_model("7_interface/model/catboost.cbm")
tr, va, te = [pd.read_csv(f"data/{s}.csv", keep_default_na=False) for s in ("train", "val", "test")]
lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
sig = lambda z: 1 / (1 + np.exp(-z))


def calibrated(m, d, coef, icpt, fs=feats, cs=cats):
    return sig(coef * lg(m.predict_proba(Pool(d[fs], cat_features=cs))[:, 1]) + icpt)


p_va = calibrated(model, va, cfg["calibration"]["coef"], cfg["calibration"]["intercept"])
p_te = calibrated(model, te, cfg["calibration"]["coef"], cfg["calibration"]["intercept"])
y_va, y_te = va[TARGET].to_numpy(), te[TARGET].to_numpy()
s_va, s_te = va["gender"].to_numpy(), te["gender"].to_numpy()
g_te = te["patient_nbr"].to_numpy()
T0 = cfg["metrics"]["threshold"]
boots = list(patient_boot_idx(g_te, n_boot=1000, seed=11))

# ---------------- (a) sex gap ----------------
def summarize(name, flag, note=""):
    def sens(mask, f=flag, y=y_te):
        return f[mask & (y == 1)].mean()
    W, M = s_te == "Female", s_te == "Male"
    gaps = []
    for i in boots:
        f, y, s = flag[i], y_te[i], s_te[i]
        gaps.append(f[(s == "Female") & (y == 1)].mean() - f[(s == "Male") & (y == 1)].mean())
    tp = (flag & (y_te == 1)).sum()
    return dict(method=name, sens_women=sens(W), sens_men=sens(M), gap=sens(W) - sens(M),
                gap_lo=np.percentile(gaps, 2.5), gap_hi=np.percentile(gaps, 97.5),
                sens_all=flag[y_te == 1].mean(), spec_all=(~flag)[y_te == 0].mean(),
                ppv_all=tp / flag.sum(), share_flagged=flag.mean(), note=note)


rows = [summarize("F0 one global threshold (current)", p_te >= T0, f"threshold {T0:.3f}")]


class Passthrough(BaseEstimator, ClassifierMixin):
    """Lets Fairlearn post-process precomputed probabilities (column 0 of X)."""
    def fit(self, X, y):
        self.classes_ = np.array([0, 1]); return self

    def predict_proba(self, X):
        p = np.asarray(X)[:, 0]; return np.column_stack([1 - p, p])

    def predict(self, X):
        return (np.asarray(X)[:, 0] >= 0.5).astype(int)


to = ThresholdOptimizer(estimator=Passthrough().fit(None, None), constraints="true_positive_rate_parity",
                        objective="balanced_accuracy_score", prefit=True, predict_method="predict_proba")
to.fit(p_va.reshape(-1, 1), y_va, sensitive_features=s_va)
f1 = to.predict(p_te.reshape(-1, 1), sensitive_features=s_te, random_state=0).astype(bool)
rows.append(summarize("F1 Fairlearn ThresholdOptimizer (TPR parity, fitted on validation)", f1, "randomised thresholds per sex"))

target_sens = (p_va >= T0)[y_va == 1].mean()
cuts = {}
for s in ("Female", "Male"):
    ps = np.sort(p_va[(s_va == s) & (y_va == 1)])[::-1]
    cuts[s] = ps[int(np.ceil(target_sens * len(ps))) - 1]
f2 = p_te >= np.array([cuts.get(s, T0) for s in s_te])
rows.append(summarize("F2 sex-specific thresholds (equal sensitivity on validation)", f2,
                      f"women {cuts['Female']:.3f}, men {cuts['Male']:.3f}"))

raw_va, raw_te = lg(model.predict_proba(Pool(va[feats], cat_features=cats))[:, 1]), lg(model.predict_proba(Pool(te[feats], cat_features=cats))[:, 1])
p3 = np.empty_like(p_te)
for s in ("Female", "Male"):
    c = LogisticRegression(C=1e6).fit(raw_va[s_va == s].reshape(-1, 1), y_va[s_va == s])
    p3[s_te == s] = c.predict_proba(raw_te[s_te == s].reshape(-1, 1))[:, 1]
p3[~np.isin(s_te, ["Female", "Male"])] = p_te[~np.isin(s_te, ["Female", "Male"])]
rows.append(summarize("F3 sex-specific recalibration + global threshold", p3 >= T0))

f_nog = [f for f in feats if f != "gender"]; c_nog = [c for c in cats if c != "gender"]
m4 = CatBoostClassifier(**cb_params(tr[TARGET].to_numpy(), thread_count=TH, early_stopping_rounds=50))
m4.fit(Pool(tr[f_nog], tr[TARGET], cat_features=c_nog), eval_set=Pool(va[f_nog], va[TARGET], cat_features=c_nog))
c4 = LogisticRegression(C=1e6).fit(lg(m4.predict_proba(Pool(va[f_nog], cat_features=c_nog))[:, 1]).reshape(-1, 1), y_va)
q4v = calibrated(m4, va, c4.coef_[0][0], c4.intercept_[0], f_nog, c_nog)
q4t = calibrated(m4, te, c4.coef_[0][0], c4.intercept_[0], f_nog, c_nog)
fpr, tpr, th = roc_curve(y_va, q4v); t4 = th[np.argmax(tpr - fpr)]
rows.append(summarize("F4 model without the gender feature", q4t >= t4, f"test AUROC {roc_auc_score(y_te, q4t):.4f} vs {roc_auc_score(y_te, p_te):.4f}"))
G = pd.DataFrame(rows)
G.round(4).to_csv(OUT / "sex_gap_mitigation.csv", index=False)
print(G.drop(columns="note").round(3).to_string(index=False), flush=True)

# ---------------- (b) subgroup calibration ----------------
age_band = te["age"].map(lambda a: "under 50" if a in ("[0-10)", "[10-20)", "[20-30)", "[30-40)", "[40-50)") else
                         "50-69" if a in ("[50-60)", "[60-70)") else "70-79" if a == "[70-80)" else "80+").to_numpy()


def calib(y, p):
    lr = LogisticRegression(C=1e6).fit(lg(p).reshape(-1, 1), y)
    bins = np.minimum((p * 10).astype(int), 9)
    ece = sum(abs(y[bins == b].mean() - p[bins == b].mean()) * (bins == b).mean() for b in np.unique(bins))
    off = LogisticRegression(C=1e6).fit(np.zeros((len(y), 1)), y, sample_weight=None)  # noqa: F841 (placeholder for clarity)
    citl = np.log(y.mean() / (1 - y.mean())) - np.log(p.mean() / (1 - p.mean()))
    return dict(n=len(y), observed=y.mean(), mean_predicted=p.mean(), calibration_in_the_large=citl,
                slope=lr.coef_[0][0], ece=ece)


cal_rows = [dict(group="all", **calib(y_te, p_te))]
for name, arr in (("sex", s_te), ("age", age_band)):
    for v in sorted(set(arr)):
        m = arr == v
        if m.sum() > 500:
            cal_rows.append(dict(group=f"{name}: {v}", **calib(y_te[m], p_te[m])))
C = pd.DataFrame(cal_rows)
C.round(4).to_csv(OUT / "subgroup_calibration.csv", index=False)
print("\n", C.round(3).to_string(index=False), flush=True)

# ---------------- (c) conformal ----------------
alpha = 0.10
score_va = np.where(y_va == 1, 1 - p_va, p_va)          # nonconformity = 1 - p(true class)


def qhat(scores):
    n = len(scores); return np.quantile(scores, min(1, np.ceil((n + 1) * (1 - alpha)) / n), method="higher")


conf_rows = []
for kind in ("marginal", "Mondrian (class-conditional)"):
    if kind == "marginal":
        q0 = q1 = qhat(score_va)
    else:
        q0, q1 = qhat(score_va[y_va == 0]), qhat(score_va[y_va == 1])
    in0 = p_te <= q0            # label 0 in set if 1 - p(0) = p <= q0
    in1 = (1 - p_te) <= q1      # label 1 in set if 1 - p <= q1
    covered = np.where(y_te == 1, in1, in0)
    size = in0.astype(int) + in1.astype(int)
    r = dict(method=kind, alpha=alpha, q_label0=q0, q_label1=q1, coverage=covered.mean(),
             coverage_readmitted=covered[y_te == 1].mean(), coverage_not_readmitted=covered[y_te == 0].mean(),
             coverage_women=covered[s_te == "Female"].mean(), coverage_men=covered[s_te == "Male"].mean(),
             share_single_no=((size == 1) & in0).mean(), share_single_yes=((size == 1) & in1).mean(),
             share_both_uncertain=(size == 2).mean(), share_empty=(size == 0).mean())
    conf_rows.append(r)
K = pd.DataFrame(conf_rows)
K.round(4).to_csv(OUT / "conformal.csv", index=False)
print("\n", K.round(3).to_string(index=False), flush=True)

# ---------------- (d)+(e) temporal and external ----------------
raw = pd.read_csv(RAW, usecols=["encounter_id"])
df = prep.load_and_clean(RAW)
df["_enc"] = raw.loc[df.index, "encounter_id"].to_numpy()
y_all = df[TARGET].to_numpy()


def fit_eval(trd, vad, ted):
    m = CatBoostClassifier(**cb_params(trd[TARGET].to_numpy(), thread_count=TH, early_stopping_rounds=50))
    m.fit(Pool(trd[feats], trd[TARGET], cat_features=cats), eval_set=Pool(vad[feats], vad[TARGET], cat_features=cats))
    p = m.predict_proba(Pool(ted[feats], cat_features=cats))[:, 1]
    gg = ted["patient_nbr"].to_numpy(); yy = ted[TARGET].to_numpy()
    bs = [roc_auc_score(yy[i], p[i]) for i in list(patient_boot_idx(gg, 300, 5))]
    return roc_auc_score(yy, p), np.percentile(bs, 2.5), np.percentile(bs, 97.5)


shift_rows = []
first = df.groupby("patient_nbr")["_enc"].min().sort_values()
pats = first.index.to_numpy(); n = len(pats)
tr_p, va_p, te_p = pats[: int(0.7 * n)], pats[int(0.7 * n): int(0.85 * n)], pats[int(0.85 * n):]
sets = [df[df.patient_nbr.isin(s)] for s in (tr_p, va_p, te_p)]
a, lo, hi = fit_eval(*sets)
shift_rows.append(dict(analysis="pseudo-temporal (latest 15% of patients as test)", test_n=len(sets[2]),
                       test_prevalence=sets[2][TARGET].mean(), auroc=a, auroc_lo=lo, auroc_hi=hi))
gss = GroupShuffleSplit(n_splits=1, test_size=0.15, random_state=1)
rest, tst = next(gss.split(df, groups=df.patient_nbr)); rest_df = df.iloc[rest]
a2, b2 = next(GroupShuffleSplit(n_splits=1, test_size=0.15 / 0.85, random_state=1).split(rest_df, groups=rest_df.patient_nbr))
a, lo, hi = fit_eval(rest_df.iloc[a2], rest_df.iloc[b2], df.iloc[tst])
shift_rows.append(dict(analysis="random patient split, same sizes (comparison)", test_n=len(tst),
                       test_prevalence=df.iloc[tst][TARGET].mean(), auroc=a, auroc_lo=lo, auroc_hi=hi))
print(pd.DataFrame(shift_rows).round(4).to_string(index=False), flush=True)

SOURCES = {"admission_source_7": "emergency room", "admission_source_1": "physician referral",
           "admission_source_4": "transfer from another hospital"}
for code, label in SOURCES.items():
    held = df[df.admission_source_id == code]
    held_pats = set(held.patient_nbr)
    pool = df[~df.patient_nbr.isin(held_pats)]
    i_tr, i_va = next(GroupShuffleSplit(n_splits=1, test_size=0.15, random_state=3).split(pool, groups=pool.patient_nbr))
    a, lo, hi = fit_eval(pool.iloc[i_tr], pool.iloc[i_va], held)
    m_in = te.admission_source_id.to_numpy() == code
    in_dist = roc_auc_score(y_te[m_in], p_te[m_in]) if m_in.sum() > 200 else np.nan
    shift_rows.append(dict(analysis=f"pseudo-external: admission source '{label}' held out", test_n=len(held),
                           test_prevalence=held[TARGET].mean(), auroc=a, auroc_lo=lo, auroc_hi=hi,
                           in_distribution_auroc_same_source=in_dist, train_n=len(pool)))
    print(shift_rows[-1], flush=True)
S = pd.DataFrame(shift_rows)
S.round(4).to_csv(OUT / "temporal_external.csv", index=False)
print("\n", S.round(4).to_string(index=False))

"""Step 23: re-check the payer/specialty decision (log E27) WITHOUT the test set.

E27 compared the two feature sets on the 14,913 test rows, so the test set informed which
features were kept. This script repeats the comparison using only training and validation data.
Early stopping: an inner 15% patient-level slice of TRAIN. Scoring: the VALIDATION set.
Same cohort, same patient-level split, same CatBoost settings as scripts/07_sensitivity.py."""
import importlib.util, numpy as np, pandas as pd
from catboost import CatBoostClassifier, Pool
from sklearn.metrics import roc_auc_score
spec = importlib.util.spec_from_file_location("prep", "scripts/01_preprocess.py")
prep = importlib.util.module_from_spec(spec); spec.loader.exec_module(prep)
RAW, T = "data/diabetic_data.csv", "readmit_30d"
rng = np.random.default_rng(42)

def build(keep):
    drop = ["weight"] + ([] if keep else ["payer_code", "medical_specialty"])
    df = prep.load_and_clean(RAW, drop_cols=drop)
    return prep.patient_level_split(df)

def fit_score(tr, va):
    pats = tr["patient_nbr"].unique(); r = np.random.default_rng(7); r.shuffle(pats)
    inner = set(pats[: int(0.15 * len(pats))])
    es, fit = tr[tr.patient_nbr.isin(inner)], tr[~tr.patient_nbr.isin(inner)]
    drop = [T, "patient_nbr"]
    X = [d.drop(columns=[c for c in drop if c in d]) for d in (fit, es, va)]
    cats = X[0].select_dtypes(exclude="number").columns.tolist()
    for d in X:
        for c in cats: d[c] = d[c].astype(str)
    P = [Pool(x, d[T], cat_features=cats) for x, d in zip(X, (fit, es, va))]
    m = CatBoostClassifier(depth=4, learning_rate=0.1, iterations=1000, eval_metric="AUC",
                           scale_pos_weight=(fit[T] == 0).sum() / (fit[T] == 1).sum(),
                           random_seed=42, verbose=False, early_stopping_rounds=50)
    m.fit(P[0], eval_set=P[1])
    return m.predict_proba(P[2])[:, 1]

trA, vaA, teA = build(False); pA = fit_score(trA, vaA)
trB, vaB, teB = build(True);  pB = fit_score(trB, vaB)
assert (vaA.patient_nbr.values == vaB.patient_nbr.values).all()
y, g = vaA[T].to_numpy(), vaA.patient_nbr.to_numpy()
aA, aB = roc_auc_score(y, pA), roc_auc_score(y, pB)
df = pd.DataFrame({"y": y, "a": pA, "b": pB, "g": g}); by = [d for _, d in df.groupby("g")]
diffs = []
for _ in range(1000):
    d = pd.concat([by[i] for i in rng.integers(0, len(by), len(by))])
    diffs.append(roc_auc_score(d.y, d.b) - roc_auc_score(d.y, d.a))
lo, hi = np.percentile(diffs, [2.5, 97.5])
print(f"VALIDATION n={len(y)} patients={len(by)}  A dropped={aA:.4f}  B kept={aB:.4f}  diff={aB-aA:+.4f}  95% CI [{lo:+.4f}, {hi:+.4f}]")
print("test rows untouched:", len(teA))

import os
os.makedirs("5_results/ablations", exist_ok=True)
pd.DataFrame([dict(comparison="payer_code + medical_specialty kept vs dropped", split="validation",
                   n_encounters=len(y), n_patients=len(by), auroc_dropped=aA, auroc_kept=aB,
                   paired_diff=aB - aA, diff_ci_lo=lo, diff_ci_hi=hi)]
             ).to_csv("5_results/ablations/validation_feature_check.csv", index=False)
print("Saved 5_results/ablations/validation_feature_check.csv")

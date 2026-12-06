"""
Step 24: (a) How stable are the SHAP top features when the model is retrained? (b) What does dropping
payer_code (an insurance / socioeconomic proxy) cost?

(a) SHAP stability (cf. Salim & Ibrahim 2026): retrain CatBoost (same settings as the final model,
    fixed 450 trees, no early stopping) on N_BOOT patient-level bootstrap resamples of the TRAINING set.
    For each refit, compute mean |SHAP| on a fixed random sample of 3,000 validation encounters and rank
    the features. Report how often each feature is in the top 10, its median rank and IQR.
(b) No-payer sensitivity analysis: refit the final-model recipe (early stopping on validation) with
    (1) all features, (2) without payer_code, (3) without payer_code and medical_specialty; score each once
    on test; paired patient-bootstrap AUROC/AUPRC differences vs (1).

Outputs: 5_results/extended/shap_stability.csv, shap_stability.png, no_payer_sensitivity.csv
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, Pool
from sklearn.metrics import average_precision_score, roc_auc_score

sys.path.insert(0, "scripts")
from ext_common import cb_params, paired_diff  # noqa: E402

OUT = Path("5_results/extended"); OUT.mkdir(parents=True, exist_ok=True)
TARGET, N_BOOT = "readmit_30d", 30
tr, va, te = [pd.read_csv(f"data/{s}.csv", keep_default_na=False) for s in ("train", "val", "test")]
feats = [c for c in tr.columns if c not in (TARGET, "patient_nbr")]
cats = tr[feats].select_dtypes(exclude="number").columns.tolist()

# ---------- (a) SHAP stability ----------
rng = np.random.default_rng(42)
sample = va.sample(3000, random_state=42)
pool_s = Pool(sample[feats], cat_features=cats)
pats = tr["patient_nbr"].unique()
rows_by_pat = tr.groupby("patient_nbr").indices
ranks = []
for b in range(N_BOOT):
    pick = rng.choice(pats, len(pats), replace=True)
    idx = np.concatenate([rows_by_pat[p] for p in pick])
    d = tr.iloc[idx]
    m = CatBoostClassifier(**cb_params(d[TARGET].to_numpy(), seed=b, iterations=450, thread_count=2))
    m.fit(Pool(d[feats], d[TARGET], cat_features=cats))
    sv = m.get_feature_importance(pool_s, type="ShapValues")[:, :-1]
    imp = pd.Series(np.abs(sv).mean(0), index=feats)
    ranks.append(imp.rank(ascending=False, method="min"))
    if b % 10 == 0:
        print(f"bootstrap refit {b + 1}/{N_BOOT}: top 5 = {list(imp.sort_values(ascending=False).index[:5])}", flush=True)
R = pd.DataFrame(ranks)
stab = pd.DataFrame({"top10_frequency": (R <= 10).mean(), "top5_frequency": (R <= 5).mean(),
                     "median_rank": R.median(), "rank_q25": R.quantile(0.25), "rank_q75": R.quantile(0.75)})
stab = stab.sort_values(["median_rank", "top10_frequency"], ascending=[True, False])
stab.round(3).to_csv(OUT / "shap_stability.csv")
print("\nSHAP stability (top 15):\n", stab.head(15).round(2).to_string())

top = stab.head(15).iloc[::-1]
fig, ax = plt.subplots(figsize=(6, 4.5))
ax.barh(top.index, top.top10_frequency * 100, color="#1f4e79")
for i, (f, r) in enumerate(top.iterrows()):
    ax.text(r.top10_frequency * 100 + 1, i, f"median rank {r.median_rank:.0f}", va="center", fontsize=7)
ax.set_xlim(0, 125); ax.set_xlabel(f"% of {N_BOOT} bootstrap refits in which the feature is in the SHAP top 10")
ax.set_title("Stability of SHAP feature ranking", fontsize=9)
fig.tight_layout(); fig.savefig(OUT / "shap_stability.png", dpi=200)

# ---------- (b) no-payer sensitivity ----------
def fit_score(fs):
    cs = [c for c in cats if c in fs]
    m = CatBoostClassifier(**cb_params(tr[TARGET].to_numpy(), thread_count=2, early_stopping_rounds=50))
    m.fit(Pool(tr[fs], tr[TARGET], cat_features=cs), eval_set=Pool(va[fs], va[TARGET], cat_features=cs))
    return m.predict_proba(Pool(te[fs], cat_features=cs))[:, 1]


variants = {"all features": feats,
            "without payer_code": [f for f in feats if f != "payer_code"],
            "without payer_code and medical_specialty": [f for f in feats if f not in ("payer_code", "medical_specialty")]}
preds = {k: fit_score(v) for k, v in variants.items()}
y, g = te[TARGET].to_numpy(), te["patient_nbr"].to_numpy()
rows = []
for k, p in preds.items():
    da = paired_diff(y, preds["all features"], p, g, roc_auc_score)
    dp = paired_diff(y, preds["all features"], p, g, average_precision_score)
    rows.append(dict(variant=k, auroc=roc_auc_score(y, p), auprc=average_precision_score(y, p),
                     d_auroc=da[0], d_auroc_lo=da[1], d_auroc_hi=da[2], d_auprc=dp[0], d_auprc_lo=dp[1], d_auprc_hi=dp[2]))
res = pd.DataFrame(rows)
res.round(4).to_csv(OUT / "no_payer_sensitivity.csv", index=False)
print("\nNo-payer sensitivity:\n", res.round(4).to_string(index=False))

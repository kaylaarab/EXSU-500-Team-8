"""
Step 25: Repeated patient-grouped cross-validation, and a direct measurement of row-level leakage.

Why: the headline table comes from ONE split; tiny differences (0.676 vs 0.677) are refit noise. Here every
model is evaluated over 5-fold GroupKFold (grouped by patient_nbr) x 3 random seeds = 15 folds, on the
pooled TRAIN+VALIDATION encounters (84,430). The held-out test set is not touched.

Models (fixed settings already chosen on validation in scripts 02/05; no re-tuning per fold):
  Logistic regression (balanced), XGBoost (depth 5, 400 trees, lr 0.03), CatBoost (depth 4, lr 0.1,
  450 trees), LightGBM (new, num_leaves 31, lr 0.05, 400 trees, balanced).
Reported: mean, SD and 2.5/97.5 percentiles of fold AUROC / AUPRC; paired fold-wise difference vs CatBoost.

Leakage measurement: the same CatBoost and logistic-regression recipes under plain row-level KFold
(5 folds, seed 0, patients allowed in both train and test folds). The difference row-level minus
grouped is the optimism that a row-level split adds on this dataset.

Outputs: 5_results/extended/grouped_cv_folds.csv, grouped_cv_summary.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, Pool
from lightgbm import LGBMClassifier
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import GroupKFold, KFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

sys.path.insert(0, "scripts")
from ext_common import cb_params  # noqa: E402

OUT = Path("5_results/extended"); OUT.mkdir(parents=True, exist_ok=True)
TARGET = "readmit_30d"
pool = pd.concat([pd.read_csv(f"data/{s}.csv", keep_default_na=False) for s in ("train", "val")], ignore_index=True)
feats = [c for c in pool.columns if c not in (TARGET, "patient_nbr")]
cats = pool[feats].select_dtypes(exclude="number").columns.tolist()
nums = [c for c in feats if c not in cats]
X, y, g = pool[feats], pool[TARGET].to_numpy(), pool["patient_nbr"].to_numpy()
print(f"pooled train+val: {len(pool):,} encounters, {len(np.unique(g)):,} patients")


def onehot():
    return ColumnTransformer([("num", StandardScaler(), nums), ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=10), cats)])


def fit_predict(name, Xtr, ytr, Xte, seed):
    spw = float((ytr == 0).sum() / (ytr == 1).sum())
    if name == "Logistic regression":
        m = Pipeline([("p", onehot()), ("c", LogisticRegression(max_iter=2000, class_weight="balanced", C=1.0))])
    elif name == "XGBoost":
        m = Pipeline([("p", onehot()), ("c", XGBClassifier(max_depth=5, n_estimators=400, learning_rate=0.03, subsample=0.8,
                                                           colsample_bytree=0.8, scale_pos_weight=spw, random_state=seed, n_jobs=2))])
    elif name == "LightGBM":
        Xtr, Xte = Xtr.copy(), Xte.copy()
        for c in cats:
            Xtr[c] = Xtr[c].astype("category"); Xte[c] = pd.Categorical(Xte[c].where(Xte[c].isin(Xtr[c].cat.categories)), categories=Xtr[c].cat.categories)
        m = LGBMClassifier(num_leaves=31, learning_rate=0.05, n_estimators=400, subsample=0.8, subsample_freq=1,
                           colsample_bytree=0.8, min_child_samples=50, cat_smooth=20, class_weight="balanced",
                           random_state=seed, n_jobs=2, verbose=-1)
        m.fit(Xtr, ytr)
        return m.predict_proba(Xte)[:, 1]
    elif name == "CatBoost":
        m = CatBoostClassifier(**cb_params(ytr, seed=seed, iterations=450, thread_count=2))
        m.fit(Pool(Xtr, ytr, cat_features=cats))
        return m.predict_proba(Pool(Xte, cat_features=cats))[:, 1]
    m.fit(Xtr, ytr)
    return m.predict_proba(Xte)[:, 1]


rows = []
MODELS = ["Logistic regression", "XGBoost", "LightGBM", "CatBoost"]
for seed in (0, 1, 2):
    # GroupKFold has no shuffle in older sklearn; shuffle patients ourselves
    rng = np.random.default_rng(seed)
    perm_pat = {p: i for i, p in enumerate(rng.permutation(np.unique(g)))}
    g_perm = np.array([perm_pat[p] for p in g])
    splits = {"grouped (by patient)": list(GroupKFold(n_splits=5).split(X, y, g_perm)),
              "row-level (leaky)": list(KFold(n_splits=5, shuffle=True, random_state=seed).split(X, y)) if seed == 0 else []}
    for scheme, folds in splits.items():
        for k, (a, b) in enumerate(folds):
            overlap = len(set(g[a]) & set(g[b]))
            for name in MODELS:
                if scheme.startswith("row") and name not in ("CatBoost", "Logistic regression"):
                    continue
                p = fit_predict(name, X.iloc[a], y[a], X.iloc[b], seed)
                rows.append(dict(scheme=scheme, seed=seed, fold=k, model=name, n_test=len(b), shared_patients=overlap,
                                 auroc=roc_auc_score(y[b], p), auprc=average_precision_score(y[b], p)))
            print(f"seed {seed} {scheme} fold {k}: " + ", ".join(f"{r['model']} {r['auroc']:.4f}" for r in rows[-4:] if r["fold"] == k and r["scheme"] == scheme), flush=True)
            pd.DataFrame(rows).to_csv(OUT / "grouped_cv_folds.csv", index=False)

F = pd.DataFrame(rows)
F.round(5).to_csv(OUT / "grouped_cv_folds.csv", index=False)
summ = []
for (scheme, model), d in F.groupby(["scheme", "model"]):
    ref = F[(F.scheme == scheme) & (F.model == "CatBoost")].set_index(["seed", "fold"])
    diff = d.set_index(["seed", "fold"]).auroc - ref.auroc
    summ.append(dict(scheme=scheme, model=model, folds=len(d), auroc_mean=d.auroc.mean(), auroc_sd=d.auroc.std(),
                     auroc_p2_5=d.auroc.quantile(0.025), auroc_p97_5=d.auroc.quantile(0.975), auprc_mean=d.auprc.mean(), auprc_sd=d.auprc.std(),
                     diff_vs_catboost_mean=diff.mean(), diff_vs_catboost_sd=diff.std(),
                     folds_better_than_catboost=int((diff > 0).sum())))
S = pd.DataFrame(summ).sort_values(["scheme", "auroc_mean"], ascending=[True, False])
# leakage optimism: row-level minus grouped, same model and seed
for model in ("CatBoost", "Logistic regression"):
    r = F[(F.model == model) & F.scheme.str.startswith("row") & (F.seed == 0)].auroc.mean()
    gg = F[(F.model == model) & F.scheme.str.startswith("grouped") & (F.seed == 0)].auroc.mean()
    S.loc[(S.model == model) & S.scheme.str.startswith("row"), "optimism_vs_grouped"] = r - gg
S.round(4).to_csv(OUT / "grouped_cv_summary.csv", index=False)
print("\n", S.round(4).to_string(index=False))

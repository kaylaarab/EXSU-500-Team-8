"""
Step 27: More model families and stronger tuning, against the final CatBoost recipe.

All tuning and early stopping use the VALIDATION set; each candidate is scored ONCE on test and compared
with the CatBoost reference by a paired patient-level bootstrap (1,000 resamples).

  M0  CatBoost reference (depth 4, lr 0.1, class weights, early stopping on validation) = final-model recipe
  M1  LightGBM, Bayesian (Optuna TPE) search, 30 trials, selected on validation AUROC
  M2  CatBoost, Bayesian (Optuna TPE) search, 25 trials (depth, lr, l2, bagging temperature, random strength)
  M3  CatBoost with focal loss (gamma 2) instead of class weights
  M4  Undersampling-bagging: 10 CatBoost models, each on all readmissions + an equal random sample of
      non-readmissions (patient-level), averaged (Zhao et al. 2019 style)
  M5  Diverse stack: logistic-regression meta-learner on validation predictions of LogReg, XGBoost,
      LightGBM, CatBoost and an MLP (meta-learner fitted on validation, as in script 22)
  --  TabPFN: not run (the model weights require a personal Prior Labs licence key; see README)

Outputs: 5_results/extended/models_and_tuning.csv, optuna_trials_lightgbm.csv, optuna_trials_catboost.csv
"""
import sys
from pathlib import Path

import numpy as np
import optuna
import pandas as pd
from catboost import CatBoostClassifier, Pool
from lightgbm import LGBMClassifier, early_stopping
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

sys.path.insert(0, "scripts")
from ext_common import cb_params, paired_diff  # noqa: E402

optuna.logging.set_verbosity(optuna.logging.WARNING)
OUT = Path("5_results/extended"); OUT.mkdir(parents=True, exist_ok=True)
TARGET, TH = "readmit_30d", 2
tr, va, te = [pd.read_csv(f"data/{s}.csv", keep_default_na=False) for s in ("train", "val", "test")]
feats = [c for c in tr.columns if c not in (TARGET, "patient_nbr")]
cats = tr[feats].select_dtypes(exclude="number").columns.tolist()
nums = [c for c in feats if c not in cats]
y_tr, y_va, y_te = (d[TARGET].to_numpy() for d in (tr, va, te))
g_te = te["patient_nbr"].to_numpy()
P = {k: Pool(d[feats], d[TARGET], cat_features=cats) for k, d in (("tr", tr), ("va", va), ("te", te))}
spw = float((y_tr == 0).sum() / (y_tr == 1).sum())
val_pred, test_pred, notes = {}, {}, {}


def cb(**kw):
    m = CatBoostClassifier(**cb_params(y_tr, thread_count=TH, early_stopping_rounds=50, **kw)).fit(P["tr"], eval_set=P["va"])
    return m, m.predict_proba(P["va"])[:, 1], m.predict_proba(P["te"])[:, 1]


# M0 reference
m0, val_pred["M0"], test_pred["M0"] = cb()
notes["M0"] = f"CatBoost reference, {m0.get_best_iteration()} trees"
print("M0 done", roc_auc_score(y_va, val_pred["M0"]), flush=True)

# M1 LightGBM + Optuna
def lgb_frames():
    out = []
    for d in (tr, va, te):
        X = d[feats].copy()
        for c in cats:
            X[c] = pd.Categorical(X[c], categories=sorted(tr[c].unique()))
        out.append(X)
    return out


Xl_tr, Xl_va, Xl_te = lgb_frames()


def lgb_model(p, seed=42):
    return LGBMClassifier(n_estimators=3000, learning_rate=p["lr"], num_leaves=p["leaves"], min_child_samples=p["mcs"],
                          subsample=p["subsample"], subsample_freq=1, colsample_bytree=p["colsample"], reg_lambda=p["l2"],
                          cat_smooth=p["cat_smooth"], min_data_per_group=p["mdpg"], scale_pos_weight=spw,
                          random_state=seed, n_jobs=TH, verbose=-1)


def lgb_obj(trial):
    p = dict(lr=trial.suggest_float("lr", 0.01, 0.1, log=True), leaves=trial.suggest_int("leaves", 8, 128, log=True),
             mcs=trial.suggest_int("mcs", 20, 400, log=True), subsample=trial.suggest_float("subsample", 0.5, 1.0),
             colsample=trial.suggest_float("colsample", 0.3, 1.0), l2=trial.suggest_float("l2", 1e-3, 30, log=True),
             cat_smooth=trial.suggest_float("cat_smooth", 1, 100, log=True), mdpg=trial.suggest_int("mdpg", 20, 400, log=True))
    m = lgb_model(p).fit(Xl_tr, y_tr, eval_set=[(Xl_va, y_va)], eval_metric="auc", callbacks=[early_stopping(100, verbose=False)])
    trial.set_user_attr("trees", m.best_iteration_)
    return roc_auc_score(y_va, m.predict_proba(Xl_va)[:, 1])


st = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=42))
st.optimize(lgb_obj, n_trials=30)
st.trials_dataframe().to_csv(OUT / "optuna_trials_lightgbm.csv", index=False)
bp = {k: st.best_params[k] for k in st.best_params}
m1 = lgb_model(bp).fit(Xl_tr, y_tr, eval_set=[(Xl_va, y_va)], eval_metric="auc", callbacks=[early_stopping(100, verbose=False)])
val_pred["M1"], test_pred["M1"] = m1.predict_proba(Xl_va)[:, 1], m1.predict_proba(Xl_te)[:, 1]
notes["M1"] = f"LightGBM Optuna best {bp}, {m1.best_iteration_} trees"
print("M1 done", st.best_value, flush=True)

# M2 CatBoost + Optuna
def cb_obj(trial):
    kw = dict(depth=trial.suggest_int("depth", 3, 8), learning_rate=trial.suggest_float("learning_rate", 0.02, 0.2, log=True),
              l2_leaf_reg=trial.suggest_float("l2_leaf_reg", 1, 30, log=True),
              bagging_temperature=trial.suggest_float("bagging_temperature", 0, 3),
              random_strength=trial.suggest_float("random_strength", 0.1, 5, log=True))
    m = CatBoostClassifier(**cb_params(y_tr, thread_count=TH, early_stopping_rounds=50, **kw)).fit(P["tr"], eval_set=P["va"])
    return roc_auc_score(y_va, m.predict_proba(P["va"])[:, 1])


st2 = optuna.create_study(direction="maximize", sampler=optuna.samplers.TPESampler(seed=42))
st2.enqueue_trial(dict(depth=4, learning_rate=0.1, l2_leaf_reg=3, bagging_temperature=1, random_strength=1))
st2.optimize(cb_obj, n_trials=25)
st2.trials_dataframe().to_csv(OUT / "optuna_trials_catboost.csv", index=False)
m2, val_pred["M2"], test_pred["M2"] = cb(**st2.best_params)
notes["M2"] = f"CatBoost Optuna best {st2.best_params}"
print("M2 done", st2.best_value, flush=True)

# M3 focal loss
try:
    m3 = CatBoostClassifier(depth=4, learning_rate=0.1, iterations=1000, loss_function="Focal:focal_alpha=0.75;focal_gamma=2",
                            eval_metric="AUC", random_seed=42, verbose=False, thread_count=TH, early_stopping_rounds=50)
    m3.fit(P["tr"], eval_set=P["va"])
    val_pred["M3"], test_pred["M3"] = m3.predict_proba(P["va"])[:, 1], m3.predict_proba(P["te"])[:, 1]
    notes["M3"] = "CatBoost focal loss (alpha 0.75, gamma 2), no class weights"
except Exception as e:  # noqa: BLE001
    notes["M3"] = f"focal loss not available in this CatBoost build: {e}"
print("M3 done", flush=True)

# M4 undersampling bagging
rng = np.random.default_rng(42)
pos, neg = np.flatnonzero(y_tr == 1), np.flatnonzero(y_tr == 0)
vp, tp_ = [], []
for b in range(10):
    idx = np.concatenate([pos, rng.choice(neg, len(pos), replace=False)])
    d = tr.iloc[idx]
    m = CatBoostClassifier(depth=4, learning_rate=0.1, iterations=1000, eval_metric="AUC", random_seed=b, verbose=False,
                           thread_count=TH, early_stopping_rounds=50).fit(Pool(d[feats], d[TARGET], cat_features=cats), eval_set=P["va"])
    vp.append(m.predict_proba(P["va"])[:, 1]); tp_.append(m.predict_proba(P["te"])[:, 1])
val_pred["M4"], test_pred["M4"] = np.mean(vp, 0), np.mean(tp_, 0)
notes["M4"] = "10 x CatBoost on balanced undersamples, averaged"
print("M4 done", flush=True)

# M5 diverse stack
oh = lambda: ColumnTransformer([("n", StandardScaler(), nums), ("c", OneHotEncoder(handle_unknown="ignore", min_frequency=10), cats)])
base = {"LogReg": Pipeline([("p", oh()), ("c", LogisticRegression(max_iter=3000, class_weight="balanced"))]),
        "XGBoost": Pipeline([("p", oh()), ("c", XGBClassifier(max_depth=5, n_estimators=400, learning_rate=0.03, subsample=0.8,
                                                               colsample_bytree=0.8, scale_pos_weight=spw, random_state=42, n_jobs=TH))]),
        "MLP": Pipeline([("p", oh()), ("c", MLPClassifier(hidden_layer_sizes=(64, 32), alpha=1e-3, early_stopping=True, max_iter=200, random_state=42))])}
Sv, St = {"CatBoost": val_pred["M0"], "LightGBM": val_pred["M1"]}, {"CatBoost": test_pred["M0"], "LightGBM": test_pred["M1"]}
for k, m in base.items():
    m.fit(tr[feats], y_tr)
    Sv[k], St[k] = m.predict_proba(va[feats])[:, 1], m.predict_proba(te[feats])[:, 1]
lg = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
names = list(Sv)
meta = LogisticRegression(C=1.0, max_iter=1000).fit(np.column_stack([lg(Sv[n]) for n in names]), y_va)
test_pred["M5"] = meta.predict_proba(np.column_stack([lg(St[n]) for n in names]))[:, 1]
notes["M5"] = "stack weights " + ", ".join(f"{n} {w:.2f}" for n, w in zip(names, meta.coef_[0]))
print("M5 done", flush=True)

rows = []
LABEL = {"M0": "CatBoost reference", "M1": "LightGBM (Optuna, 30 trials)", "M2": "CatBoost (Optuna, 25 trials)",
         "M3": "CatBoost, focal loss", "M4": "Undersampling-bagging CatBoost (10 bags)", "M5": "Diverse stack (5 base models)"}
for k in LABEL:
    if k not in test_pred:
        rows.append(dict(id=k, model=LABEL[k], note=notes.get(k, ""))); continue
    p = test_pred[k]
    da = paired_diff(y_te, test_pred["M0"], p, g_te, roc_auc_score)
    dp = paired_diff(y_te, test_pred["M0"], p, g_te, average_precision_score)
    rows.append(dict(id=k, model=LABEL[k], test_auroc=roc_auc_score(y_te, p), test_auprc=average_precision_score(y_te, p),
                     d_auroc=da[0], d_auroc_lo=da[1], d_auroc_hi=da[2], d_auprc=dp[0], d_auprc_lo=dp[1], d_auprc_hi=dp[2],
                     val_auroc=roc_auc_score(y_va, val_pred[k]) if k in val_pred else np.nan, note=notes[k]))
rows.append(dict(id="--", model="TabPFN", note="not run: weights require a personal Prior Labs licence key (TABPFN_TOKEN)"))
R = pd.DataFrame(rows)
R.round(5).to_csv(OUT / "models_and_tuning.csv", index=False)
print("\n", R.drop(columns=["note"]).round(4).to_string(index=False))

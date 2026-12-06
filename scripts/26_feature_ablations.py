"""
Step 26: Can new features raise the score? One block at a time, selected on VALIDATION, then the chosen
combination is scored ONCE on test.

Blocks (see scripts/ext_common.py for exact definitions):
  history    patient-history features (seq_num, prev_label, prev_disposition, prev_los)
  elix       Elixhauser comorbidity flags + count (Quan 2005 ICD-9 coding, approximate on truncated codes)
  ccs        AHRQ CCS category of each of the three diagnoses
  anypos     "any position" diagnosis-group flags + number of distinct groups
  rawicd     raw 3-character ICD-9 codes as categoricals
  meds       medication-change counts, number of active drugs, insulin x HbA1c, any-intensified flag
  agemid     age band as numeric midpoint (instead of category)
  inter      disposition x prior inpatient, LOS x number of diagnoses, emergency admission x prior ER
  logcounts  log1p of visit counts (relevant to logistic regression; trees are invariant)

Protocol: CatBoost with the final-model recipe (depth 4, lr 0.1, class weights) and a FIXED 450 trees
(no early stopping, so validation is used only for scoring). Each block is added alone to the baseline
feature set and scored on validation (paired patient-bootstrap difference vs baseline). Blocks whose
validation AUROC gain is positive are combined; the combination and the baseline are then refit with
early stopping on validation and scored once on test. logcounts is also tested with logistic regression.

Outputs: 5_results/extended/feature_ablations_val.csv, feature_combination_test.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, Pool
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

sys.path.insert(0, "scripts")
from ext_common import TARGET, build, cb_params, paired_diff  # noqa: E402

OUT = Path("5_results/extended"); OUT.mkdir(parents=True, exist_ok=True)
BLOCKS = ["history", "elix", "ccs", "anypos", "rawicd", "meds", "agemid", "inter", "logcounts"]
THREADS = int(sys.argv[1]) if len(sys.argv) > 1 else 2

tr, va, te, base_feats, _ = build([])
y_va, g_va = va[TARGET].to_numpy(), va["patient_nbr"].to_numpy()


def cb_fit(trd, vad, feats, cats, es=False):
    m = CatBoostClassifier(**cb_params(trd[TARGET].to_numpy(), thread_count=THREADS, iterations=1000 if es else 450,
                                       **({"early_stopping_rounds": 50} if es else {})))
    m.fit(Pool(trd[feats], trd[TARGET], cat_features=cats),
          eval_set=Pool(vad[feats], vad[TARGET], cat_features=cats) if es else None)
    return m


def lr_fit_predict(trd, ted, feats, cats):
    nums = [c for c in feats if c not in cats]
    m = Pipeline([("p", ColumnTransformer([("n", StandardScaler(), nums), ("c", OneHotEncoder(handle_unknown="ignore", min_frequency=10), cats)])),
                  ("c", LogisticRegression(max_iter=3000, class_weight="balanced"))]).fit(trd[feats], trd[TARGET])
    return m.predict_proba(ted[feats])[:, 1]


rows = []
trb, vab, _, fb, cb_ = build([])
p_base = cb_fit(trb, vab, fb, cb_).predict_proba(Pool(vab[fb], cat_features=cb_))[:, 1]
rows.append(dict(model="CatBoost", block="baseline", n_features=len(fb), val_auroc=roc_auc_score(y_va, p_base),
                 val_auprc=average_precision_score(y_va, p_base), d_auroc=0, d_lo=0, d_hi=0))
print(f"baseline val AUROC {rows[0]['val_auroc']:.4f}", flush=True)
for b in BLOCKS:
    trx, vax, _, fx, cx = build([b])
    p = cb_fit(trx, vax, fx, cx).predict_proba(Pool(vax[fx], cat_features=cx))[:, 1]
    d = paired_diff(y_va, p_base, p, g_va, roc_auc_score, n_boot=500)
    rows.append(dict(model="CatBoost", block=b, n_features=len(fx), val_auroc=roc_auc_score(y_va, p),
                     val_auprc=average_precision_score(y_va, p), d_auroc=d[0], d_lo=d[1], d_hi=d[2]))
    print(f"+{b:10s} val AUROC {rows[-1]['val_auroc']:.4f}  diff {d[0]:+.4f} ({d[1]:+.4f} to {d[2]:+.4f})", flush=True)
    pd.DataFrame(rows).to_csv(OUT / "feature_ablations_val.csv", index=False)

# logistic regression: baseline vs logcounts vs agemid
lr_base = lr_fit_predict(trb, vab, fb, cb_)
rows.append(dict(model="Logistic regression", block="baseline", n_features=len(fb), val_auroc=roc_auc_score(y_va, lr_base),
                 val_auprc=average_precision_score(y_va, lr_base), d_auroc=0, d_lo=0, d_hi=0))
for b in ("logcounts", "agemid", "elix", "meds"):
    trx, vax, _, fx, cx = build([b])
    p = lr_fit_predict(trx, vax, fx, cx)
    d = paired_diff(y_va, lr_base, p, g_va, roc_auc_score, n_boot=500)
    rows.append(dict(model="Logistic regression", block=b, n_features=len(fx), val_auroc=roc_auc_score(y_va, p),
                     val_auprc=average_precision_score(y_va, p), d_auroc=d[0], d_lo=d[1], d_hi=d[2]))
    print(f"LR +{b:10s} diff {d[0]:+.4f} ({d[1]:+.4f} to {d[2]:+.4f})", flush=True)
A = pd.DataFrame(rows)
A.round(5).to_csv(OUT / "feature_ablations_val.csv", index=False)

# combination of CatBoost blocks with positive validation gain -> one test evaluation
keep = [r.block for r in A[(A.model == "CatBoost") & (A.block != "baseline")].itertuples() if r.d_auroc > 0 and r.block != "logcounts"]
print("blocks kept for the combination (positive validation gain):", keep, flush=True)
trc, vac, tec, fc, cc = build(keep)
m_comb = cb_fit(trc, vac, fc, cc, es=True)
m_base = cb_fit(trb, vab, fb, cb_, es=True)
_, _, teb, _, _ = build([])
p_c = m_comb.predict_proba(Pool(tec[fc], cat_features=cc))[:, 1]
p_b = m_base.predict_proba(Pool(teb[fb], cat_features=cb_))[:, 1]
y_te, g_te = tec[TARGET].to_numpy(), tec["patient_nbr"].to_numpy()
res = []
for name, p in (("baseline (current features)", p_b), ("combined: " + "+".join(keep), p_c)):
    da = paired_diff(y_te, p_b, p, g_te, roc_auc_score)
    dp = paired_diff(y_te, p_b, p, g_te, average_precision_score)
    res.append(dict(model=name, test_auroc=roc_auc_score(y_te, p), test_auprc=average_precision_score(y_te, p),
                    d_auroc=da[0], d_auroc_lo=da[1], d_auroc_hi=da[2], d_auprc=dp[0], d_auprc_lo=dp[1], d_auprc_hi=dp[2],
                    trees=m_comb.get_best_iteration() if name.startswith("combined") else m_base.get_best_iteration()))
    # without history (history assumes encounter_id is chronological): report as a sensitivity row
if "history" in keep and len(keep) > 1:
    k2 = [b for b in keep if b != "history"]
    tr2, va2, te2, f2, c2 = build(k2)
    p2 = cb_fit(tr2, va2, f2, c2, es=True).predict_proba(Pool(te2[f2], cat_features=c2))[:, 1]
    da = paired_diff(y_te, p_b, p2, g_te, roc_auc_score); dp = paired_diff(y_te, p_b, p2, g_te, average_precision_score)
    res.append(dict(model="combined without history: " + "+".join(k2), test_auroc=roc_auc_score(y_te, p2),
                    test_auprc=average_precision_score(y_te, p2), d_auroc=da[0], d_auroc_lo=da[1], d_auroc_hi=da[2],
                    d_auprc=dp[0], d_auprc_lo=dp[1], d_auprc_hi=dp[2]))
R = pd.DataFrame(res)
R.round(5).to_csv(OUT / "feature_combination_test.csv", index=False)
print("\n", R.round(4).to_string(index=False))

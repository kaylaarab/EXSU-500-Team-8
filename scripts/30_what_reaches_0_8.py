"""
Step 30: What could push AUROC on this dataset to about 0.80?  And what does hiding sex / race / payer cost?

Part A. Routes to a higher number, each on our patient-level split with the CatBoost reference settings.
  Earlier scripts already covered:  SMOTE before splitting (script 11: 0.96, leakage);
  easier targets (script 13: any readmission 0.70, <30 d vs never 0.73); row-level splits (script 25: +0.001).
  New here: "future" patient-level features that are common in public notebooks and are leakage, because they use
  encounters that happen after the discharge being predicted:
    L1  n_enc_total   number of encounters the patient has anywhere in the dataset (past and future)
    L2  n_enc_after   number of encounters the patient has after this one
    L3  L1 with the easier target (<30 d vs never readmitted; >30 d rows dropped)
  A legitimate route (past-only history features, script 26) is shown for comparison.

Part B. The deployed interface model on the test set: sex / race / payer entered exactly ("visible") versus averaged
  over the training mix ("hidden", what the interface app.py v3 does) versus fixed to one default value (what the earlier
  archive/v2/app.py did).

Outputs: 5_results/extended/what_reaches_0_8.csv, 5_results/extended/hidden_vs_visible_attributes.csv
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, Pool
from sklearn.metrics import average_precision_score, roc_auc_score

import ext_common as E

OUT = Path("5_results/extended")
rows = []


def fit_eval(name, tr, va, te, feats, cats, target=E.TARGET, note=""):
    m = CatBoostClassifier(**E.cb_params(tr[target], thread_count=4))
    m.fit(Pool(tr[feats], tr[target], cat_features=cats), eval_set=Pool(va[feats], va[target], cat_features=cats),
          early_stopping_rounds=100)
    p = m.predict_proba(Pool(te[feats], cat_features=cats))[:, 1]
    y = te[target].to_numpy()
    auc = roc_auc_score(y, p)
    b = [roc_auc_score(y[i], p[i]) for i in E.patient_boot_idx(te["patient_nbr"], n_boot=200)]
    rows.append(dict(analysis=name, test_n=len(te), prevalence=float(y.mean()), auroc=auc, auroc_lo=np.percentile(b, 2.5),
                     auroc_hi=np.percentile(b, 97.5), auprc=average_precision_score(y, p), note=note))
    print(f"{name:70s} AUROC {auc:.4f} ({np.percentile(b, 2.5):.4f}-{np.percentile(b, 97.5):.4f})", flush=True)


# ---------------- Part A
tr, va, te, feats, cats = E.build(())
raw = pd.read_csv(E.RAW, usecols=["encounter_id", "patient_nbr", "readmitted"])   # row index matches build()'s frames
for d in (tr, va, te):
    d["encounter_id"] = raw.loc[d.index, "encounter_id"].to_numpy()
allc = pd.concat([tr, va, te])
n_total = allc.groupby("patient_nbr").size()
order = allc.sort_values(["patient_nbr", "encounter_id"])
after = (order.groupby("patient_nbr").cumcount(ascending=False)).rename("n_enc_after")
for d in (tr, va, te):
    d["n_enc_total"] = d["patient_nbr"].map(n_total).astype(float)
    d["n_enc_after"] = after.loc[d.index].astype(float)
    d["readmitted_raw"] = raw.loc[d.index, "readmitted"].to_numpy()

fit_eval("L0 honest reference (our pipeline)", tr, va, te, feats, cats, note="headline model")
fit_eval("L1 + number of encounters in whole dataset (uses future stays)", tr, va, te, feats + ["n_enc_total"], cats, note="leakage")
fit_eval("L2 + number of later encounters (uses future stays)", tr, va, te, feats + ["n_enc_after"], cats, note="leakage")
keep = [d[d["readmitted_raw"] != ">30"].copy() for d in (tr, va, te)]
fit_eval("L3 = L1 + easier target (<30 d vs never; >30 d dropped)", *keep, feats + ["n_enc_total"], cats,
         note="leakage + different question")
trh, vah, teh, fh, ch = E.build(("history",))
fit_eval("H  + past-only history features (legitimate, script 26)", trh, vah, teh, fh, ch, note="legitimate")
pd.DataFrame(rows).round(4).to_csv(OUT / "what_reaches_0_8.csv", index=False)

# ---------------- Part B
cfg = json.loads(Path("7_interface/model/config.json").read_text())
v2 = json.loads(Path("7_interface/model/interface_assets.json").read_text())
model = CatBoostClassifier(); model.load_model("7_interface/model/catboost.cbm")
tst = pd.read_csv("data/test.csv", keep_default_na=False)
y = tst[E.TARGET].to_numpy()


def score(X):
    return model.predict_proba(Pool(X[cfg["features"]], cat_features=cfg["categorical"]))[:, 1]   # raw score: AUROC is rank-based


hid = pd.DataFrame(v2["hidden_attributes"])
p_vis = score(tst)
p_hid = np.zeros(len(tst))
for _, h in hid.iterrows():
    X = tst.copy(); X["gender"], X["race"], X["payer_code"] = h["gender"], h["race"], h["payer_code"]
    p_hid += h["weight"] * score(X)
X = tst.copy()
for c in ("gender", "race", "payer_code"):
    X[c] = cfg["defaults"][c]
p_def = score(X)
idx = list(E.patient_boot_idx(tst["patient_nbr"], n_boot=500))
out = []
for name, p in (("visible: sex, race, payer entered", p_vis), ("hidden: averaged over training mix (app.py v3)", p_hid),
                ("hidden: fixed default values (archive/v2/app.py)", p_def)):
    d = [roc_auc_score(y[i], p[i]) - roc_auc_score(y[i], p_vis[i]) for i in idx]
    out.append(dict(version=name, auroc=roc_auc_score(y, p), diff_vs_visible=roc_auc_score(y, p) - roc_auc_score(y, p_vis),
                    diff_lo=np.percentile(d, 2.5), diff_hi=np.percentile(d, 97.5)))
    print(out[-1], flush=True)
pd.DataFrame(out).round(4).to_csv(OUT / "hidden_vs_visible_attributes.csv", index=False)

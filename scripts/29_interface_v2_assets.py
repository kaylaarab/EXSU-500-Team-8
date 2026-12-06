"""
Step 29: Small lookup tables for the redesigned interface (7_interface/app_v2.py).

  hidden_attributes  The clinician view does not ask for sex, race or payer. Instead of silently using one
                     default value, the app averages its prediction over the TRAINING-set joint distribution
                     of these three fields (combinations covering 98% of training stays, renormalised).
  capacity           For "flag the top X% of discharges": the cut-off chosen on VALIDATION predictions and the
                     sensitivity / PPV that cut-off achieved on the TEST set (for display only; no refit).
  bands              The interface's low / moderate / high bands with test-set observed rates and PPV.

Uses the deployed model (7_interface/model/catboost.cbm) and its validation-fitted Platt calibration.
Output: 7_interface/model/v2_assets.json
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, Pool

TARGET = "readmit_30d"
cfg = json.loads(Path("7_interface/model/config.json").read_text())
model = CatBoostClassifier(); model.load_model("7_interface/model/catboost.cbm")
tr, va, te = [pd.read_csv(f"data/{s}.csv", keep_default_na=False) for s in ("train", "val", "test")]


def prob(d):
    raw = np.clip(model.predict_proba(Pool(d[cfg["features"]], cat_features=cfg["categorical"]))[:, 1], 1e-6, 1 - 1e-6)
    z = cfg["calibration"]["coef"] * np.log(raw / (1 - raw)) + cfg["calibration"]["intercept"]
    return 1 / (1 + np.exp(-z))


# hidden attributes
joint = tr.groupby(["gender", "race", "payer_code"]).size().sort_values(ascending=False) / len(tr)
joint = joint[joint.index.get_level_values("gender") != "Unknown/Invalid"]
keep = joint[joint.cumsum() <= 0.98]
keep = keep / keep.sum()
hidden = [dict(gender=g, race=r, payer_code=p, weight=float(w)) for (g, r, p), w in keep.items()]

# capacity table
p_va, p_te, y_te = prob(va), prob(te), te[TARGET].to_numpy()
cap = []
for share in range(5, 55, 5):
    t = float(np.quantile(p_va, 1 - share / 100))
    f = p_te >= t
    cap.append(dict(share_pct=share, threshold=t, test_share_flagged=float(f.mean()),
                    sensitivity=float(f[y_te == 1].mean()), ppv=float(y_te[f].mean()), npv=float(1 - y_te[~f].mean())))

bands = {}
lo, hi = cfg["band_cutoffs"]["low"], cfg["band_cutoffs"]["high"]
for name, m in (("low", p_te < lo), ("moderate", (p_te >= lo) & (p_te < hi)), ("high", p_te >= hi)):
    bands[name] = dict(observed_rate=float(y_te[m].mean()), n=int(m.sum()), share=float(m.mean()))

out = dict(hidden_attributes=hidden, hidden_coverage=float(joint[joint.cumsum() <= 0.98].sum()), capacity=cap, bands=bands,
           note="Built by scripts/29_interface_v2_assets.py from the deployed model; numbers are test-set estimates.")
Path("7_interface/model/v2_assets.json").write_text(json.dumps(out, indent=1))
print(f"{len(hidden)} hidden-attribute combinations (covering {out['hidden_coverage']:.1%} of training stays)")
print(pd.DataFrame(cap).round(3).to_string(index=False))

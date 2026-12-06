"""
Step 23: Clinical-utility reporting for the final model (calibrated CatBoost, the model in 7_interface/).

Adds what comparable papers report and we did not (Salim & Ibrahim 2026; Zhao et al. 2019):
  1. Threshold table at 5-30% predicted risk: sensitivity, specificity, PPV, NPV, patients flagged and
     readmissions caught per 1,000 discharges, number needed to evaluate (1/PPV), with patient-level
     bootstrap 95% CIs.
  2. Capacity-based thresholds: the cut-off that flags the top 10/20/30% chosen on VALIDATION,
     then applied once to test.
  3. Risk bands: the interface's low/moderate/high bands and validation-defined tertiles, with the
     observed readmission rate in each and the high-vs-low relative risk (patient bootstrap CI).
  4. Clinical impact curve (Kerr et al. 2016 style): per 1,000 patients, number classified high risk and
     number of those readmitted, across thresholds.

No model is refit. Uses 7_interface/model/catboost.cbm and its Platt calibration (fitted on validation).
Outputs: 5_results/extended/threshold_table.csv, capacity_thresholds.csv, risk_bands.csv,
         clinical_impact_curve.csv, clinical_impact_curve.png
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, Pool

sys.path.insert(0, "scripts")
from ext_common import patient_boot_idx  # noqa: E402

OUT = Path("5_results/extended"); OUT.mkdir(parents=True, exist_ok=True)
TARGET = "readmit_30d"
cfg = json.loads(Path("7_interface/model/config.json").read_text())
model = CatBoostClassifier(); model.load_model("7_interface/model/catboost.cbm")
va, te = [pd.read_csv(f"data/{s}.csv", keep_default_na=False) for s in ("val", "test")]
feats, cats = cfg["features"], cfg["categorical"]


def prob(d):
    raw = model.predict_proba(Pool(d[feats], cat_features=cats))[:, 1]
    raw = np.clip(raw, 1e-6, 1 - 1e-6)
    z = cfg["calibration"]["coef"] * np.log(raw / (1 - raw)) + cfg["calibration"]["intercept"]
    return 1 / (1 + np.exp(-z))


p_va, p_te = prob(va), prob(te)
y_va, y_te = va[TARGET].to_numpy(), te[TARGET].to_numpy()
g_te = te["patient_nbr"].to_numpy()
print(f"test n={len(y_te):,}, prevalence {y_te.mean():.3f}, AUROC check via config {cfg['metrics']['auroc']:.4f}")


def stats(y, p, t):
    f = p >= t
    tp, fp = int((f & (y == 1)).sum()), int((f & (y == 0)).sum())
    fn, tn = int((~f & (y == 1)).sum()), int((~f & (y == 0)).sum())
    n = len(y)
    ppv = tp / (tp + fp) if tp + fp else np.nan
    return dict(sensitivity=tp / (tp + fn), specificity=tn / (tn + fp), ppv=ppv,
                npv=tn / (tn + fn) if tn + fn else np.nan, flagged_per_1000=1000 * (tp + fp) / n,
                caught_per_1000=1000 * tp / n, missed_per_1000=1000 * fn / n,
                nne=1 / ppv if ppv and ppv > 0 else np.nan, share_flagged=(tp + fp) / n)


boots = list(patient_boot_idx(g_te, n_boot=1000, seed=7))


def with_ci(y, p, t, keys=("sensitivity", "specificity", "ppv", "npv")):
    row = stats(y, p, t)
    bs = [stats(y[i], p[i], t) for i in boots]
    for k in keys:
        v = np.array([b[k] for b in bs], dtype=float)
        row[f"{k}_lo"], row[f"{k}_hi"] = np.nanpercentile(v, 2.5), np.nanpercentile(v, 97.5)
    return row


# 1. Threshold table
rows = []
for t in (0.05, 0.075, 0.10, 0.116, 0.125, 0.15, 0.20, 0.25, 0.30):
    r = with_ci(y_te, p_te, t); r["threshold"] = t
    r["note"] = "interface operating point (Youden on validation)" if abs(t - cfg["metrics"]["threshold"]) < 0.001 else ""
    rows.append(r)
thr = pd.DataFrame(rows)
thr = thr[["threshold", "share_flagged", "flagged_per_1000", "caught_per_1000", "missed_per_1000", "sensitivity", "sensitivity_lo",
           "sensitivity_hi", "specificity", "specificity_lo", "specificity_hi", "ppv", "ppv_lo", "ppv_hi", "npv", "npv_lo", "npv_hi", "nne", "note"]]
thr.round(4).to_csv(OUT / "threshold_table.csv", index=False)
print("\nThreshold table (test):\n", thr[["threshold", "flagged_per_1000", "caught_per_1000", "sensitivity", "specificity", "ppv", "npv", "nne"]].round(3).to_string(index=False))

# 2. Capacity thresholds chosen on validation
cap = []
for share in (0.10, 0.20, 0.30):
    t = float(np.quantile(p_va, 1 - share))
    r = with_ci(y_te, p_te, t); r.update(capacity=f"top {int(share * 100)}% (cut chosen on validation)", threshold=t)
    cap.append(r)
cap = pd.DataFrame(cap)[["capacity", "threshold", "share_flagged", "sensitivity", "sensitivity_lo", "sensitivity_hi", "ppv", "ppv_lo", "ppv_hi", "npv", "nne"]]
cap.round(4).to_csv(OUT / "capacity_thresholds.csv", index=False)
print("\nCapacity thresholds:\n", cap.round(3).to_string(index=False))

# 3. Risk bands
def band_table(name, cuts, labels):
    b_te = np.digitize(p_te, cuts)
    out = []
    for i, lab in enumerate(labels):
        m = b_te == i
        out.append(dict(scheme=name, band=lab, lower=([0] + list(cuts))[i], upper=(list(cuts) + [1])[i], n=int(m.sum()),
                        share=m.mean(), mean_predicted=p_te[m].mean(), observed_rate=y_te[m].mean()))
    rr = []
    for i in boots:
        bi = np.digitize(p_te[i], cuts); yi = y_te[i]
        hi, lo = yi[bi == len(labels) - 1].mean(), yi[bi == 0].mean()
        rr.append(hi / lo if lo > 0 else np.nan)
    obs_rr = out[-1]["observed_rate"] / out[0]["observed_rate"]
    for o in out:
        o["rr_high_vs_low"], o["rr_lo"], o["rr_hi"] = obs_rr, np.nanpercentile(rr, 2.5), np.nanpercentile(rr, 97.5)
    return out


bands = band_table("interface bands (validation 40th/80th percentiles)",
                   [cfg["band_cutoffs"]["low"], cfg["band_cutoffs"]["high"]], ["low", "moderate", "high"])
bands += band_table("tertiles (validation)", list(np.quantile(p_va, [1 / 3, 2 / 3])), ["T1 low", "T2 middle", "T3 high"])
bands = pd.DataFrame(bands)
bands.round(4).to_csv(OUT / "risk_bands.csv", index=False)
print("\nRisk bands:\n", bands.round(3).to_string(index=False))

# 4. Clinical impact curve
grid = np.round(np.arange(0.02, 0.501, 0.01), 3)
cic = pd.DataFrame([dict(threshold=t, high_risk_per_1000=stats(y_te, p_te, t)["flagged_per_1000"],
                         high_risk_with_event_per_1000=stats(y_te, p_te, t)["caught_per_1000"]) for t in grid])
lo_hi = []
for t in grid:
    v = np.array([[1000 * (p_te[i] >= t).mean(), 1000 * ((p_te[i] >= t) & (y_te[i] == 1)).mean()] for i in boots[:300]])
    lo_hi.append(np.percentile(v, [2.5, 97.5], axis=0).ravel())
lo_hi = np.array(lo_hi)
cic["high_risk_lo"], cic["high_risk_hi"], cic["event_lo"], cic["event_hi"] = lo_hi[:, 0], lo_hi[:, 2], lo_hi[:, 1], lo_hi[:, 3]
cic.round(2).to_csv(OUT / "clinical_impact_curve.csv", index=False)

fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(cic.threshold, cic.high_risk_per_1000, color="#c0392b", label="Number classified high risk")
ax.fill_between(cic.threshold, cic.high_risk_lo, cic.high_risk_hi, color="#c0392b", alpha=0.15)
ax.plot(cic.threshold, cic.high_risk_with_event_per_1000, color="#1f4e79", ls="--", label="Number high risk and readmitted")
ax.fill_between(cic.threshold, cic.event_lo, cic.event_hi, color="#1f4e79", alpha=0.15)
ax.axvline(cfg["metrics"]["threshold"], color="grey", lw=0.8, ls=":")
ax.text(cfg["metrics"]["threshold"] + 0.005, 900, "operating\npoint", fontsize=7, color="grey")
ax.set_xlabel("Risk threshold"); ax.set_ylabel("Number per 1,000 discharges"); ax.set_ylim(0, 1000)
ax.set_title("Clinical impact curve (test set, 95% patient-bootstrap bands)", fontsize=9); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(OUT / "clinical_impact_curve.png", dpi=200)
print("\nSaved outputs to", OUT)

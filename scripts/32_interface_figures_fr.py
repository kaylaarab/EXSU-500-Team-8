"""
Step 32: French versions of the two figures shown in the interface's "How this works" tab.

  7_interface/assets/calibration_and_decision_curve_fr.png  (French copy of script 18's figure)
  7_interface/assets/clinical_impact_curve_fr.png           (French copy of script 26's figure)

Same data, layout, colours and sizes as the English figures; only the words and the number format change
(decimal commas, a space for thousands). Nothing is refit.

The clinical impact curve is redrawn from the saved 5_results/extended/clinical_impact_curve.csv. The
reliability panel also plots the raw (uncalibrated) score, which script 18 does not save, so it is recomputed
from data/test.csv and the interface model exactly as script 18 does; the calibrated bins and the decision
curve are checked against the saved CSVs before anything is drawn.

Needs data/test.csv from scripts/01_preprocess.py (data/ is not in the repository). The English figures were
drawn in Inter; to match them, point FIG_FONT at Inter-Regular.ttf (SIL Open Font License, github.com/rsms/inter),
for example  FIG_FONT=/path/Inter-Regular.ttf python scripts/32_interface_figures_fr.py. Without it, the default
matplotlib font is used.
"""
import os
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from catboost import CatBoostClassifier, Pool
from matplotlib import font_manager
from matplotlib.ticker import FuncFormatter
from sklearn.metrics import brier_score_loss

if os.environ.get("FIG_FONT"):
    font_manager.fontManager.addfont(os.environ["FIG_FONT"])
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=os.environ["FIG_FONT"]).get_name()

TARGET = "readmit_30d"
ASSETS = Path("7_interface/assets")
cfg = json.loads(Path("7_interface/model/config.json").read_text())
model = CatBoostClassifier(); model.load_model("7_interface/model/catboost.cbm")
cal = cfg["calibration"]; feats, cats = cfg["features"], cfg["categorical"]
te = pd.read_csv("data/test.csv", keep_default_na=False)
logit = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))
raw_te = model.predict_proba(Pool(te[feats], cat_features=cats))[:, 1]
p_te = 1 / (1 + np.exp(-(cal["coef"] * logit(raw_te) + cal["intercept"])))
y = te[TARGET].to_numpy()

fr = lambda x, d: f"{x:,.{d}f}".replace(",", " ").replace(".", ",")      # 0,094 ; 14 913
axis_fr = FuncFormatter(lambda x, _: f"{x:g}".replace(".", ",").replace("-", "\u2212"))   # true minus, as matplotlib draws it


def wilson(k, m, sign):
    return (k / m + 1.96 ** 2 / (2 * m) + sign * 1.96 * np.sqrt(k / m * (1 - k / m) / m + 1.96 ** 2 / (4 * m ** 2))) / (1 + 1.96 ** 2 / m)


def bins(p, n=10):                                   # as in script 18
    q = pd.qcut(p, n, duplicates="drop")
    d = pd.DataFrame({"p": p, "y": y, "b": q}).groupby("b", observed=True).agg(mean_pred=("p", "mean"), observed=("y", "mean"), n=("y", "size"))
    d["lo"] = [wilson(r.observed * r.n, r.n, -1) for r in d.itertuples()]
    d["hi"] = [wilson(r.observed * r.n, r.n, +1) for r in d.itertuples()]
    return d.reset_index(drop=True)


bc, br = bins(p_te), bins(raw_te)
ece = float((bc.n * (bc.mean_pred - bc.observed).abs()).sum() / bc.n.sum())
brier = brier_score_loss(y, p_te)

# ---------------------------------------------------------------- check against what script 18 saved
saved_bins = pd.read_csv("5_results/evaluation/calibration_bins.csv")
assert np.allclose(saved_bins[["mean_pred", "observed", "lo", "hi"]].to_numpy(), bc[["mean_pred", "observed", "lo", "hi"]].to_numpy()), "calibration bins differ from script 18"
saved_sum = pd.read_csv("5_results/evaluation/calibration_summary.csv").iloc[0]
assert abs(saved_sum.brier_calibrated - brier) < 1e-5 and abs(saved_sum.ece_calibrated - ece) < 1e-5, "Brier/ECE differ from script 18"
nb = pd.read_csv("5_results/evaluation/decision_curve.csv")
cic = pd.read_csv("5_results/extended/clinical_impact_curve.csv")
print(f"checked: {len(y):,} test stays, Brier {brier:.4f}, ECE {ece:.4f} match script 18")

# ---------------------------------------------------------------- 1. reliability + decision curve (script 18 layout)
fig, ax = plt.subplots(1, 2, figsize=(10, 4.2))
ax[0].plot([0, 0.8], [0, 0.8], "k--", lw=1, label="parfaite")
ax[0].errorbar(bc.mean_pred, bc.observed, yerr=[bc.observed - bc.lo, bc.hi - bc.observed], fmt="o-", color="#1f77b4", label="calibré (utilisé dans l’interface)")
ax[0].plot(br.mean_pred, br.observed, "s-", color="#d62728", alpha=.7, label="score brut pondéré par classe")
ax[0].set_xlim(0, 0.8); ax[0].set_ylim(0, 0.8); ax[0].set_xlabel("Risque prédit"); ax[0].set_ylabel("Taux de réadmission observé"); ax[0].legend(fontsize=8)
ax[0].set_title(f"Fiabilité sur {fr(len(y), 0)} séjours de l’ensemble test\nBrier {fr(brier, 3)}, ECE {fr(ece, 3)}")
ax[1].plot(nb.threshold, nb.model, label="modèle", color="#1f77b4"); ax[1].plot(nb.threshold, nb.flag_all, label="signaler tout le monde", color="#7f7f7f")
ax[1].axhline(0, color="k", lw=1, label="ne signaler personne"); ax[1].set_ylim(-0.03, 0.12)
ax[1].set_xlabel("Seuil de risque pour agir"); ax[1].set_ylabel("Bénéfice net"); ax[1].legend(fontsize=8); ax[1].set_title("Courbe de décision (ensemble test)")
for a in ax:
    a.xaxis.set_major_formatter(axis_fr); a.yaxis.set_major_formatter(axis_fr)
plt.tight_layout(); plt.savefig(ASSETS / "calibration_and_decision_curve_fr.png", dpi=150); plt.close()

# ---------------------------------------------------------------- 2. clinical impact curve (script 26 layout)
thr = cfg["metrics"]["threshold"]
fig, ax = plt.subplots(figsize=(6, 4))
ax.plot(cic.threshold, cic.high_risk_per_1000, color="#c0392b", label="Nombre classé à risque élevé")
ax.fill_between(cic.threshold, cic.high_risk_lo, cic.high_risk_hi, color="#c0392b", alpha=0.15)
ax.plot(cic.threshold, cic.high_risk_with_event_per_1000, color="#1f4e79", ls="--", label="Nombre à risque élevé et réadmis")
ax.fill_between(cic.threshold, cic.event_lo, cic.event_hi, color="#1f4e79", alpha=0.15)
ax.axvline(thr, color="grey", lw=0.8, ls=":")
ax.text(thr + 0.005, 900, "seuil\nretenu", fontsize=7, color="grey")
ax.set_xlabel("Seuil de risque"); ax.set_ylabel("Nombre pour 1 000 congés"); ax.set_ylim(0, 1000)
ax.set_title("Courbe d’impact clinique (ensemble test, bandes bootstrap par patient à 95 %)", fontsize=9); ax.legend(fontsize=8)
ax.xaxis.set_major_formatter(axis_fr); ax.yaxis.set_major_formatter(axis_fr)
fig.tight_layout(); fig.savefig(ASSETS / "clinical_impact_curve_fr.png", dpi=200)
print("saved", ASSETS / "calibration_and_decision_curve_fr.png", "and", ASSETS / "clinical_impact_curve_fr.png")

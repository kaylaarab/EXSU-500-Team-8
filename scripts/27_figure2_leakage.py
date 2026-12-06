"""
Step 27: draw the report's Fig. 2 (apparent AUROC under the three oversampling protocols) from the
results of script 11, so the figure can be rebuilt from the repository.
Input: 5_results/ablations/smote_leakage_demo.csv. Output: 5_results/ablations/fig2_smote_leakage.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

d = pd.read_csv("5_results/ablations/smote_leakage_demo.csv")
rows = [("A", "Oversampling before CV,\nreal + synthetic test folds"),
        ("B", "Oversampling before CV,\nreal held-out rows only"),
        ("C", "Oversampling inside\ntraining folds (correct)")]
vals = [float(d.loc[d.protocol.str.startswith(k + " "), "auroc"].iloc[0]) for k, _ in rows]
sds = [float(d.loc[d.protocol.str.startswith(k + " "), "auroc_sd"].iloc[0]) for k, _ in rows]
fig, ax = plt.subplots(figsize=(5.2, 3.2))
bars = ax.bar(range(3), vals, yerr=sds, color=["#b91c1c", "#64748b", "#0f766e"], width=0.6, capsize=3)
for b, v in zip(bars, vals):
    ax.text(b.get_x() + b.get_width() / 2, v + 0.015, f"{v:.3f}", ha="center", fontsize=9)
ax.axhline(0.974, ls="--", lw=1, color="black")
ax.text(2.35, 0.978, "EmbPred30 reported (0.974)", ha="right", va="bottom", fontsize=8)
ax.set_xticks(range(3), [r[1] for r in rows], fontsize=8)
ax.set_ylim(0.5, 1.05); ax.set_ylabel("AUROC (mean of 6 folds)")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(); fig.savefig("5_results/ablations/fig2_smote_leakage.png", dpi=300)
print(dict(zip("ABC", [round(v, 3) for v in vals])))

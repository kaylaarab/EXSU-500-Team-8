"""Shared helpers for the MIMIC-IV experiment: paths, safe output, code mappings, metrics.

Data-use rules built in here (PhysioNet credentialed data use agreement):
- nothing prints or saves a row of patient data; outputs are counts, rates and model metrics only;
- any count from 1 to 10 is written as "<11";
- an error prints only its type and the file and line, never the message, which can contain data values.
"""
import os
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import average_precision_score, roc_auc_score

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
MIMIC = Path(os.environ.get("MIMIC_DIR", Path.home() / "mimiciv-3.1"))
DERIVED = Path(os.environ.get("MIMIC_DERIVED", MIMIC / "derived"))     # outside the repository
UCI_DATA = Path(os.environ.get("UCI_DATA", REPO / "data"))
RESULTS = HERE / "results"
SMALL = 11
SEED = 42


def run_safely(main):
    """Run main(); on error print only the exception type and code locations, then exit 1."""
    try:
        main()
    except Exception as e:  # noqa: BLE001
        frames = [f"{Path(f.filename).name}:{f.lineno}" for f in traceback.extract_tb(e.__traceback__)]
        print(f"ERROR {type(e).__name__} at " + " <- ".join(reversed(frames)), file=sys.stderr)
        sys.exit(1)


def n_str(n):
    n = int(n)
    return "<11" if 0 < n < SMALL else str(n)


def save_table(df, name, count_cols=()):
    """Write an aggregate table to results/, with small counts suppressed."""
    out = df.copy()
    for c in count_cols:
        out[c] = out[c].map(n_str)
    RESULTS.mkdir(exist_ok=True)
    out.to_csv(RESULTS / name, index=False)
    return out


# ---------- code mappings to the UCI categories ----------
INPATIENT_TYPES = {"EW EMER.": "1", "DIRECT EMER.": "1", "URGENT": "2",
                   "ELECTIVE": "3", "SURGICAL SAME DAY ADMISSION": "3"}
PLANNED_TYPES = {"ELECTIVE", "SURGICAL SAME DAY ADMISSION"}
ADMISSION_SOURCE = {"EMERGENCY ROOM": "7", "PHYSICIAN REFERRAL": "1", "CLINIC REFERRAL": "2",
                    "WALK-IN/SELF REFERRAL": "1", "TRANSFER FROM HOSPITAL": "4",
                    "TRANSFER FROM SKILLED NURSING FACILITY": "5", "INTERNAL TRANSFER TO OR FROM PSYCH": "6",
                    "AMBULATORY SURGERY TRANSFER": "25", "PROCEDURE SITE": "1", "PACU": "6",
                    "INFORMATION NOT AVAILABLE": "9"}
DISCHARGE = {"HOME": "1", "HOME HEALTH CARE": "6", "SKILLED NURSING FACILITY": "3", "REHAB": "22",
             "CHRONIC/LONG TERM ACUTE CARE": "23", "ACUTE HOSPITAL": "2", "AGAINST ADVICE": "7",
             "PSYCH FACILITY": "28", "ASSISTED LIVING": "1", "HEALTHCARE FACILITY": "5",
             "OTHER FACILITY": "5"}
DEAD_OR_HOSPICE = {"DIED", "HOSPICE"}

# UCI drug columns; each maps to the name fragments that identify it in prescriptions.drug (lower case)
DRUGS = {
    "metformin": [["metformin"]], "repaglinide": [["repaglinide"]], "nateglinide": [["nateglinide"]],
    "chlorpropamide": [["chlorpropamide"]], "glimepiride": [["glimepiride"]], "acetohexamide": [["acetohexamide"]],
    "glipizide": [["glipizide"]], "glyburide": [["glyburide"], ["glibenclamide"]], "tolbutamide": [["tolbutamide"]],
    "pioglitazone": [["pioglitazone"]], "rosiglitazone": [["rosiglitazone"]], "acarbose": [["acarbose"]],
    "miglitol": [["miglitol"]], "troglitazone": [["troglitazone"]], "tolazamide": [["tolazamide"]],
    "insulin": [["insulin"]],
    "glyburide-metformin": [["glyburide", "metformin"], ["glucovance"]],
    "glipizide-metformin": [["glipizide", "metformin"]],
    "glimepiride-pioglitazone": [["glimepiride", "pioglitazone"], ["duetact"]],
    "metformin-rosiglitazone": [["metformin", "rosiglitazone"], ["avandamet"]],
    "metformin-pioglitazone": [["metformin", "pioglitazone"], ["actoplus"]],
}
COMBOS = [k for k in DRUGS if "-" in k]


def drug_flags(names: pd.Series) -> pd.DataFrame:
    """names: lower-case drug strings. Returns one boolean column per UCI drug.
    A combination product counts as the combination, not as its single components."""
    out = {}
    for col, alternatives in DRUGS.items():
        hit = pd.Series(False, index=names.index)
        for parts in alternatives:
            m = pd.Series(True, index=names.index)
            for p in parts:
                m &= names.str.contains(p, regex=False)
            hit |= m
        out[col] = hit
    df = pd.DataFrame(out)
    combo_any = df[COMBOS].any(axis=1)
    for single in ["metformin", "glyburide", "glipizide", "glimepiride", "pioglitazone", "rosiglitazone"]:
        df[single] &= ~combo_any
    return df


def race_group(r: pd.Series) -> pd.Series:
    r = r.fillna("").str.upper()
    g = pd.Series("?", index=r.index)
    g[r.str.startswith("WHITE") | r.isin(["PORTUGUESE"])] = "Caucasian"
    g[r.str.startswith("BLACK")] = "AfricanAmerican"
    g[r.str.startswith("HISPANIC") | r.str.contains("SOUTH AMERICAN")] = "Hispanic"
    g[r.str.startswith("ASIAN")] = "Asian"
    g[r.isin(["OTHER", "AMERICAN INDIAN/ALASKA NATIVE", "NATIVE HAWAIIAN OR OTHER PACIFIC ISLANDER",
              "MULTIPLE RACE/ETHNICITY"])] = "Other"
    return g


def age_band(age: pd.Series) -> pd.Series:
    lo = (np.clip(age, 0, 99) // 10 * 10).astype(int)
    return "[" + lo.astype(str) + "-" + (lo + 10).astype(str) + ")"


def group_icd(code, version):
    """Same nine groups as scripts/01_preprocess.py group_icd9; ICD-10 mapped by chapter."""
    if code is None or (isinstance(code, float) and np.isnan(code)):
        return "Missing"
    code = str(code).strip().upper()
    if int(version) == 9:
        if code[:1] in ("V", "E"):
            return "Other"
        try:
            c = float(code[:3] + "." + code[3:]) if len(code) > 3 else float(code)
        except ValueError:
            return "Other"
        if 390 <= c < 460 or int(c) == 785:
            return "Circulatory"
        if 460 <= c < 520 or int(c) == 786:
            return "Respiratory"
        if 520 <= c < 580 or int(c) == 787:
            return "Digestive"
        if int(c) == 250:
            return "Diabetes"
        if 800 <= c < 1000:
            return "Injury"
        if 710 <= c < 740:
            return "Musculoskeletal"
        if 580 <= c < 630 or int(c) == 788:
            return "Genitourinary"
        if 140 <= c < 240:
            return "Neoplasms"
        return "Other"
    ch, num = code[:1], code[1:3]
    n = int(num) if num.isdigit() else -1
    if ch == "I" or (ch == "R" and 0 <= n <= 3):
        return "Circulatory"
    if ch == "J" or (ch == "R" and 4 <= n <= 9):
        return "Respiratory"
    if ch == "K" or (ch == "R" and 10 <= n <= 19):
        return "Digestive"
    if ch == "E" and 8 <= n <= 13:
        return "Diabetes"
    if ch in ("S", "T"):
        return "Injury"
    if ch == "M":
        return "Musculoskeletal"
    if ch == "N" or (ch == "R" and 30 <= n <= 39):
        return "Genitourinary"
    if ch == "C" or (ch == "D" and 0 <= n <= 48):
        return "Neoplasms"
    return "Other"


def is_diabetes(code: pd.Series, version: pd.Series) -> pd.Series:
    code = code.astype(str).str.upper()
    v9 = (version == 9) & code.str.startswith("250")
    v10 = (version == 10) & code.str[:3].isin(["E08", "E09", "E10", "E11", "E13"])
    return v9 | v10


def a1c_category(v: pd.Series) -> pd.Series:
    out = pd.Series("None", index=v.index)
    out[v.notna() & (v < 7)] = "Norm"
    out[(v >= 7) & (v <= 8)] = ">7"
    out[v > 8] = ">8"
    return out


# ---------- shared variable set ----------
UCI_DRUG_COLS = list(DRUGS) + ["examide", "citoglipton"]
SHARED_CAT = ["race", "gender", "age", "admission_type_id", "discharge_disposition_id", "admission_source_id",
              "A1Cresult", "diabetesMed", "diag_1_group", "diag_2_group", "diag_3_group"] + list(DRUGS)
SHARED_NUM = ["time_in_hospital", "num_lab_procedures", "num_procedures", "num_medications",
              "number_inpatient", "number_diagnoses"]
SHARED = SHARED_CAT + SHARED_NUM
LABS = {"creatinine": 50912, "urea": 51006, "sodium": 50983, "potassium": 50971, "bicarbonate": 50882,
        "glucose": 50931, "albumin": 50862, "haemoglobin": 51222, "wbc": 51301, "platelets": 51265}
A1C_ITEM = 50852
EXTRA_NUM = [f"last_{k}" for k in LABS] + ["max_glucose", "a1c_value", "n_transfers", "prior_ed_admissions"]
EXTRA_CAT = ["insurance", "first_service", "icu_stay"]


def uci_shared(df: pd.DataFrame) -> pd.DataFrame:
    """UCI rows reduced to the shared variables, coded as in MIMIC.
    ID codes keep the prefix scripts/01_preprocess.py gives them (admission_type_1, ...); m01 writes the same."""
    out = df[[c for c in SHARED if c not in DRUGS]].copy()
    for c in DRUGS:
        out[c] = np.where(df[c].astype(str) == "No", "No", "Yes")
    out["diabetesMed"] = df["diabetesMed"].astype(str)
    out["gender"] = df["gender"].astype(str)
    for c in SHARED_CAT:
        out[c] = out[c].astype(str)
    return out[SHARED]


# ---------- metrics ----------
def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def calibration(y, p):
    """Calibration-in-the-large (intercept with slope fixed at 1), slope, observed/expected, Brier."""
    from scipy.optimize import minimize
    lp = logit(p)

    def nll(b, slope_free):
        a, s = (b[0], b[1]) if slope_free else (b[0], 1.0)
        z = a + s * lp
        return np.sum(np.logaddexp(0, z) - y * z)
    citl = minimize(lambda b: nll(b, False), [0.0]).x[0]
    a, s = minimize(lambda b: nll(b, True), [0.0, 1.0]).x
    return {"calib_intercept": citl, "calib_slope": s, "obs_exp": y.mean() / p.mean(),
            "brier": np.mean((p - y) ** 2)}


def patient_boot(y, preds: dict, groups, n_boot=1000, seed=SEED, ref=None):
    """Patient-level bootstrap. Returns per-model AUROC/AUPRC CIs and, if ref is given, paired AUROC differences."""
    codes, uniq = pd.factorize(pd.Series(groups))
    order = np.argsort(codes, kind="stable")
    bounds = np.searchsorted(codes[order], np.arange(len(uniq) + 1))
    members = [order[bounds[i]:bounds[i + 1]] for i in range(len(uniq))]
    rng = np.random.default_rng(seed)
    keep = {k: [] for k in preds}
    for _ in range(n_boot):
        idx = np.concatenate([members[i] for i in rng.integers(0, len(members), len(members))])
        if y[idx].min() == y[idx].max():
            continue
        for k, p in preds.items():
            keep[k].append((roc_auc_score(y[idx], p[idx]), average_precision_score(y[idx], p[idx])))
    rows = []
    for k, p in preds.items():
        b = np.array(keep[k])
        r = {"model": k, "auroc": roc_auc_score(y, p), "auprc": average_precision_score(y, p)}
        r["auroc_lo"], r["auroc_hi"] = np.percentile(b[:, 0], [2.5, 97.5])
        r["auprc_lo"], r["auprc_hi"] = np.percentile(b[:, 1], [2.5, 97.5])
        if ref is not None and k != ref:
            d = b[:, 0] - np.array(keep[ref])[:, 0]
            r["auroc_diff_vs_" + ref] = r["auroc"] - roc_auc_score(y, preds[ref])
            r["diff_lo"], r["diff_hi"] = np.percentile(d, [2.5, 97.5])
        rows.append(r)
    return pd.DataFrame(rows)


def sens_spec(y, p, thr):
    pred = p >= thr
    return {"sensitivity": (pred & (y == 1)).sum() / max((y == 1).sum(), 1),
            "specificity": (~pred & (y == 0)).sum() / max((y == 0).sum(), 1)}

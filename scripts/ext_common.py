"""
Shared helpers for the extended analyses (scripts 23-28).

Builds the same cleaned cohort and the SAME patient-level train/val/test split as
scripts/01_preprocess.py (asserted below), and adds optional extra feature blocks so each
script can switch them on and off:

  history      seq_num, prev_label, prev_disposition, prev_los, prev_inpatient_30d_flag
               (patient history ordered by encounter_id, as in script 08; assumes encounter_id
               is chronological)
  elix         Elixhauser comorbidity flags (Quan et al. 2005 ICD-9-CM coding, applied to the
               three recorded diagnoses) + elix_count
  ccs          AHRQ CCS single-level category for diag_1/2/3 (HCUP file, see CCS_FILE)
  anypos       "any position" flags for the 9 diagnosis groups + n_chronic (distinct groups)
  rawicd       raw diag_1/2/3 codes (3-character truncation) as categoricals
  meds         n_up, n_down, n_steady, n_active_drugs, insulin_x_a1c, intensified (any Up)
  agemid       age band converted to its midpoint (replaces the age category)
  inter        disposition x prior-inpatient, LOS x number_diagnoses, emergency admission x prior ER
  logcounts    log1p of the visit counts

Nothing here touches the test set; scripts decide what to score on it.
"""
import importlib.util
import re
from pathlib import Path

import numpy as np
import pandas as pd

RAW = "data/diabetic_data.csv"
CCS_FILE = Path("data/ccs/$dxref 2015.csv")   # HCUP Single-Level CCS (ICD-9-CM), see README in 5_results/extended
TARGET = "readmit_30d"

_spec = importlib.util.spec_from_file_location("prep", "scripts/01_preprocess.py")
prep = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(prep)

# ---------------- Elixhauser (Quan 2005, ICD-9-CM enhanced) ----------------
def _r(a, b, step=1):
    """Integer 3-digit range as string prefixes."""
    return [f"{i:03d}" for i in range(a, b + 1, step)]

def _d(prefix, lo, hi):
    """Decimal sub-range, e.g. _d('425', 4, 9) -> 425.4 ... 425.9"""
    return [f"{prefix}.{i}" for i in range(lo, hi + 1)]

ELIX = {
    "chf": ["398.91", "402.01", "402.11", "402.91", "404.01", "404.03", "404.11", "404.13", "404.91", "404.93", *_d("425", 4, 9), "428"],
    "arrhythmia": ["426.0", "426.13", "426.7", "426.9", "426.10", "426.12", *_d("427", 0, 4), *_d("427", 6, 9), "785.0", "996.01", "996.04", "V45.0", "V53.3"],
    "valvular": ["093.2", *_r(394, 397), "424", *_d("746", 3, 6), "V42.2", "V43.3"],
    "pulm_circ": ["415.0", "415.1", "416", "417.0", "417.8", "417.9"],
    "pvd": ["093.0", "437.3", "440", "441", *_d("443", 1, 9), "447.1", "557.1", "557.9", "V43.4"],
    "htn_uncomp": ["401"],
    "htn_comp": _r(402, 405),
    "paralysis": ["334.1", "342", "343", *_d("344", 0, 6), "344.9"],
    "other_neuro": ["331.9", "332.0", "332.1", "333.4", "333.5", "333.92", "334", "335", "336.2", "340", "341", "345", "348.1", "348.3", "780.3", "784.3"],
    "chronic_pulm": ["416.8", "416.9", *_r(490, 505), "506.4", "508.1", "508.8"],
    "dm_uncomp": _d("250", 0, 3),
    "dm_comp": _d("250", 4, 9),
    "hypothyroid": ["240.9", "243", "244", "246.1", "246.8"],
    "renal": ["403.01", "403.11", "403.91", "404.02", "404.03", "404.12", "404.13", "404.92", "404.93", "585", "586", "588.0", "V42.0", "V45.1", "V56"],
    "liver": ["070.22", "070.23", "070.32", "070.33", "070.44", "070.54", "070.6", "070.9", *_d("456", 0, 2), "570", "571", *_d("572", 2, 8), "573.3", "573.4", "573.8", "573.9", "V42.7"],
    "peptic_ulcer": ["531.7", "531.9", "532.7", "532.9", "533.7", "533.9", "534.7", "534.9"],
    "aids": ["042", "043", "044"],
    "lymphoma": ["200", "201", "202", "203.0", "238.6"],
    "metastatic": _r(196, 199),
    "solid_tumor": [*_r(140, 172), *_r(174, 195)],
    "rheumatoid": ["446", "701.0", *_d("710", 0, 4), "710.8", "710.9", "711.2", "714", "719.3", "720", "725", "728.5", "728.89", "729.30"],
    "coagulopathy": ["286", "287.1", *_d("287", 3, 5)],
    "obesity": ["278.0"],
    "weight_loss": [*_r(260, 263), "783.2", "799.4"],
    "fluid_elec": ["253.6", "276"],
    "blood_loss_anemia": ["280.0"],
    "deficiency_anemia": [*_d("280", 1, 9), "281"],
    "alcohol": ["265.2", *_d("291", 1, 3), *_d("291", 5, 9), "303.0", "303.9", "305.0", "357.5", "425.5", "535.3", *_d("571", 0, 3), "980", "V11.3"],
    "drug_abuse": ["292", "304", *_d("305", 2, 9), "V65.42"],
    "psychoses": ["293.8", "295", "296.04", "296.14", "296.44", "296.54", "297", "298"],
    "depression": ["296.2", "296.3", "296.5", "300.4", "309", "311"],
}


def _norm(code):
    """Dataset codes look like '428', '250.83', 'V57', '8'. Zero-pad numeric heads to 3 digits."""
    if code is None or code == "" or pd.isna(code):
        return ""
    code = str(code).strip()
    if code[0].isdigit():
        head, _, tail = code.partition(".")
        code = head.zfill(3) + ("." + tail if tail else "")
    return code


# Most codes in this dataset are truncated to 3 characters (e.g. '427', '278'); only 250.xx keeps
# decimals. A truncated code is matched to a category whose rule is a sub-code of it (e.g. '427'
# -> arrhythmia via 427.0-427.9), EXCEPT for 3-digit heads where the Elixhauser sub-code is a
# small minority of the head (listed here), which would otherwise create many false flags.
_MINOR_HEADS = {"996", "V45", "V53", "785", "780", "784", "783", "799", "070", "093", "437", "447", "557",
                "701", "719", "728", "729", "253", "265", "357", "535", "980", "V65", "V11", "V42", "V43",
                "398", "415", "333", "331", "336", "348", "506", "508", "238", "746", "711", "240", "246",
                "456", "572", "573", "287", "588", "293", "296", "300", "292"}
# per-category exclusions for truncated heads shared by two categories
_MINOR_BY_CAT = {"dm_comp": {"250"}, "alcohol": {"571", "305", "425"}}


def elix_flags(codes):
    """codes: list of normalised strings for one encounter -> dict of 0/1 flags (approximate on
    truncated codes, see _MINOR_HEADS)."""
    out = {}
    for name, prefixes in ELIX.items():
        hit = False
        for c in codes:
            if not c:
                continue
            if any(c.startswith(p) for p in prefixes):
                hit = True
            elif "." not in c and c not in _MINOR_HEADS and c not in _MINOR_BY_CAT.get(name, ()) and any(p.startswith(c + ".") for p in prefixes):
                hit = True
            if hit:
                break
        out[f"elix_{name}"] = int(hit)
    return out


# ---------------- CCS ----------------
def load_ccs_mapper():
    """Map dataset codes to CCS. Exact 5-char match first; truncated codes (e.g. '428')
    get the most common CCS category among full codes sharing that prefix."""
    if not CCS_FILE.exists():
        raise FileNotFoundError(f"{CCS_FILE} missing: download HCUP Single_Level_CCS_2015.zip and unzip into data/ccs/")
    t = pd.read_csv(CCS_FILE, skiprows=1, quotechar="'", dtype=str)
    t.columns = [c.strip("'").strip() for c in t.columns]
    t["code"] = t["ICD-9-CM CODE"].str.strip()
    t["ccs"] = t["CCS CATEGORY"].str.strip()
    exact = dict(zip(t["code"], t["ccs"]))
    prefix = {}
    for L in (3, 4):
        sub = t.assign(p=t["code"].str[:L]).groupby("p")["ccs"].agg(lambda s: s.value_counts().index[0])
        prefix.update({(L, k): v for k, v in sub.items()})

    def f(code):
        c = _norm(code)
        if not c:
            return "missing"
        k = c.replace(".", "")
        if k in exact:
            return "ccs_" + exact[k]
        for L in (4, 3):
            if (L, k[:L]) in prefix:
                return "ccs_" + prefix[(L, k[:L])]
        return "ccs_unmapped"
    return f


MED_COLS = prep.MED_COLS
AGE_MID = {f"[{a}-{a + 10})": a + 5 for a in range(0, 100, 10)}
ICD_GROUPS = ["Circulatory", "Respiratory", "Digestive", "Diabetes", "Injury", "Musculoskeletal", "Genitourinary", "Neoplasms", "Other"]


def build(blocks=()):
    """Return (train, val, test, feature_list, categorical_list) with the requested blocks added."""
    blocks = set(blocks)
    raw = pd.read_csv(RAW, keep_default_na=False, na_values=["?"], low_memory=False,
                      usecols=["encounter_id", "readmitted", "discharge_disposition_id", "time_in_hospital",
                               "diag_1", "diag_2", "diag_3"])
    df = prep.load_and_clean(RAW)
    base_feats = [c for c in df.columns if c not in (TARGET, "patient_nbr", "encounter_id")]
    extra = []
    diag = raw.loc[df.index, ["diag_1", "diag_2", "diag_3"]].fillna("")
    norm = diag.apply(lambda col: col.map(_norm))

    if "history" in blocks:
        df["_lab"] = raw.loc[df.index, "readmitted"]
        df["_disp"] = raw.loc[df.index, "discharge_disposition_id"].astype(str)
        df["_los"] = raw.loc[df.index, "time_in_hospital"]
        df["_enc"] = raw.loc[df.index, "encounter_id"]
        order = df.sort_values(["patient_nbr", "_enc"])
        g = order.groupby("patient_nbr")
        h = pd.DataFrame(index=order.index)
        h["seq_num"] = g.cumcount()
        h["prev_label"] = g["_lab"].shift(1).fillna("none")
        h["prev_disposition"] = "disp_" + g["_disp"].shift(1).fillna("none")
        h["prev_los"] = g["_los"].shift(1).fillna(0)
        df = df.join(h).drop(columns=["_lab", "_disp", "_los", "_enc"])
        extra += ["seq_num", "prev_label", "prev_disposition", "prev_los"]

    if "elix" in blocks:
        e = pd.DataFrame([elix_flags(list(r)) for r in norm.itertuples(index=False)], index=df.index)
        e["elix_count"] = e.sum(axis=1)
        df = df.join(e)
        extra += list(e.columns)

    if "ccs" in blocks:
        f = load_ccs_mapper()
        for i, c in enumerate(["diag_1", "diag_2", "diag_3"], 1):
            df[f"ccs_{i}"] = diag[c].map(f)
        extra += ["ccs_1", "ccs_2", "ccs_3"]

    if "anypos" in blocks:
        for gname in ICD_GROUPS:
            df[f"any_{gname.lower()}"] = (df[["diag_1_group", "diag_2_group", "diag_3_group"]] == gname).any(axis=1).astype(int)
        df["n_dx_groups"] = df[["diag_1_group", "diag_2_group", "diag_3_group"]].nunique(axis=1)
        extra += [f"any_{g.lower()}" for g in ICD_GROUPS] + ["n_dx_groups"]

    if "rawicd" in blocks:
        for i, c in enumerate(["diag_1", "diag_2", "diag_3"], 1):
            df[f"icd3_{i}"] = "icd_" + norm[c].str[:3].replace("", "missing")
        extra += ["icd3_1", "icd3_2", "icd3_3"]

    if "meds" in blocks:
        m = df[MED_COLS]
        df["n_up"] = (m == "Up").sum(axis=1)
        df["n_down"] = (m == "Down").sum(axis=1)
        df["n_steady"] = (m == "Steady").sum(axis=1)
        df["n_active_drugs"] = (m != "No").sum(axis=1)
        df["insulin_x_a1c"] = df["insulin"] + "|" + df["A1Cresult"]
        df["intensified"] = (m == "Up").any(axis=1).astype(int)
        extra += ["n_up", "n_down", "n_steady", "n_active_drugs", "insulin_x_a1c", "intensified"]

    if "agemid" in blocks:
        df["age_mid"] = df["age"].map(AGE_MID).astype(float)
        base_feats = [c for c in base_feats if c != "age"]
        extra += ["age_mid"]

    if "inter" in blocks:
        df["disp_x_prior_inp"] = df["discharge_disposition_id"] + "|" + df["number_inpatient"].clip(upper=3).astype(str)
        df["los_x_ndx"] = df["time_in_hospital"] * df["number_diagnoses"]
        df["emerg_x_prior_er"] = ((df["admission_type_id"] == "admission_type_1") & (df["number_emergency"] > 0)).astype(int)
        extra += ["disp_x_prior_inp", "los_x_ndx", "emerg_x_prior_er"]

    if "logcounts" in blocks:
        for c in ("number_outpatient", "number_emergency", "number_inpatient", "total_prior_visits"):
            df[f"log_{c}"] = np.log1p(df[c])
        extra += [f"log_{c}" for c in ("number_outpatient", "number_emergency", "number_inpatient", "total_prior_visits")]

    tr, va, te = prep.patient_level_split(df)
    # Guard: identical patients to the committed pipeline split
    ref = {s: set(pd.read_csv(f"data/{s}.csv", usecols=["patient_nbr"])["patient_nbr"]) for s in ("train", "val", "test")}
    for s, d in (("train", tr), ("val", va), ("test", te)):
        assert set(d["patient_nbr"]) == ref[s], f"{s} split differs from data/{s}.csv"
    feats = base_feats + extra
    cats = [c for c in feats if not pd.api.types.is_numeric_dtype(df[c])]
    return tr.copy(), va.copy(), te.copy(), feats, cats


def cb_params(y_tr, seed=42, thread_count=2, **kw):
    p = dict(depth=4, learning_rate=0.1, iterations=1000, loss_function="Logloss", eval_metric="AUC",
             scale_pos_weight=float((y_tr == 0).sum() / (y_tr == 1).sum()), random_seed=seed,
             verbose=False, thread_count=thread_count)
    p.update(kw)
    return p


def patient_boot_idx(groups, n_boot=1000, seed=42):
    """Patient-level (cluster) bootstrap index sets."""
    rng = np.random.default_rng(seed)
    groups = np.asarray(groups)
    uniq, inv = np.unique(groups, return_inverse=True)
    rows = [np.flatnonzero(inv == i) for i in range(len(uniq))]
    for _ in range(n_boot):
        pick = rng.integers(0, len(uniq), len(uniq))
        yield np.concatenate([rows[i] for i in pick])


def paired_diff(y, p_a, p_b, groups, metric, n_boot=1000, seed=42):
    """Point estimate and 95% patient-bootstrap CI of metric(p_b) - metric(p_a)."""
    y = np.asarray(y)
    d = []
    for idx in patient_boot_idx(groups, n_boot, seed):
        if y[idx].min() == y[idx].max():
            continue
        d.append(metric(y[idx], p_b[idx]) - metric(y[idx], p_a[idx]))
    return metric(y, p_b) - metric(y, p_a), float(np.percentile(d, 2.5)), float(np.percentile(d, 97.5))

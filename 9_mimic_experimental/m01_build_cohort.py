"""
MIMIC step 1: build the diabetes admission cohort, the outcome and all variables (PROTOCOL.md).

Reads $MIMIC_DIR/hosp (default ~/mimiciv-3.1/hosp). Writes the row-level table to
$MIMIC_DERIVED/cohort.parquet (outside the repository, never committed) and only aggregate
tables to results/: cohort_flow.csv and missing_data.csv.
"""
import numpy as np
import pandas as pd

from mimic_common import (A1C_ITEM, DEAD_OR_HOSPICE, DERIVED, DISCHARGE, ADMISSION_SOURCE, INPATIENT_TYPES,
                          LABS, MIMIC, PLANNED_TYPES, EXTRA_CAT, EXTRA_NUM, SHARED, a1c_category, age_band,
                          drug_flags, group_icd, is_diabetes, n_str, race_group, run_safely, save_table)

H = MIMIC / "hosp"
CHUNK = 5_000_000


def read(name, usecols, filt=None, dates=()):
    """Read a hosp table in chunks, keeping rows that pass filt(chunk)."""
    parts = []
    for ch in pd.read_csv(H / f"{name}.csv.gz", usecols=usecols, chunksize=CHUNK, parse_dates=list(dates),
                          low_memory=False):
        parts.append(ch if filt is None else ch[filt(ch)])
    return pd.concat(parts, ignore_index=True)


def main():
    flow = []
    step = lambda label, df: flow.append({"step": label, "admissions": len(df), "patients": df.subject_id.nunique()})

    adm = read("admissions", ["subject_id", "hadm_id", "admittime", "dischtime", "admission_type",
                              "admission_location", "discharge_location", "insurance", "race",
                              "edregtime", "hospital_expire_flag"], dates=("admittime", "dischtime", "edregtime"))
    pat = read("patients", ["subject_id", "gender", "anchor_age", "anchor_year", "anchor_year_group", "dod"],
               dates=("dod",))
    adm = adm.merge(pat, on="subject_id", how="left")
    step("All admissions in MIMIC-IV", adm)

    # outcome is computed on ALL admissions, before any exclusion, so later stays of any kind count
    adm = adm.sort_values(["subject_id", "admittime"])
    nxt = adm.groupby("subject_id")[["admittime", "admission_type"]].shift(-1)
    gap = (nxt["admittime"] - adm["dischtime"]).dt.total_seconds() / 86400
    adm["readmit_30d"] = (gap <= 30).astype(int)
    adm["readmit_30d_unplanned"] = ((gap <= 30) & ~nxt["admission_type"].isin(PLANNED_TYPES)).astype(int)
    died_after = (adm["dod"] - adm["dischtime"].dt.normalize()).dt.days
    adm["died_30d_not_readmitted"] = ((died_after >= 0) & (died_after <= 30) & (adm["readmit_30d"] == 0)).astype(int)

    # earlier inpatient and ED-route admissions in the 365 days before this one
    inp = adm[adm.admission_type.isin(INPATIENT_TYPES)][["subject_id", "admittime", "edregtime"]].rename(columns={"admittime": "admittime_p", "edregtime": "edregtime_p"})
    prior = adm[["subject_id", "hadm_id", "admittime"]].merge(inp, on="subject_id")
    w = (prior["admittime_p"] < prior["admittime"]) & (prior["admittime_p"] >= prior["admittime"] - pd.Timedelta(days=365))
    prior = prior[w]
    adm = adm.merge(prior.groupby("hadm_id").size().rename("number_inpatient"), on="hadm_id", how="left")
    adm = adm.merge(prior[prior.edregtime_p.notna()].groupby("hadm_id").size().rename("prior_ed_admissions"),
                    on="hadm_id", how="left")
    adm[["number_inpatient", "prior_ed_admissions"]] = adm[["number_inpatient", "prior_ed_admissions"]].fillna(0)

    dx = read("diagnoses_icd", ["subject_id", "hadm_id", "seq_num", "icd_code", "icd_version"])
    dm_hadm = set(dx.loc[is_diabetes(dx.icd_code, dx.icd_version), "hadm_id"])
    adm = adm[adm.hadm_id.isin(dm_hadm)]
    step("Diabetes diagnosis in any position", adm)
    adm = adm[adm.admission_type.isin(INPATIENT_TYPES)]
    step("Inpatient admission type (observation stays left out)", adm)
    adm["time_in_hospital"] = (adm.dischtime.dt.normalize() - adm.admittime.dt.normalize()).dt.days
    adm = adm[adm.time_in_hospital.between(1, 14)]
    step("Length of stay 1 to 14 days", adm)

    hadm = set(adm.hadm_id)
    labs = read("labevents", ["hadm_id", "specimen_id", "itemid", "charttime", "valuenum"],
                filt=lambda c: c.hadm_id.isin(hadm), dates=("charttime",))
    rx = read("prescriptions", ["hadm_id", "drug"], filt=lambda c: c.hadm_id.isin(hadm))
    has = set(labs.hadm_id) & set(rx.hadm_id)
    adm = adm[adm.hadm_id.isin(has)]
    step("At least one lab test and one prescription", adm)
    adm = adm[~adm.discharge_location.isin(DEAD_OR_HOSPICE) & (adm.hospital_expire_flag != 1)]
    step("Not discharged dead or to hospice (final cohort)", adm)
    hadm = set(adm.hadm_id)

    # shared variables
    a = adm.copy()
    a["race"] = race_group(a.race)
    a["gender"] = a.gender.map({"F": "Female", "M": "Male"}).fillna("Unknown/Invalid")
    a["age_years"] = a.anchor_age + (a.admittime.dt.year - a.anchor_year)
    a["age"] = age_band(a.age_years)
    a["admission_type_id"] = "admission_type_" + a.admission_type.map(INPATIENT_TYPES)
    a["admission_source_id"] = "admission_source_" + a.admission_location.map(ADMISSION_SOURCE).fillna("17")
    a["discharge_disposition_id"] = "discharge_disposition_" + a.discharge_location.map(DISCHARGE).fillna("18")

    d = dx[dx.hadm_id.isin(hadm)]
    a = a.merge(d.groupby("hadm_id").size().clip(upper=16).rename("number_diagnoses"), on="hadm_id", how="left")
    for k in (1, 2, 3):
        g = d[d.seq_num == k].copy()
        g[f"diag_{k}_group"] = [group_icd(c, v) for c, v in zip(g.icd_code, g.icd_version)]
        a = a.merge(g[["hadm_id", f"diag_{k}_group"]].drop_duplicates("hadm_id"), on="hadm_id", how="left")
        a[f"diag_{k}_group"] = a[f"diag_{k}_group"].fillna("Missing")
    a = a.merge(d.groupby("hadm_id").icd_version.max().rename("icd_version"), on="hadm_id", how="left")

    pr = read("procedures_icd", ["hadm_id"], filt=lambda c: c.hadm_id.isin(hadm))
    a = a.merge(pr.groupby("hadm_id").size().rename("num_procedures"), on="hadm_id", how="left")

    rx = rx[rx.hadm_id.isin(hadm)].copy()
    rx["name"] = rx.drug.fillna("").str.lower().str.strip()
    a = a.merge(rx.groupby("hadm_id").name.nunique().rename("num_medications"), on="hadm_id", how="left")
    fl = drug_flags(rx.name)
    fl["hadm_id"] = rx.hadm_id.values
    fl = fl.groupby("hadm_id").any()
    fl["diabetesMed"] = fl.any(axis=1)
    fl = pd.DataFrame(np.where(fl.to_numpy(bool), "Yes", "No"), index=fl.index, columns=fl.columns)
    a = a.merge(fl, on="hadm_id", how="left")
    for c in fl.columns:
        a[c] = a[c].fillna("No")

    labs = labs[labs.hadm_id.isin(hadm)]
    a = a.merge(labs.groupby("hadm_id").specimen_id.nunique().rename("num_lab_procedures"), on="hadm_id", how="left")
    a1c = labs[labs.itemid == A1C_ITEM].groupby("hadm_id").valuenum.max().rename("a1c_value")
    a = a.merge(a1c, on="hadm_id", how="left")
    a["A1Cresult"] = a1c_category(a.a1c_value)

    # extra variables (question 2)
    sel = labs[labs.itemid.isin(LABS.values()) & labs.valuenum.notna()].sort_values("charttime")
    last = sel.groupby(["hadm_id", "itemid"]).valuenum.last().unstack()
    last = last.rename(columns={v: f"last_{k}" for k, v in LABS.items()})
    a = a.merge(last, on="hadm_id", how="left")
    a = a.merge(sel[sel.itemid == LABS["glucose"]].groupby("hadm_id").valuenum.max().rename("max_glucose"),
                on="hadm_id", how="left")
    sv = read("services", ["hadm_id", "transfertime", "curr_service"], filt=lambda c: c.hadm_id.isin(hadm),
              dates=("transfertime",))
    a = a.merge(sv.sort_values("transfertime").groupby("hadm_id").curr_service.first().rename("first_service"),
                on="hadm_id", how="left")
    tr = read("transfers", ["hadm_id", "eventtype", "careunit"], filt=lambda c: c.hadm_id.isin(hadm))
    tr = tr[tr.eventtype != "discharge"]
    icu = tr.careunit.fillna("").str.contains("ICU|Intensive Care|CCU", regex=True)
    a = a.merge(tr.groupby("hadm_id").size().rename("n_transfers"), on="hadm_id", how="left")
    a["icu_stay"] = np.where(a.hadm_id.isin(set(tr.loc[icu, "hadm_id"])), "Yes", "No")
    a["insurance"] = a.insurance.fillna("Unknown")
    a["first_service"] = a.first_service.fillna("Unknown")
    for c in ["num_procedures", "num_medications", "num_lab_procedures", "number_diagnoses", "n_transfers"]:
        a[c] = a[c].fillna(0)

    keep = (["subject_id", "hadm_id", "anchor_year_group", "icd_version", "age_years", "readmit_30d",
             "readmit_30d_unplanned", "died_30d_not_readmitted"] + SHARED + EXTRA_NUM + EXTRA_CAT)
    a = a[keep]
    DERIVED.mkdir(parents=True, exist_ok=True)
    a.to_parquet(DERIVED / "cohort.parquet", index=False)

    fl_df = pd.DataFrame(flow)
    fl_df["readmitted_30d"] = [""] * (len(fl_df) - 1) + [n_str(a.readmit_30d.sum())]
    save_table(fl_df, "cohort_flow.csv", count_cols=["admissions", "patients"])
    miss = pd.DataFrame({"variable": EXTRA_NUM, "missing_pct": [round(100 * a[c].isna().mean(), 1) for c in EXTRA_NUM]})
    save_table(miss, "missing_data.csv")
    print(fl_df.assign(admissions=fl_df.admissions.map(n_str), patients=fl_df.patients.map(n_str)).to_string(index=False))
    print(f"30-day readmission rate: {a.readmit_30d.mean():.3f}; unplanned: {a.readmit_30d_unplanned.mean():.3f}")
    print("anchor_year_group admissions:", {k: n_str(v) for k, v in a.anchor_year_group.value_counts().sort_index().items()})


if __name__ == "__main__":
    run_safely(main)

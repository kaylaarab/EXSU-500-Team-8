"""
Demo interface (v2): 30-day readmission risk for diabetic inpatients (EXSU 500, Team 8).

COURSE PROTOTYPE for research and educational purposes. NOT a medical device. NOT for clinical use.
Run from the repository root:  streamlit run 7_interface/app.py

v2 changes the layout and presentation only. The model, the features sent to it, the Platt
calibration and the risk bands are the same as in v1 (archived in archive/v1/).
"""
import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
from catboost import CatBoostClassifier, Pool

HERE = Path(__file__).parent
st.set_page_config(page_title="Readmission risk prototype", page_icon="🩺", layout="wide")

DISCLAIMER = ("**Course prototype for research and educational purposes. This is not a medical device and must not be "
              "used for clinical decisions.** It was trained on 1999-2008 US hospital records and has not been validated "
              "on any current patient population.")
RISK_LABEL = "Estimated 30-day readmission risk"
BAND_COLOUR = {"low": "#15803d", "moderate": "#b45309", "high": "#b91c1c"}
BAND_FILL = {"low": "#dcfce7", "moderate": "#fef3c7", "high": "#fee2e2"}

st.markdown("""
<style>
.block-container {padding-top: 2.2rem; max-width: 1280px;}
h1 {font-size: 2.0rem !important; margin-bottom: 0 !important;}
.subtitle {color: #475569; font-size: 1.02rem; margin: 0.2rem 0 0.8rem 0;}
.pill {display: inline-block; padding: 0.15rem 0.6rem; border-radius: 999px; font-size: 0.78rem;
       font-weight: 600; background: #e0f2f1; color: #0f766e; margin-left: 0.4rem; vertical-align: middle;}
.band {display: inline-block; padding: 0.25rem 0.8rem; border-radius: 8px; font-weight: 700; letter-spacing: 0.04em;}
.muted {color: #64748b; font-size: 0.9rem;}
.empty-card {border: 1px dashed #cbd5e1; border-radius: 12px; padding: 1.4rem; color: #64748b; background: #f8fafc;}
div[data-testid="stMetricValue"] {font-size: 2.6rem;}
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load():
    cfg = json.loads((HERE / "model/config.json").read_text())
    model = CatBoostClassifier()
    model.load_model(str(HERE / "model/catboost.cbm"))
    return cfg, model


cfg, model = load()
M, B = cfg["metrics"], cfg["bands"]

# Friendly labels for coded fields (from the dataset's IDS_mapping.csv)
ADM_TYPE = {1: "Emergency", 2: "Urgent", 3: "Elective", 4: "Newborn", 5: "Not available", 6: "Not recorded", 7: "Trauma centre", 8: "Not mapped"}
DISCH = {1: "Home", 2: "Another short-term hospital", 3: "Skilled nursing facility", 4: "Intermediate care facility",
         5: "Other inpatient care institution", 6: "Home with home health service", 7: "Left against medical advice",
         18: "Not recorded", 22: "Rehabilitation facility", 23: "Long-term care hospital", 25: "Not mapped", 28: "Psychiatric hospital"}
EXCLUDED_DISCHARGE = {"Died or hospice care": "Patients who died or went to hospice were excluded from training, because they cannot be readmitted. The model gives no score for them."}
ADM_SRC = {1: "Physician referral", 2: "Clinic referral", 3: "HMO referral", 4: "Transfer from a hospital", 5: "Transfer from a skilled nursing facility",
           6: "Transfer from another health facility", 7: "Emergency room", 9: "Not available", 17: "Not recorded", 20: "Not mapped"}
CODE_LABELS = {"admission_type": ADM_TYPE, "discharge_disposition": DISCH, "admission_source": ADM_SRC}

NICE = {"number_inpatient": "Inpatient visits last year", "number_emergency": "Emergency visits last year", "number_outpatient": "Outpatient visits last year",
        "total_prior_visits": "Total visits last year", "discharge_disposition_id": "Discharged to", "admission_type_id": "Admission type",
        "admission_source_id": "Admission source", "time_in_hospital": "Days in hospital", "number_diagnoses": "Number of diagnoses",
        "num_medications": "Medications given", "num_lab_procedures": "Lab procedures", "num_procedures": "Other procedures", "age": "Age band",
        "gender": "Sex", "race": "Race", "payer_code": "Payer", "medical_specialty": "Admitting specialty", "A1Cresult": "HbA1c result",
        "max_glu_serum": "Glucose result", "insulin": "Insulin", "metformin": "Metformin", "change": "Medication changed", "diabetesMed": "On diabetes drug",
        "diag_1_group": "Primary diagnosis", "diag_2_group": "Secondary diagnosis", "diag_3_group": "Third diagnosis",
        "num_med_changes": "Number of drug changes", "a1c_measured_and_changed": "HbA1c measured and drugs changed"}
VALUE_WORDS = {"None": "not measured", "Ch": "yes", "No": "no", "Yes": "yes"}


def code_options(col, labels):
    out = {}
    for v in cfg["choices"][col]:
        n = int(v.rsplit("_", 1)[1])
        out[labels.get(n, f"Code {n}")] = v
    return out


def friendly_value(value):
    """'discharge_disposition_3' -> 'Skilled nursing facility'; other values made readable."""
    s = str(value)
    prefix, _, num = s.rpartition("_")
    if prefix in CODE_LABELS and num.isdigit():
        return CODE_LABELS[prefix].get(int(num), f"code {num}")
    return VALUE_WORDS.get(s, s.replace("_", " "))


PRESETS = {
    "Example: lower-risk patient": dict(k_age="[50-60)", k_gender="Female", k_tih=2, k_nlab=30, k_nproc=0, k_nmed=8, k_ndx=5, k_nin=0, k_ned=0,
                                         k_nout=0, k_a1c="None", k_glu="None", k_insulin="No", k_metformin="Steady", k_changed="No",
                                         k_disch="Home", k_adm_type="Elective", k_adm_src="Physician referral", k_d1="Other"),
    "Example: higher-risk patient": dict(k_age="[70-80)", k_gender="Male", k_tih=9, k_nlab=60, k_nproc=2, k_nmed=24, k_ndx=9, k_nin=3, k_ned=2,
                                          k_nout=1, k_a1c=">8", k_glu="None", k_insulin="Up", k_metformin="No", k_changed="Ch",
                                          k_disch="Skilled nursing facility", k_adm_type="Emergency", k_adm_src="Emergency room", k_d1="Circulatory"),
}

INIT = dict(k_age="[70-80)", k_gender="Female", k_race=cfg["defaults"]["race"], k_payer=cfg["defaults"]["payer_code"],
            k_specialty=cfg["defaults"]["medical_specialty"], k_tih=4, k_adm_type="Emergency", k_adm_src="Emergency room", k_disch="Home",
            k_nlab=43, k_nproc=1, k_nmed=15, k_ndx=8, k_nin=0, k_ned=0, k_nout=0, k_a1c="None", k_glu="None", k_insulin="Steady",
            k_metformin="No", k_on_dm_med="Yes", k_changed="No", k_d1="Circulatory", k_d2=cfg["defaults"]["diag_2_group"],
            k_d3=cfg["defaults"]["diag_3_group"])
for _k, _v in INIT.items():
    st.session_state.setdefault(_k, _v)

# One silent rerun on a session's first run, so the browser never sees a widget's default before
# the session_state values above arrive (fresh-load race logged 2026-10-26 in progress_log.md).
if not st.session_state.get("_booted"):
    st.session_state["_booted"] = True
    st.rerun()


def load_preset(name):
    for k, v in PRESETS[name].items():
        st.session_state[k] = v


def reset_form():
    for k, v in INIT.items():
        st.session_state[k] = v


def score(row):
    """Raw CatBoost score -> Platt-calibrated probability, exactly as in v1."""
    X = pd.DataFrame([row])[cfg["features"]]
    pool = Pool(X, cat_features=cfg["categorical"])
    raw = float(model.predict_proba(pool)[0, 1])
    z = np.log(np.clip(raw, 1e-6, 1 - 1e-6) / (1 - np.clip(raw, 1e-6, 1 - 1e-6)))
    p = float(1 / (1 + np.exp(-(cfg["calibration"]["coef"] * z + cfg["calibration"]["intercept"]))))
    return p, X, pool


def risk_scale(p):
    """Horizontal scale showing the three risk bands and where this patient falls."""
    lo, hi, top = cfg["band_cutoffs"]["low"], cfg["band_cutoffs"]["high"], max(0.40, p + 0.04)
    seg = pd.DataFrame([
        dict(band="Low", x0=0, x1=lo, c=BAND_FILL["low"], t=BAND_COLOUR["low"]),
        dict(band="Moderate", x0=lo, x1=hi, c=BAND_FILL["moderate"], t=BAND_COLOUR["moderate"]),
        dict(band="High", x0=hi, x1=top, c=BAND_FILL["high"], t=BAND_COLOUR["high"]),
    ])
    x = alt.X("x0:Q", scale=alt.Scale(domain=[0, top]), axis=alt.Axis(format="%", title=None, tickCount=5, domain=False))
    bars = alt.Chart(seg).mark_rect(y=28, y2=52, cornerRadius=4).encode(x=x, x2="x1:Q", color=alt.Color("c:N", scale=None), tooltip=["band"])
    names = alt.Chart(seg).transform_calculate(mid="(datum.x0 + datum.x1) / 2").mark_text(y=66, fontSize=12, fontWeight="bold").encode(
        x="mid:Q", text="band:N", color=alt.Color("t:N", scale=None))
    avg = alt.Chart(pd.DataFrame({"x": [M["prevalence"]]})).mark_rule(y=24, y2=56, strokeDash=[3, 3], color="#475569").encode(x="x:Q")
    marker = alt.Chart(pd.DataFrame({"x": [p]})).mark_rule(y=20, y2=60, size=3, color="#0f172a").encode(x="x:Q")
    value = alt.Chart(pd.DataFrame({"x": [p], "t": [f"{p * 100:.1f}%"]})).mark_text(y=10, fontWeight="bold", fontSize=13, color="#0f172a").encode(
        x="x:Q", text="t:N")
    return (bars + avg + marker + names + value).properties(height=78).configure_view(strokeWidth=0)


# ---------------------------------------------------------------- header
st.markdown('<h1>30-day readmission risk <span class="pill">PROTOTYPE</span></h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Diabetic inpatients, scored at discharge with a calibrated CatBoost model '
            f'(test AUROC {M["auroc"]:.3f}). EXSU 500, Team 8, Fall 2026.</p>', unsafe_allow_html=True)
st.warning(DISCLAIMER)

tab_calc, tab_perf, tab_limits = st.tabs(["Risk calculator", "How well it works", "Fairness and limits"])

# ---------------------------------------------------------------- calculator
with tab_calc:
    left, right = st.columns([3, 2], gap="large")
    with left:
        pc = st.columns([1, 1, 0.6])
        for i, name in enumerate(PRESETS):
            pc[i].button(name, on_click=load_preset, args=(name,), width="stretch")
        pc[2].button("Reset", on_click=reset_form, width="stretch")
        st.caption("The example buttons fill the form with made-up patients. Press *Estimate risk* afterwards. "
                   "Fields you do not change keep the most common value in the training data.")
        with st.form("inputs", border=False):
            with st.container(border=True):
                st.markdown("**Patient**")
                a1, a2 = st.columns(2)
                age = a1.selectbox("Age band", cfg["choices"]["age"], key="k_age")
                gender = a2.selectbox("Sex", [g for g in cfg["choices"]["gender"] if g != "Unknown/Invalid"], key="k_gender")
                race = a1.selectbox("Race (as recorded in the dataset)", cfg["choices"]["race"], key="k_race")
                payer = a2.selectbox("Payer", cfg["choices"]["payer_code"], key="k_payer")
                specialty = st.selectbox("Admitting specialty", cfg["choices"]["medical_specialty"], key="k_specialty")
            with st.container(border=True):
                st.markdown("**This hospital stay**")
                b1, b2 = st.columns(2)
                adm_t = code_options("admission_type_id", ADM_TYPE)
                adm_type = b1.selectbox("Admission type", list(adm_t), key="k_adm_type")
                adm_s = code_options("admission_source_id", ADM_SRC)
                adm_src = b2.selectbox("Admission source", list(adm_s), key="k_adm_src")
                dis = code_options("discharge_disposition_id", DISCH)
                disch = b1.selectbox("Discharged to", list(dis) + list(EXCLUDED_DISCHARGE), key="k_disch")
                tih = b2.number_input("Days in hospital", min_value=1, max_value=14, key="k_tih")
                nlab = b1.number_input("Lab procedures", min_value=0, max_value=132, key="k_nlab")
                nproc = b2.number_input("Other procedures", min_value=0, max_value=6, key="k_nproc")
                nmed = b1.number_input("Distinct medications given", min_value=1, max_value=81, key="k_nmed")
                ndx = b2.number_input("Number of diagnoses recorded", min_value=1, max_value=16, key="k_ndx")
                dgroups = cfg["choices"]["diag_1_group"]
                c1, c2, c3 = st.columns(3)
                d1 = c1.selectbox("Primary diagnosis group", dgroups, key="k_d1")
                d2 = c2.selectbox("Secondary diagnosis group", dgroups, key="k_d2")
                d3 = c3.selectbox("Third diagnosis group", dgroups, key="k_d3")
            with st.container(border=True):
                st.markdown("**Past year and diabetes care**")
                h1, h2, h3 = st.columns(3)
                nin = h1.number_input("Inpatient visits in the past year", min_value=0, max_value=21, key="k_nin")
                ned = h2.number_input("Emergency visits in the past year", min_value=0, max_value=76, key="k_ned")
                nout = h3.number_input("Outpatient visits in the past year", min_value=0, max_value=42, key="k_nout")
                e1, e2 = st.columns(2)
                a1c = e1.selectbox("HbA1c result", ["None", "Norm", ">7", ">8"], format_func=lambda v: {"None": "Not measured"}.get(v, v), key="k_a1c")
                glu = e2.selectbox("Serum glucose result", ["None", "Norm", ">200", ">300"], format_func=lambda v: {"None": "Not measured"}.get(v, v), key="k_glu")
                insulin = e1.selectbox("Insulin", ["No", "Steady", "Up", "Down"], key="k_insulin")
                metformin = e2.selectbox("Metformin", ["No", "Steady", "Up", "Down"], key="k_metformin")
                on_dm_med = e1.selectbox("On any diabetes medication", ["Yes", "No"], key="k_on_dm_med")
                changed = e2.selectbox("Medication changed during stay", ["No", "Ch"], format_func=lambda v: "Yes" if v == "Ch" else "No", key="k_changed")
            go = st.form_submit_button("Estimate risk", type="primary", width="stretch")

    result = None
    with right:
        st.markdown("#### Result")
        if not go:
            st.markdown('<div class="empty-card">Fill in the form, or load an example, then press <b>Estimate risk</b>. '
                        'The estimate, its risk band and the factors behind it will appear here.</div>', unsafe_allow_html=True)
        else:
            try:
                if disch in EXCLUDED_DISCHARGE:
                    st.info(EXCLUDED_DISCHARGE[disch])
                else:
                    row = dict(cfg["defaults"])
                    row.update(age=age, gender=gender, race=race, payer_code=payer, medical_specialty=specialty,
                               time_in_hospital=tih, admission_type_id=adm_t[adm_type], admission_source_id=adm_s[adm_src],
                               discharge_disposition_id=dis[disch], num_lab_procedures=nlab, num_procedures=nproc,
                               num_medications=nmed, number_diagnoses=ndx, number_inpatient=nin, number_emergency=ned,
                               number_outpatient=nout, A1Cresult=a1c, max_glu_serum=glu, insulin=insulin, metformin=metformin,
                               diabetesMed=on_dm_med, change=changed, diag_1_group=d1, diag_2_group=d2, diag_3_group=d3)
                    for c in cfg["med_columns"]:
                        if c not in ("insulin", "metformin"):
                            row[c] = "No"                               # other drugs: "No" (over 99% of training rows)
                    row["total_prior_visits"] = nin + ned + nout
                    row["num_med_changes"] = sum(row[c] in ("Up", "Down") for c in cfg["med_columns"])
                    row["a1c_measured_and_changed"] = int(a1c != "None" and changed == "Ch")
                    p, X, pool = score(row)
                    band = "low" if p < cfg["band_cutoffs"]["low"] else ("moderate" if p < cfg["band_cutoffs"]["high"] else "high")
                    result = (p, X, pool, band)
                    with st.container(border=True):
                        st.metric(RISK_LABEL, f"{p * 100:.1f}%",
                                  delta=f"{(p - M['prevalence']) * 100:+.1f} points vs average ({M['prevalence'] * 100:.1f}%)", delta_color="inverse")
                        st.markdown(f'<span class="band" style="background:{BAND_FILL[band]};color:{BAND_COLOUR[band]}">'
                                    f'{band.upper()} RISK</span>', unsafe_allow_html=True)
                        st.altair_chart(risk_scale(p), width="stretch")
                        st.caption("Black line: this patient. Dashed line: average readmission rate. Band cut-offs were set on validation data.")
                        st.markdown(f"Of **{B[band]['n']:,}** unseen test patients in the {band} band, "
                                    f"**{B[band]['observed_rate'] * 100:.1f}%** were readmitted within 30 days "
                                    f"(low {B['low']['observed_rate'] * 100:.1f}%, moderate {B['moderate']['observed_rate'] * 100:.1f}%, "
                                    f"high {B['high']['observed_rate'] * 100:.1f}%).")
                        st.caption("The model ranks patients only moderately well (AUROC about 0.68). Read the estimate as a rough relative risk.")
            except Exception as e:                                      # never crash on odd input
                st.error(f"Could not compute a score for these inputs ({type(e).__name__}). Please check the values and try again.")

    if result is not None:
        p, X, pool, band = result
        with st.container(border=True):
            st.subheader("What pushed the estimate up or down")
            sv = model.get_feature_importance(pool, type="ShapValues")[0][:-1]
            contrib = pd.DataFrame({"feature": cfg["features"], "effect": sv, "value": [X.iloc[0][f] for f in cfg["features"]]})
            top = contrib.reindex(contrib.effect.abs().sort_values(ascending=False).index).head(10).reset_index(drop=True)
            top["label"] = [f"{NICE.get(f, f)}: {('yes' if int(v) else 'no') if f == 'a1c_measured_and_changed' else friendly_value(v)}"[:60]
                            for f, v in zip(top.feature, top.value)]
            st.session_state["explanation_labels"] = list(top["label"])
            top["direction"] = np.where(top.effect > 0, "raises risk", "lowers risk")
            chart = alt.Chart(top).mark_bar(cornerRadius=3).encode(
                x=alt.X("effect:Q", title="Effect on the model's score (log-odds)"),
                y=alt.Y("label:N", sort=None, title=None, axis=alt.Axis(labelLimit=420, labelFontSize=13, labelOverlap=False),
                        scale=alt.Scale(paddingInner=0.25)),
                color=alt.Color("direction:N", scale=alt.Scale(domain=["raises risk", "lowers risk"], range=["#dc2626", "#2563eb"]),
                                legend=alt.Legend(title=None, orient="top")),
                tooltip=["label", alt.Tooltip("effect:Q", format="+.3f")]).properties(height=36 * len(top))
            st.altair_chart(chart, width="stretch")
            st.caption("SHAP values for this patient. They show what the model relies on, not what causes readmission.")

# ---------------------------------------------------------------- performance
with tab_perf:
    st.markdown("Results on the held-out test set (14,913 stays from patients the model never saw), scored once.")
    a, b, c, d, e = st.columns(5)
    a.metric("AUROC", f"{M['auroc']:.3f}", help="0.5 is chance, 1.0 is perfect ranking")
    b.metric("AUPRC", f"{M['auprc']:.3f}", help=f"A model that guesses at random scores {M['prevalence']:.3f}")
    c.metric("Sensitivity", f"{M['sensitivity']:.2f}", help="Share of truly readmitted patients flagged at the operating threshold")
    d.metric("Specificity", f"{M['specificity']:.2f}")
    e.metric("Accuracy", f"{M['accuracy']:.2f}", help=f"Always answering 'not readmitted' would score {M['always_no_accuracy']:.2f} with 0 sensitivity")
    st.caption(f"Operating threshold {M['threshold'] * 100:.1f}% risk, chosen on validation data. Accuracy is shown next to sensitivity "
               "because only 11% of stays end in readmission.")
    mv = cfg.get("model_version")
    if mv:
        st.caption(f"Model trained {mv.get('trained', 'date unknown')}. {mv.get('note', '')}")
    img = HERE / "assets/calibration_and_decision_curve.png"
    if img.exists():
        st.subheader("Is the percentage trustworthy?")
        st.image(str(img))
        st.caption("Left: predicted risk against observed readmission on test patients. The calibrated estimate follows the diagonal "
                   "(Brier 0.094, expected calibration error 0.007); the raw model score must not be read as a probability. "
                   "Right: net benefit of flagging patients at different thresholds, compared with flagging everyone or no one.")
    f = HERE / "assets/model_comparison.csv"
    if f.exists():
        st.subheader("All models compared (test set)")
        st.dataframe(pd.read_csv(f).round(3), hide_index=True, width="stretch")
    f = HERE / "assets/model_variations_log.csv"
    if f.exists():
        with st.expander("Every model variation we tried (experiment log)"):
            st.dataframe(pd.read_csv(f)[["id", "stage", "script", "model", "auroc", "auprc", "accuracy", "sensitivity", "specificity", "takeaway"]].round(3),
                         hide_index=True, width="stretch")

# ---------------------------------------------------------------- fairness and limits
with tab_limits:
    f = HERE / "assets/subgroup_performance.csv"
    if f.exists():
        st.subheader("Does it work equally well for everyone?")
        sg = pd.read_csv(f).fillna({"note": ""})
        st.dataframe(sg[["attribute", "group", "n", "positives", "auroc", "auroc_lo", "auroc_hi", "accuracy" if "accuracy" in sg else "acc", "sens", "spec", "note"]]
                     .rename(columns={"acc": "accuracy", "sens": "sensitivity", "spec": "specificity"}).round(3), hide_index=True, width="stretch")
        st.caption("At the operating threshold (11.6%). The model catches about 62% of women's readmissions but 52% of men's, and discriminates "
                   "less well for patients 70 and over. Race groups other than Caucasian and African American have too few readmissions to judge. "
                   "No intersections were tested.")
    st.subheader("Limits you should know")
    st.markdown(
        "- **Not clinical software.** Research and teaching only.\n"
        "- **Old, narrow data:** 130 US hospitals, 1999-2008, inpatient diabetes stays. Practice and coding have changed since.\n"
        "- **Moderate accuracy:** about 1 in 6 patients flagged at the operating point is truly readmitted, and about 4 in 10 readmissions are missed. "
        "The data has no lab values at discharge, social factors, follow-up plans or clinical notes.\n"
        "- **Population skew:** about three quarters of patients are recorded as White and 45% are over 70, so estimates for small groups are unreliable.\n"
        "- **Not scored:** patients who died or went to hospice.\n"
        "- **Unlisted drugs are assumed 'No'**, and fields you leave unchanged use the most common training value.")
    st.markdown("**Data:** UCI *Diabetes 130-US Hospitals* (1999-2008, 101,766 stays, CC BY 4.0). 99,343 stays were used after excluding "
                "patients who died or went to hospice, split by patient so no patient is in both training and test data. "
                "Source code and documentation: [project repository](https://github.com/kaylaarab/EXSU-500-Team-8).")

st.divider()
st.caption(DISCLAIMER)

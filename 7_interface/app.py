"""
Demo interface (v3, bilingual redesign): discharge readmission check for diabetic inpatients (EXSU 500, Team 8).

COURSE PROTOTYPE for research and educational purposes. NOT a medical device. NOT for clinical use.
Primary user: the transitions-of-care (discharge-planning) team. See REDESIGN_PROPOSAL.md.
Same model, calibration and risk bands as the earlier versions in archive/v1/ and archive/v2/.

Run locally:  streamlit run 7_interface/app.py
Text (English / French) lives in i18n/strings.json. Lookup tables come from scripts/28_interface_assets.py.
"""
import io
import json
from pathlib import Path

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st
from catboost import CatBoostClassifier, Pool

HERE = Path(__file__).parent
st.set_page_config(page_title="Readmission check / Vérification de réadmission", page_icon="🩺", layout="wide")

HIDDEN = ("gender", "race", "payer_code")          # never asked, never shown as a reason


DATA_FILES = ("model/config.json", "model/catboost.cbm", "model/interface_assets.json", "i18n/strings.json")


@st.cache_resource
def load(stamp):
    # stamp = the data files' modification times. It is part of the cache key: when the repository is updated on
    # the server, the files get new times and are read again, instead of the cache keeping the old text and model.
    cfg = json.loads((HERE / "model/config.json").read_text())
    model = CatBoostClassifier()
    model.load_model(str(HERE / "model/catboost.cbm"))
    v2 = json.loads((HERE / "model/interface_assets.json").read_text())
    strings = json.loads((HERE / "i18n/strings.json").read_text(encoding="utf-8"))
    return cfg, model, v2, strings


cfg, model, V2, S = load(tuple((HERE / f).stat().st_mtime_ns for f in DATA_FILES))
M = cfg["metrics"]
HID = pd.DataFrame(V2["hidden_attributes"])
CAP = pd.DataFrame(V2["capacity"])

# ---------------------------------------------------------------- language
st.session_state.setdefault("lang", "en")
LANG = st.session_state["lang"]          # bound once per run, so widget format functions do not read session state later


def T(key, **kw):
    s = S.get(key, {}).get(LANG) or S.get(key, {}).get("en") or key
    return s.format(**kw) if kw else s


def L(pair):                                       # pair = (en, fr)
    return pair[1] if LANG == "fr" else pair[0]


def colon():
    return "\u00a0:" if LANG == "fr" else ":"


def pct(x, d=0):
    s = f"{x * 100:.{d}f}"
    return s.replace(".", ",") if LANG == "fr" else s


# ---------------------------------------------------------------- labels (EN, FR)
DISCH = {1: ("Home", "Domicile"), 6: ("Home with home care services", "Domicile avec soins à domicile"),
         3: ("Skilled nursing facility", "Établissement de soins infirmiers"), 22: ("Rehabilitation facility", "Centre de réadaptation"),
         2: ("Another short-term hospital", "Autre hôpital de soins de courte durée"), 4: ("Intermediate care facility", "Établissement de soins intermédiaires"),
         5: ("Other inpatient care", "Autre établissement de soins hospitaliers"), 23: ("Long-term care hospital", "Hôpital de soins de longue durée"),
         28: ("Psychiatric hospital", "Hôpital psychiatrique"), 7: ("Left against medical advice", "Départ contre avis médical"),
         8: ("Home under home IV provider", "Domicile, avec service de perfusion intraveineuse"), 18: ("Not recorded", "Non documenté"), 25: ("Not mapped", "Non classé")}
EXCLUDED = "excluded"
EXCLUDED_LABEL = ("Died or hospice care", "Décès ou soins palliatifs")
ADM_TYPE = {1: ("Emergency", "Urgence immédiate"), 2: ("Urgent", "Urgent"), 3: ("Elective", "Non urgente (programmée)"), 4: ("Newborn", "Nouveau-né"),
            5: ("Not available", "Non disponible"), 6: ("Not recorded", "Non documenté"), 7: ("Trauma centre", "Centre de traumatologie"), 8: ("Not mapped", "Non classé")}
ADM_SRC = {1: ("Physician referral", "Orientation par un médecin"), 2: ("Clinic referral", "Orientation par une clinique"), 3: ("HMO referral", "Orientation par un HMO"),
           4: ("Transfer from a hospital", "Transfert d’un hôpital"), 5: ("Transfer from a nursing facility", "Transfert d’un établissement de soins"),
           6: ("Transfer from another facility", "Transfert d’un autre établissement"), 7: ("Emergency room", "Urgence"),
           9: ("Not available", "Non disponible"), 17: ("Not recorded", "Non documenté"), 20: ("Not mapped", "Non classé")}
DIAG = {"Circulatory": ("Heart and circulation", "Cœur et circulation"), "Respiratory": ("Lungs and breathing", "Poumons et respiration"),
        "Diabetes": ("Diabetes", "Diabète"), "Digestive": ("Digestive system", "Système digestif"), "Genitourinary": ("Kidney and urinary", "Reins et voies urinaires"),
        "Injury": ("Injury or poisoning", "Blessure ou intoxication"), "Musculoskeletal": ("Bones, joints and muscles", "Os, articulations et muscles"),
        "Neoplasms": ("Cancer or tumour", "Cancer ou tumeur"), "Other": ("Other", "Autre"), "Missing": ("Not recorded", "Non documenté")}
DRUG = {"No": ("Not given", "Non administrée"), "Steady": ("Given, dose unchanged", "Administrée, dose inchangée"),
        "Up": ("Dose increased", "Dose augmentée"), "Down": ("Dose decreased", "Dose diminuée")}
LAB = {"None": ("Not measured", "Non mesuré"), "Norm": ("Normal", "Normal"), ">7": (">7%", ">7\u00a0%"), ">8": (">8%", ">8\u00a0%"),
       ">200": (">200 mg/dL", ">200 mg/dL"), ">300": (">300 mg/dL", ">300 mg/dL")}
YESNO = {"Yes": ("Yes", "Oui"), "No": ("No", "Non"), "Ch": ("Yes", "Oui")}
FEAT = {"number_inpatient": ("Hospital stays in the past year", "Hospitalisations dans la dernière année"),
        "number_emergency": ("Emergency visits in the past year", "Visites à l’urgence dans la dernière année"),
        "number_outpatient": ("Outpatient visits in the past year", "Consultations externes dans la dernière année"),
        "total_prior_visits": ("All visits in the past year", "Toutes les visites dans la dernière année"),
        "discharge_disposition_id": ("Going to", "Destination"), "admission_type_id": ("Admission type", "Type d’admission"),
        "admission_source_id": ("Admitted from", "Provenance"), "time_in_hospital": ("Days in hospital", "Jours d’hospitalisation"),
        "number_diagnoses": ("Number of diagnoses", "Nombre de diagnostics"), "num_medications": ("Medications given", "Médicaments administrés"),
        "num_lab_procedures": ("Lab tests", "Analyses de laboratoire"), "num_procedures": ("Other procedures", "Autres interventions"),
        "age": ("Age group", "Groupe d’âge"), "medical_specialty": ("Admitting service", "Service d’admission"), "A1Cresult": ("HbA1c", "HbA1c"),
        "max_glu_serum": ("Blood glucose", "Glycémie"), "insulin": ("Insulin", "Insuline"), "metformin": ("Metformin", "Metformine"),
        "change": ("Diabetes medication changed", "Médicament antidiabétique modifié"), "diabetesMed": ("On diabetes medication", "Prend un antidiabétique"),
        "diag_1_group": ("Main reason for stay", "Raison principale"), "diag_2_group": ("Second diagnosis", "Deuxième diagnostic"),
        "diag_3_group": ("Third diagnosis", "Troisième diagnostic"), "num_med_changes": ("Number of medication changes", "Nombre de changements de médicaments"),
        "a1c_measured_and_changed": ("HbA1c measured and medication changed", "HbA1c mesurée et médicament modifié")}
PT_REASON = {"number_inpatient", "number_emergency", "total_prior_visits", "discharge_disposition_id", "time_in_hospital",
             "number_diagnoses", "diag_1_group", "insulin", "age"}


def code_of(v):
    return int(str(v).rsplit("_", 1)[1])


def coded(col, labels):
    return {f"{col.rsplit('_id', 1)[0]}_{n}": labels.get(n, (f"Code {n}", f"Code {n}"))
            for n in sorted((code_of(v) for v in cfg["choices"][col]), key=lambda n: (n not in labels, list(labels).index(n) if n in labels else n))}


DISCH_OPTS = coded("discharge_disposition_id", DISCH)
ADM_TYPE_OPTS = coded("admission_type_id", ADM_TYPE)
ADM_SRC_OPTS = coded("admission_source_id", ADM_SRC)
assert set(DISCH_OPTS) == set(cfg["choices"]["discharge_disposition_id"])


# Admitting service: dataset codes shown as readable names
SPECIALTY = {
    "Unknown": ("Not recorded", "Non précisé"),
    "InternalMedicine": ("Internal medicine", "Médecine interne"),
    "Emergency/Trauma": ("Emergency / trauma", "Urgence / traumatologie"),
    "Family/GeneralPractice": ("Family / general practice", "Médecine familiale / générale"),
    "Cardiology": ("Cardiology", "Cardiologie"),
    "Surgery-General": ("General surgery", "Chirurgie générale"),
    "Nephrology": ("Nephrology", "Néphrologie"),
    "Orthopedics": ("Orthopedics", "Orthopédie"),
    "Orthopedics-Reconstructive": ("Reconstructive orthopedics", "Orthopédie reconstructive"),
    "Radiologist": ("Radiology", "Radiologie"),
    "Pulmonology": ("Pulmonology", "Pneumologie"),
    "Psychiatry": ("Psychiatry", "Psychiatrie"),
    "Urology": ("Urology", "Urologie"),
    "Surgery-Cardiovascular/Thoracic": ("Cardiovascular / thoracic surgery", "Chirurgie cardiovasculaire / thoracique"),
    "ObstetricsandGynecology": ("Obstetrics and gynecology", "Obstétrique et gynécologie"),
    "Gastroenterology": ("Gastroenterology", "Gastroentérologie"),
    "Surgery-Vascular": ("Vascular surgery", "Chirurgie vasculaire"),
    "Surgery-Neuro": ("Neurosurgery", "Neurochirurgie"),
    "PhysicalMedicineandRehabilitation": ("Physical medicine and rehabilitation", "Médecine physique et réadaptation"),
    "Oncology": ("Oncology", "Oncologie"),
    "Pediatrics": ("Pediatrics", "Pédiatrie"),
    "Hematology/Oncology": ("Hematology / oncology", "Hématologie / oncologie"),
    "Neurology": ("Neurology", "Neurologie"),
    "Pediatrics-Endocrinology": ("Pediatric endocrinology", "Endocrinologie pédiatrique"),
    "Otolaryngology": ("Otolaryngology (ENT)", "Oto-rhino-laryngologie (ORL)"),
}
assert set(cfg["choices"]["medical_specialty"]) <= set(SPECIALTY)


def show_value(f, v):
    if f == "medical_specialty":
        return L(SPECIALTY.get(v, (v, v)))
    if f == "discharge_disposition_id":
        return L(DISCH_OPTS.get(v, (v, v)))
    if f == "admission_type_id":
        return L(ADM_TYPE_OPTS.get(v, (v, v)))
    if f == "admission_source_id":
        return L(ADM_SRC_OPTS.get(v, (v, v)))
    if f.startswith("diag_"):
        return L(DIAG.get(v, (v, v)))
    if f in ("insulin", "metformin"):
        return L(DRUG.get(v, (v, v)))
    if f in ("A1Cresult", "max_glu_serum"):
        return L(LAB.get(v, (v, v)))
    if f in ("change", "diabetesMed"):
        return L(YESNO.get(v, (v, v)))
    if f == "age":
        return v.strip("[)").replace("-", "–")
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


# ---------------------------------------------------------------- scoring
def complete_row(inp):
    """Model row from the visible inputs; sex / race / payer are filled later by marginalisation."""
    row = dict(cfg["defaults"])
    row.update(inp)
    for c in cfg["med_columns"]:
        if c not in ("insulin", "metformin"):
            row[c] = "No"                                          # unlisted drugs: "No" (over 99% of training rows)
    row["total_prior_visits"] = row["number_inpatient"] + row["number_emergency"] + row["number_outpatient"]
    row["num_med_changes"] = sum(row[c] in ("Up", "Down") for c in cfg["med_columns"])
    row["a1c_measured_and_changed"] = int(row["A1Cresult"] != "None" and row["change"] == "Ch")
    return row


def score(rows):
    """Calibrated risk and SHAP for each row, averaged over the training-set mix of sex, race and payer."""
    k = len(HID)
    X = pd.DataFrame(rows).loc[np.repeat(np.arange(len(rows)), k)].reset_index(drop=True)
    for c in HIDDEN:
        X[c] = np.tile(HID[c].to_numpy(), len(rows))
    X = X[cfg["features"]]
    pool = Pool(X, cat_features=cfg["categorical"])
    raw = np.clip(model.predict_proba(pool)[:, 1], 1e-6, 1 - 1e-6)
    p = 1 / (1 + np.exp(-(cfg["calibration"]["coef"] * np.log(raw / (1 - raw)) + cfg["calibration"]["intercept"])))
    w = np.tile(HID["weight"].to_numpy(), len(rows))
    p = (p * w).reshape(len(rows), k).sum(1)
    sv = model.get_feature_importance(pool, type="ShapValues")[:, :-1] * w[:, None]
    sv = sv.reshape(len(rows), k, -1).sum(1)
    shap = pd.DataFrame(sv, columns=cfg["features"]).drop(columns=list(HIDDEN))
    return p, shap


def band_of(p):
    c = cfg["band_cutoffs"]
    return "low" if p < c["low"] else ("moderate" if p < c["high"] else "high")



# ---------------------------------------------------------------- state
INIT = dict(k_nin=0, k_ned=0, k_disch="discharge_disposition_1", k_tih=4, k_ndx=8, k_d1="Circulatory", k_age="[70-80)",
            k_insulin="No", k_nout=0, k_adm_type="admission_type_1", k_adm_src="admission_source_7", k_nmed=15, k_nlab=44,
            k_nproc=1, k_a1c="None", k_glu="None", k_metformin="No", k_changed="No", k_on_dm="Yes",
            k_d2=cfg["defaults"]["diag_2_group"], k_d3=cfg["defaults"]["diag_3_group"], k_specialty=cfg["defaults"]["medical_specialty"])
PRESETS = {
    "example_low": dict(k_nin=0, k_ned=0, k_disch="discharge_disposition_1", k_tih=2, k_ndx=5, k_d1="Other", k_age="[50-60)",
                        k_insulin="No", k_nout=0, k_adm_type="admission_type_3", k_adm_src="admission_source_1", k_nmed=8, k_nlab=30,
                        k_nproc=0, k_a1c="None", k_glu="None", k_metformin="Steady", k_changed="No", k_on_dm="Yes"),
    "example_high": dict(k_nin=3, k_ned=2, k_disch="discharge_disposition_3", k_tih=9, k_ndx=9, k_d1="Circulatory", k_age="[70-80)",
                         k_insulin="Up", k_nout=1, k_adm_type="admission_type_1", k_adm_src="admission_source_7", k_nmed=24, k_nlab=60,
                         k_nproc=2, k_a1c=">8", k_glu="None", k_metformin="No", k_changed="Ch", k_on_dm="Yes"),
}
for _k, _v in INIT.items():
    st.session_state.setdefault(_k, _v)
st.session_state.setdefault("how_step", 0)

# One silent rerun on a session's first run, so the browser's first render already carries the
# intended widget values (same fix as archive/v1/app.py, see its comment and archive/v1/test_app.py).
if not st.session_state.get("_booted"):
    st.session_state["_booted"] = True
    st.rerun()


def load_preset(name):
    st.session_state.update(PRESETS[name])
    st.session_state.pop("last", None)


# Drop-down boxes whose choices are translated. The browser keeps showing the text of the choice that was
# selected before a language switch, so the switch re-sets each one; Streamlit then sends the selection
# again and the box redraws it in the new language.
TRANSLATED_SELECTS = ("k_disch", "k_d1", "k_insulin", "k_adm_type", "k_adm_src", "k_a1c", "k_glu",
                      "k_metformin", "k_changed", "k_on_dm", "k_d2", "k_d3", "k_specialty")


def refresh_selects():
    for k in TRANSLATED_SELECTS:
        if k in st.session_state:
            st.session_state[k] = st.session_state[k]


# ---------------------------------------------------------------- layout: phone / tablet friendly
# Visual direction: the ward. Cool ward white, chart ink and signage teal; one typeface for everything,
# Atkinson Hyperlegible (designed for low-vision readers). The one bold element is the result, shown as a
# patient wristband in the risk-group colour. The font is self-hosted from 7_interface/fonts (SIL Open Font
# License), so the deployed app never calls a font CDN.
@st.cache_resource
def font_css():
    import base64
    out = []
    for fam, file, weight in (("Atkinson Hyperlegible", "AtkinsonHyperlegible-400.woff2", "400"),
                              ("Atkinson Hyperlegible", "AtkinsonHyperlegible-700.woff2", "700")):
        f = HERE / "fonts" / file
        if f.exists():
            b64 = base64.b64encode(f.read_bytes()).decode()
            out.append(f"@font-face{{font-family:'{fam}';font-weight:{weight};font-display:swap;"
                       f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}")
    return "\n".join(out)


INK, TEAL, PAPER, RULE, MUTED = "#1a2a2e", "#0f6b66", "#f2f5f4", "#d3dcda", "#47585b"
BAND_COLOR = {"low": "#3a7b52", "moderate": "#a8700f", "high": "#b0372b"}
BAND_TINT = {"low": "#e3efe7", "moderate": "#f5ead6", "high": "#f6e0dc"}

st.markdown(f"""<style>
{font_css()}
:root {{ --ink:{INK}; --teal:{TEAL}; --paper:{PAPER}; --rule:{RULE}; --muted:{MUTED}; }}
[data-testid="stCaptionContainer"] {{ opacity: 1; }}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p {{ color: var(--muted); }}
.stApp {{ background: var(--paper); color: var(--ink); }}
[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{ max-width: 1180px; padding-top: 2.2rem; }}
.stTabs [data-testid="stMarkdownContainer"] p, .stTabs [data-testid="stMarkdownContainer"] li {{ max-width: 76ch; }}
[data-testid="stFileUploaderDropzone"] {{ background: #fff; border: 1.5px dashed var(--rule); }}
.stApp p, .stApp li, .stApp label, .stApp input, .stApp button, .stApp textarea, .stApp td, .stApp th,
.stApp [data-baseweb="select"] div, .stApp [data-testid="stMarkdownContainer"] {{
  font-family: 'Atkinson Hyperlegible', system-ui, sans-serif; }}
.stApp h1, .stApp h2, .stApp h3 {{ font-family: 'Atkinson Hyperlegible', system-ui, sans-serif; letter-spacing: -.01em; color: var(--ink); }}
.stApp h1, .stApp h2, .stApp h3 {{ font-weight: 700; letter-spacing: -.015em; }}
.stApp h3 {{ font-size: 1.3rem; }}
/* masthead */
.masthead h1 {{ font-size: clamp(1.9rem, 4.4vw, 2.9rem); line-height: 1.08; margin: 0 0 .3rem; padding: 0; font-weight: 700; letter-spacing: -.02em; }}
[data-testid="stHorizontalBlock"]:has(.masthead) {{ margin-bottom: 1rem; }}
.masthead .sub {{ font-size: 1.08rem; color: var(--muted); max-width: 60ch; }}
/* language toggle as pills */
[data-testid="stRadioGroup"] {{ gap: .35rem; flex-wrap: wrap; }}
.st-key-lang [data-testid="stRadioGroup"] {{ justify-content: flex-end; }}
.st-key-wl_share [data-testid="stRadioOption"] {{ min-width: 3.6rem; justify-content: center; }}
[data-testid="stRadioOption"] {{ border: 1.5px solid var(--ink); border-radius: 999px; padding: .3rem .9rem; margin: 0; background: #fff; cursor: pointer; }}
[data-testid="stRadioOption"][data-selected="true"] {{ background: var(--ink); }}
[data-testid="stRadioOption"][data-selected="true"] p {{ color: #fff; }}
[data-testid="stRadioOption"] > div > div:first-child {{ display: none; }}
/* disclaimer: calm printed notice, not a yellow box */
[data-testid="stAlertContainer"]:not(:has([data-testid="stAlertContentError"])) {{ background: #fff; border: 1px solid var(--rule); border-radius: 6px; }}
[data-testid="stAlertContainer"]:not(:has([data-testid="stAlertContentError"])) p, [data-testid="stAlertContainer"]:not(:has([data-testid="stAlertContentError"])) [data-testid="stAlertDynamicIcon"] {{ color: var(--ink); }}
/* accents: replace the default red primary colour */
.react-aria-SelectionIndicator {{ background: var(--teal) !important; }}
[data-testid="stCheckbox"] label > span:first-child, [data-testid="stCheckbox"] [data-checked="true"] {{ border-color: var(--teal) !important; }}
[data-testid="stCheckbox"] input:checked + span, [data-testid="stCheckbox"] label:has(input:checked) > span:first-child {{ background-color: var(--teal) !important; }}
[data-testid="stSlider"] [role="slider"] {{ background: var(--teal) !important; box-shadow: none; }}
[data-testid="stSlider"] [data-testid="stSliderThumbValue"] {{ color: var(--teal) !important; }}
[data-testid="stSlider"] div[data-baseweb="slider"] > div > div > div:first-child {{ background: var(--teal) !important; }}
/* tabs as a section nav */
.stTabs [role="tablist"] {{ gap: 1.6rem; border-bottom: 1px solid var(--rule); }}
.stTabs [role="tab"] p {{ font-size: 1.08rem; font-weight: 700; color: var(--muted); }}
.stTabs [aria-selected="true"] p {{ color: var(--teal); }}
.stTabs [data-baseweb="tab-highlight"] {{ background: var(--teal); height: 3px; }}
/* form as a card */
[data-testid="stForm"] {{ background: #fff; border: 1px solid var(--rule); border-radius: 10px; padding: 1.2rem 1.3rem; }}
.stButton button, .stDownloadButton button, .stFormSubmitButton button {{ min-height: 3rem; font-size: 1.02rem; border-radius: 8px; }}
.stFormSubmitButton button[kind="primaryFormSubmit"], .stButton button[kind="primary"] {{ background: var(--teal); border-color: var(--teal); }}
.stButton button[kind="secondary"], .stDownloadButton button {{ border: 1.5px solid var(--ink); background: transparent; color: var(--ink); }}
div[data-baseweb="select"] > div, .stNumberInput input {{ min-height: 2.8rem; }}
[data-testid="stExpander"] details {{ border-radius: 8px; border-color: var(--rule); background: #fbfaf7; }}
/* result: the wristband */
.band {{ display:flex; align-items:center; gap: 1rem; background: var(--tint); border: 2px solid var(--band); border-radius: 999px;
  padding: .55rem 1.6rem .55rem .55rem; }}
.band .clasp {{ flex: none; width: 2.6rem; height: 2.6rem; border-radius: 50%; background: #fff; border: 2px solid var(--band);
  box-shadow: inset 0 0 0 6px var(--tint); }}
.band .num {{ font-size: clamp(2.4rem, 6vw, 3.4rem); font-weight:700; line-height:1; color: var(--ink); }}
.band .tag {{ color: var(--band); font-weight:700; font-size: 1.15rem; line-height:1.2; }}
.band .lbl {{ color:var(--muted); font-size:.92rem; }}
.meter {{ position:relative; height: 10px; border-radius: 999px; margin: 1.3rem .4rem 2.2rem; overflow: visible;
  background: linear-gradient(90deg, {BAND_TINT['low']} 0 var(--lo), {BAND_TINT['moderate']} var(--lo) var(--hi), {BAND_TINT['high']} var(--hi) 100%); }}
.meter .pin {{ position:absolute; top:-6px; width: 6px; height: 26px; border-radius: 3px; background: var(--ink); transform: translateX(-3px); }}
.meter .avg {{ position:absolute; top: 16px; font-size:.75rem; color:#5d6a6c; transform: translateX(-50%); white-space:nowrap; }}
.meter .avg::before {{ content:""; position:absolute; left:50%; top:-18px; height: 16px; border-left: 2px dotted #5d6a6c; }}
.scale {{ font-size:.82rem; color:#5d6a6c; margin: 0 .4rem .8rem; }}
.reason {{ display:flex; gap:.7rem; align-items:baseline; padding:.55rem 0; border-bottom: 1px dashed var(--rule); }}
.reason .arrow {{ font-weight:700; width: 1.4rem; text-align:center; border-radius: 4px; }}
.reason .up {{ color: {BAND_COLOR['high']}; background: {BAND_TINT['high']}; }}
.reason .down {{ color: {BAND_COLOR['low']}; background: {BAND_TINT['low']}; }}
.reason .eff {{ margin-left:auto; color:#5d6a6c; font-size:.88rem; white-space:nowrap; }}
.stamp {{ display:block; color: var(--teal); font-size:.88rem; font-weight:400; margin-top:.1rem; }}
.section-title {{ font-size:1.2rem; font-weight:700; margin: 1.4rem 0 .3rem; }}
/* patient view */
.icons svg {{ max-width: 100%; height: auto; }}
.st-key-helps {{ max-width: 46rem; }}
.st-key-helps p {{ display: flex; gap: .7rem; align-items: flex-start; font-size: 1.12rem; line-height: 1.45; }}
.st-key-helps p > span[role="img"] {{ flex: none; font-size: 1.35rem; line-height: 1.1; color: var(--teal); }}
.big-sentence {{ font-size: 1.4rem; line-height:1.4; max-width: 34ch; }}
/* stepper */
.dots {{ display:flex; gap:.4rem; margin:.2rem 0 1rem; }}
.dots span {{ flex:1; height:5px; border-radius:3px; background: var(--rule); }}
.dots span.on {{ background: var(--teal); }}
@media (max-width: 640px) {{
  .block-container {{ padding-left: 1rem; padding-right: 1rem; padding-top: 1.2rem; }}
  .stTabs [role="tablist"] {{ gap: .9rem; }}
  .stTabs [role="tab"] p {{ font-size: 1rem; }}
  .big-sentence {{ font-size: 1.2rem; }}
  .reason {{ flex-wrap: wrap; }}
  .reason .eff {{ margin-left: 2.1rem; flex-basis: 100%; }}
  .band {{ padding-right: 1rem; gap: .7rem; }}
  .band .clasp {{ width: 2rem; height: 2rem; }}
}}
@media (pointer: coarse) {{
  [data-testid="stRadioOption"] {{ min-height: 2.75rem; display: flex; align-items: center; }}
  [data-testid="stCheckbox"] label {{ min-height: 2.75rem; align-items: center; }}
}}
</style>""", unsafe_allow_html=True)

top_l, top_r = st.columns([5, 2], vertical_alignment="bottom")
with top_r:
    st.radio(T("lang_label"), ["en", "fr"], format_func=lambda v: {"en": "English", "fr": "Français"}[v],
             horizontal=True, key="lang", label_visibility="collapsed", on_change=refresh_selects)
with top_l:
    st.markdown(f"""<div class="masthead">
<h1>{T('app_title')}</h1><div class="sub">{T('subtitle')}</div></div>""", unsafe_allow_html=True)
st.warning(T("banner"), icon=":material/info:")

tab_check, tab_patient, tab_list, tab_how = st.tabs([T("tab_check"), T("tab_patient"), T("tab_worklist"), T("tab_how")])


def reasons(shap_row, row, n=3, positive_only=False):
    s = shap_row.sort_values(key=np.abs, ascending=False)
    if positive_only:
        s = s[s > 0]
    return [(f, row[f], float(e)) for f, e in s.head(n).items()]


# ================================================================ 1. quick risk check
with tab_check:
    st.caption(T("check_intro"))
    b1, b2 = st.columns(2)
    b1.button(T("example_low"), on_click=load_preset, args=("example_low",), width="stretch")
    b2.button(T("example_high"), on_click=load_preset, args=("example_high",), width="stretch")
    st.caption(T("examples_caption"))

    form_col, res_col = st.columns([1, 1], gap="large")
    with form_col:
        with st.form("inputs"):
            st.subheader(T("key_details"))
            nin = st.number_input(T("f_nin"), 0, 21, key="k_nin")
            ned = st.number_input(T("f_ned"), 0, 76, key="k_ned")
            disch = st.selectbox(T("f_disch"), list(DISCH_OPTS) + [EXCLUDED],
                                 format_func=lambda v: L(EXCLUDED_LABEL) if v == EXCLUDED else L(DISCH_OPTS[v]), key="k_disch")
            tih = st.number_input(T("f_tih"), 1, 14, key="k_tih")
            ndx = st.number_input(T("f_ndx"), 1, 16, key="k_ndx")
            d1 = st.selectbox(T("f_d1"), [g for g in DIAG if g in cfg["choices"]["diag_1_group"]], format_func=lambda v: L(DIAG[v]), key="k_d1")
            age = st.selectbox(T("f_age"), cfg["choices"]["age"], format_func=lambda v: show_value("age", v), key="k_age")
            insulin = st.selectbox(T("f_insulin"), ["No", "Steady", "Up", "Down"], format_func=lambda v: L(DRUG[v]), key="k_insulin")
            with st.expander(T("more_details")):
                nout = st.number_input(T("f_nout"), 0, 40, key="k_nout")
                adm_type = st.selectbox(T("f_adm_type"), list(ADM_TYPE_OPTS), format_func=lambda v: L(ADM_TYPE_OPTS[v]), key="k_adm_type")
                adm_src = st.selectbox(T("f_adm_src"), list(ADM_SRC_OPTS), format_func=lambda v: L(ADM_SRC_OPTS[v]), key="k_adm_src")
                nmed = st.number_input(T("f_nmed"), 1, 81, key="k_nmed")
                nlab = st.number_input(T("f_nlab"), 1, 132, key="k_nlab")
                nproc = st.number_input(T("f_nproc"), 0, 6, key="k_nproc")
                a1c = st.selectbox(T("f_a1c"), ["None", "Norm", ">7", ">8"], format_func=lambda v: L(LAB[v]), key="k_a1c")
                glu = st.selectbox(T("f_glu"), ["None", "Norm", ">200", ">300"], format_func=lambda v: L(LAB[v]), key="k_glu")
                metformin = st.selectbox(T("f_metformin"), ["No", "Steady", "Up", "Down"], format_func=lambda v: L(DRUG[v]), key="k_metformin")
                changed = st.selectbox(T("f_changed"), ["No", "Ch"], format_func=lambda v: L(YESNO[v]), key="k_changed")
                on_dm = st.selectbox(T("f_on_dm"), ["Yes", "No"], format_func=lambda v: L(YESNO[v]), key="k_on_dm")
                dg = [g for g in DIAG if g in cfg["choices"]["diag_2_group"]]
                d2 = st.selectbox(T("f_d2"), dg, format_func=lambda v: L(DIAG[v]), key="k_d2")
                d3 = st.selectbox(T("f_d3"), dg, format_func=lambda v: L(DIAG[v]), key="k_d3")
                specialty = st.selectbox(T("f_specialty"), cfg["choices"]["medical_specialty"],
                                         format_func=lambda v: L(SPECIALTY.get(v, (v, v))), key="k_specialty")
            st.caption(":material/lock: " + T("hidden_note"))
            go = st.form_submit_button(T("estimate"), type="primary", width="stretch")

    if go:
        st.session_state.pop("last", None)
        if disch == EXCLUDED:
            st.session_state["last"] = {"excluded": True}
        else:
            try:
                row = complete_row(dict(
                    number_inpatient=nin, number_emergency=ned, number_outpatient=nout, discharge_disposition_id=disch,
                    time_in_hospital=tih, number_diagnoses=ndx, diag_1_group=d1, diag_2_group=d2, diag_3_group=d3, age=age,
                    insulin=insulin, metformin=metformin, admission_type_id=adm_type, admission_source_id=adm_src,
                    num_medications=nmed, num_lab_procedures=nlab, num_procedures=nproc, A1Cresult=a1c, max_glu_serum=glu,
                    change=changed, diabetesMed=on_dm, medical_specialty=specialty))
                p, shap = score([row])
                st.session_state["last"] = dict(p=float(p[0]), row=row, shap=shap.iloc[0].to_dict())
            except Exception as e:                                  # never crash on odd input
                st.session_state["last"] = {"error": type(e).__name__}

    with res_col:
        last = st.session_state.get("last")
        if last and last.get("excluded"):
            st.info(T("excluded_dispo"))
        elif last and last.get("error"):
            st.error(T("error") + f" ({last['error']})")
        elif last:
            p, row, shap = last["p"], last["row"], pd.Series(last["shap"])
            band = band_of(p)
            obs = V2["bands"][band]["observed_rate"]
            pc_unit = "%" if LANG == "en" else "\u00a0%"
            lo, hi = cfg["band_cutoffs"]["low"], cfg["band_cutoffs"]["high"]
            scale_max = 0.40
            pos = lambda x: f"{min(x, scale_max) / scale_max * 100:.1f}%"
            st.markdown(f"""<div class="band" style="--band:{BAND_COLOR[band]};--tint:{BAND_TINT[band]}" role="img"
 aria-label="{T('band_line')}: {T('band_' + band)}, {pct(p, 1)}{pc_unit}"><span class="clasp"></span>
<span class="num">{pct(p, 1)}{pc_unit}</span><span><span class="tag">{T('band_' + band)}</span><br>
<span class="lbl">{T('risk_label')}</span></span></div>
<div class="meter" style="--lo:{pos(lo)};--hi:{pos(hi)}"><div class="pin" style="left:{pos(p)}"></div>
<div class="avg" style="left:{pos(M['prevalence'])}">{T('meter_avg')} {pct(M['prevalence'], 0)}{pc_unit}</div></div>
<div class="scale">{T('band_scale', lo=pct(lo, 0) + pc_unit, hi=pct(hi, 0) + pc_unit)}</div>""", unsafe_allow_html=True)
            st.markdown(T("band_observed", n=round(obs * 100), avg=round(M["prevalence"] * 100)))
            st.markdown(T("limits_line"))

            st.markdown(f'<div class="section-title">{T("top_reasons")}</div>', unsafe_allow_html=True)
            rs = "".join(f"""<div class="reason"><span class="arrow {'up' if e > 0 else 'down'}">{'↑' if e > 0 else '↓'}</span>
<span>{L(FEAT.get(f, (f, f)))}{colon()} <b>{show_value(f, v)}</b></span><span class="eff">{T('raises') if e > 0 else T('lowers')}</span></div>"""
                         for f, v, e in reasons(shap, row))
            st.markdown(rs, unsafe_allow_html=True)
            with st.expander(T("full_explanation")):
                top = shap.sort_values(key=np.abs, ascending=False).head(8)
                df = pd.DataFrame({"label": [f"{L(FEAT.get(f, (f, f)))}: {show_value(f, row[f])}" for f in top.index], "effect": top.values})
                st.altair_chart(alt.Chart(df).mark_bar().encode(
                    x=alt.X("effect:Q", title="SHAP (log-odds)"), y=alt.Y("label:N", sort=None, title=None, axis=alt.Axis(labelLimit=320)),
                    color=alt.condition(alt.datum.effect > 0, alt.value(BAND_COLOR["high"]), alt.value(TEAL))), width="stretch")
                st.caption(T("shap_caption"))

            st.markdown(f'<div class="section-title">{T("next_steps")}</div>', unsafe_allow_html=True)
            acts = {"low": ["act_low_1", "act_low_2", "act_low_3"], "moderate": ["act_mod_1", "act_mod_2", "act_mod_3", "act_mod_4"],
                    "high": ["act_high_1", "act_high_2", "act_high_3", "act_high_4", "act_high_5"]}[band]
            for a in acts:
                st.checkbox(T(a), key=f"act_{a}")
            st.caption(":material/edit_note: " + T("next_steps_note"))


# ================================================================ 2. patient & family
def icon_array(n_colored, color):
    person = ('<g transform="translate({x},{y})"><circle cx="9" cy="5" r="4.2" fill="{c}"/>'
              '<path d="M2 22 Q2 11 9 11 Q16 11 16 22 Z" fill="{c}"/></g>')
    cells = [person.format(x=(i % 10) * 22, y=(i // 10) * 26, c=color if i < n_colored else "#c7d2d0") for i in range(100)]
    return f'<div class="icons"><svg viewBox="0 0 220 260" width="330" role="img" aria-label="{n_colored}/100">{"".join(cells)}</svg></div>'


with tab_patient:
    st.caption(T("patient_intro"))
    last = st.session_state.get("last")
    if not last or "p" not in last:
        st.info(T("patient_none") if not (last and last.get("excluded")) else T("excluded_dispo"))
    else:
        p, row, shap = last["p"], last["row"], pd.Series(last["shap"])
        band = band_of(p)
        n = max(1, round(p * 100))
        st.subheader(T("patient_headline"))
        c1, c2 = st.columns([1, 1])
        with c1:
            st.markdown(icon_array(n, BAND_COLOR[band]), unsafe_allow_html=True)
        with c2:
            import re
            sentence = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", T("patient_icons", n=n, m=100 - n))
            st.markdown(f'<div class="big-sentence">{sentence}</div>', unsafe_allow_html=True)
            st.info(T("patient_not_prediction"))
            why = [f for f, _, _ in reasons(shap, row, n=6, positive_only=True)]
            keys = list(dict.fromkeys(f if f in PT_REASON else "other" for f in why))[:3]
            if keys:
                st.markdown(f'<div class="section-title">{T("patient_why")}</div>', unsafe_allow_html=True)
                for k in keys:
                    st.markdown(f"- {T('pt_reason_' + k)}")
        st.markdown(f'<div class="section-title">{T("patient_helps")}</div>', unsafe_allow_html=True)
        with st.container(key="helps"):
            for i, ico in zip(range(1, 6), ["event", "medication", "bloodtype", "call", "family_restroom"]):
                st.markdown(f":material/{ico}: {T(f'help_{i}')}")
        st.caption(T("print_hint"))


# ================================================================ 3. worklist
TEMPLATE_COLS = ["patient_id", "number_inpatient", "number_emergency", "discharge_disposition_id", "time_in_hospital",
                 "number_diagnoses", "diag_1_group", "age", "insulin"]
OPTIONAL_COLS = {"number_outpatient": 0, "num_medications": 15, "num_lab_procedures": 44, "num_procedures": 1, "A1Cresult": "None",
                 "metformin": "No", "change": "No"}
DEAD_OR_HOSPICE = {11, 13, 14, 19, 20, 21}


def parse_worklist(df):
    """Validate each row; return (rows to score with ids, list of problem rows)."""
    good, bad = [], []
    df = df.rename(columns=lambda c: str(c).strip())
    missing = [c for c in TEMPLATE_COLS if c not in df.columns]
    if missing:
        raise ValueError(T("err_missing_cols", cols=", ".join(missing)))
    rng = cfg["ranges"]
    for _, r in df.iterrows():
        pid = str(r["patient_id"])
        try:
            inp = {}
            for c in ("number_inpatient", "number_emergency", "time_in_hospital", "number_diagnoses"):
                v = float(r[c])
                lo, hi = rng[c]
                if not lo <= v <= hi:
                    raise ValueError(L((f"{c}={v:g} outside {lo:g}–{hi:g}", f"{c}={v:g} hors de l’intervalle {lo:g}–{hi:g}")))
                inp[c] = v
            code = int(float(r["discharge_disposition_id"]))
            if code in DEAD_OR_HOSPICE:
                raise ValueError(L(("died / hospice: not scored", "décès ou soins palliatifs\u00a0: non évalué")))
            inp["discharge_disposition_id"] = f"discharge_disposition_{code}"
            if inp["discharge_disposition_id"] not in DISCH_OPTS:
                raise ValueError(L((f"unknown discharge code {code}", f"code de congé inconnu\u00a0: {code}")))
            a = str(r["age"]).strip()
            a = a if a.startswith("[") else f"[{a.replace('–', '-')})"
            if a not in cfg["choices"]["age"]:
                raise ValueError(L((f"age '{r['age']}' (use e.g. 70-80)", f"âge «\u00a0{r['age']}\u00a0» (utilisez p. ex. 70-80)")))
            inp["age"] = a
            if r["diag_1_group"] not in cfg["choices"]["diag_1_group"]:
                raise ValueError(L((f"diag_1_group '{r['diag_1_group']}' not recognised", f"diag_1_group «\u00a0{r['diag_1_group']}\u00a0» non reconnu")))
            inp["diag_1_group"] = r["diag_1_group"]
            if r["insulin"] not in ("No", "Steady", "Up", "Down"):
                raise ValueError(L((f"insulin '{r['insulin']}' not recognised (use No, Steady, Up or Down)", f"insulin «\u00a0{r['insulin']}\u00a0» non reconnu (utilisez No, Steady, Up ou Down)")))
            inp["insulin"] = r["insulin"]
            for c, d in OPTIONAL_COLS.items():
                v = r[c] if c in df.columns and pd.notna(r[c]) and str(r[c]) != "" else d
                inp[c] = float(v) if isinstance(d, int) else str(v)
            good.append((pid, complete_row(inp)))
        except Exception as e:
            bad.append({"patient_id": pid, "problem": str(e)})
    return good, bad


def demo_worklist():
    rng = np.random.default_rng(8)
    n = 30
    return pd.DataFrame({
        "patient_id": [f"DEMO-{i:03d}" for i in range(1, n + 1)],
        "number_inpatient": rng.choice([0, 0, 0, 1, 1, 2, 3, 5], n), "number_emergency": rng.choice([0, 0, 0, 0, 1, 2], n),
        "discharge_disposition_id": rng.choice([1, 1, 1, 6, 6, 3, 22, 2], n), "time_in_hospital": rng.integers(1, 12, n),
        "number_diagnoses": rng.integers(3, 10, n), "diag_1_group": rng.choice(["Circulatory", "Respiratory", "Diabetes", "Digestive", "Other", "Injury"], n),
        "age": rng.choice(["50-60", "60-70", "70-80", "80-90"], n), "insulin": rng.choice(["No", "Steady", "Up", "Down"], n)})


with tab_list:
    st.caption(T("worklist_intro"))
    st.warning(T("worklist_privacy"), icon=":material/lock:")
    tmpl = demo_worklist().head(3).to_csv(index=False)
    c1, c2 = st.columns(2)
    c1.download_button(T("worklist_template"), tmpl, "worklist_template.csv", "text/csv", width="stretch")
    if c2.button(T("worklist_demo"), width="stretch"):
        st.session_state["wl_demo"] = True
    up = st.file_uploader(T("worklist_upload"), type=["csv"])
    src = None
    if up is not None:
        try:
            src = pd.read_csv(io.BytesIO(up.getvalue()), keep_default_na=False)
        except Exception:
            st.error(T("worklist_bad_file"))
    elif st.session_state.get("wl_demo"):
        src = demo_worklist()

    if src is not None:
        try:
            good, bad = parse_worklist(src)
        except ValueError as e:
            st.error(f"{T('worklist_bad_file')} ({e})")
            good, bad = [], []
        st.session_state.setdefault("wl_share", 20)
        PCT_SUFFIX = "%" if LANG == "en" else "\u00a0%"   # no backslash inside the f-string (Python 3.11)
        share = st.radio(T("capacity"), CAP["share_pct"].tolist(), format_func=lambda v: f"{v}{PCT_SUFFIX}",
                         horizontal=True, key="wl_share")
        crow = CAP.set_index("share_pct").loc[share]
        st.markdown(T("capacity_result", sens=round(crow["sensitivity"] * 100), nne=f"{1 / crow['ppv']:.1f}".replace(".", "," if LANG == "fr" else ".")))
        if good:
            ids, rows = zip(*good)
            p, shap = score(list(rows))
            top = [max(((f, e) for f, e in shap.iloc[i].items() if e > 0), key=lambda t: t[1], default=(None, 0))[0] for i in range(len(rows))]
            out = pd.DataFrame({T("col_id"): ids, "p": p,
                                T("col_band"): [T("band_" + band_of(x)) for x in p],
                                T("col_reason"): [f"{L(FEAT[f])}{colon()} {show_value(f, rows[i][f])}" if f else "—" for i, f in enumerate(top)],
                                T("col_flag"): [T("flag_yes") if x >= crow["threshold"] else T("flag_no") for x in p]})
            out = out.sort_values("p", ascending=False).reset_index(drop=True)
            out.insert(0, T("col_rank"), range(1, len(out) + 1))
            out[T("col_risk")] = (out.pop("p") * 100).round(1)
            out = out[[T("col_rank"), T("col_id"), T("col_risk"), T("col_band"), T("col_reason"), T("col_flag")]]
            band_css = {T("band_" + b): f"color:{BAND_COLOR[b]};background-color:{BAND_TINT[b]};font-weight:700" for b in BAND_COLOR}
            styled = out.style.map(lambda v: band_css.get(v, ""), subset=[T("col_band")]).format({T("col_risk"): "{:.1f}%"})
            st.dataframe(styled, hide_index=True, width="stretch")
            st.download_button(T("download_list"), out.to_csv(index=False), "ranked_worklist.csv", "text/csv")
        if bad:
            st.warning(T("worklist_bad_rows", n=len(bad)))
            st.dataframe(pd.DataFrame(bad).rename(columns={"patient_id": T("col_id"), "problem": T("col_problem")}), hide_index=True, width="stretch")


# ================================================================ 4. how this works
def asset(name):
    f = HERE / "assets" / name
    return f if f.exists() else None


def figure(name):
    """The figure in the reader's language: name_fr.png in French (drawn by scripts/32_interface_figures_fr.py)."""
    return (LANG == "fr" and asset(name.replace(".png", "_fr.png"))) or asset(name)


def nice(df):
    """Tables in the reader's language: headers from tcol_* keys; in French, text values from tval:* keys
    (model names, subgroups, notes) and numbers with decimal commas and a narrow space for thousands."""
    df = df.rename(columns=lambda c: T("tcol_" + c))
    if LANG != "fr":
        return df
    for c in df.columns.difference(df.select_dtypes("number").columns):
        df[c] = df[c].map(lambda v: S.get(f"tval:{v}", {}).get("fr", v) if isinstance(v, str) and v else v)
    fr_num = lambda x: "" if pd.isna(x) else f"{x:,}".replace(",", "\u202f").replace(".", ",")
    return df.style.format(fr_num, subset=list(df.select_dtypes("number").columns))


def step_extra(i):
    if i == 2 and asset("model_comparison.csv"):
        st.dataframe(nice(pd.read_csv(asset("model_comparison.csv")).round(3)), hide_index=True, width="stretch")
        if asset("grouped_cv_summary.csv"):
            g = pd.read_csv(asset("grouped_cv_summary.csv"))
            st.dataframe(nice(g[g.scheme.str.startswith("grouped")][["model", "folds", "auroc_mean", "auroc_sd", "auprc_mean"]].round(4)), hide_index=True, width="stretch")
    elif i == 3 and asset("calibration_and_decision_curve.png"):
        st.image(str(figure("calibration_and_decision_curve.png")))
    elif i == 4:
        if asset("threshold_table.csv"):
            t = pd.read_csv(asset("threshold_table.csv"))
            st.dataframe(nice(t[["threshold", "flagged_per_1000", "caught_per_1000", "missed_per_1000", "sensitivity", "ppv", "npv"]].round(3)),
                         hide_index=True, width="stretch")
        if asset("clinical_impact_curve.png"):
            st.image(str(figure("clinical_impact_curve.png")))
    elif i == 5 and asset("subgroup_performance.csv"):
        sg = pd.read_csv(asset("subgroup_performance.csv")).fillna({"note": ""})
        st.dataframe(nice(sg[["attribute", "group", "n", "positives", "auroc", "auroc_lo", "auroc_hi", "sens", "note"]].round(3)), hide_index=True, width="stretch")
    elif i == 7 and asset("temporal_external.csv"):
        st.dataframe(nice(pd.read_csv(asset("temporal_external.csv"))[["analysis", "test_n", "auroc", "auroc_lo", "auroc_hi"]].round(3)),
                     hide_index=True, width="stretch")


def step_move(d):
    st.session_state["how_step"] = int(np.clip(st.session_state["how_step"] + d, 0, 7))


with tab_how:
    st.caption(T("how_intro"))
    i = st.session_state["how_step"]
    st.markdown('<div class="dots">' + "".join(f'<span class="{"on" if k <= i else ""}"></span>' for k in range(8)) + "</div>"
                f'<div style="color:{TEAL};font-weight:700;font-size:.95rem">'
                f'{T("step")} {i + 1} {T("of")} 8</div>', unsafe_allow_html=True)
    st.subheader(T(f"how_{i + 1}_t"))
    st.markdown(T(f"how_{i + 1}_b"))
    step_extra(i)
    n1, n2 = st.columns(2)
    n1.button(T("back"), on_click=step_move, args=(-1,), disabled=i == 0, width="stretch", key="how_back")
    n2.button(T("next"), on_click=step_move, args=(1,), disabled=i == 7, width="stretch", key="how_next")
    st.caption(T("how_links"))

st.divider()
st.caption(T("banner"))
st.caption(T("masthead"))

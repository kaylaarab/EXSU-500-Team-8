"""
Regression tests for the interface (app.py, v3), using Streamlit's headless test harness.

Run from the repo root:
    python -m pytest 7_interface/test_app.py -v
"""
import json
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

HERE = Path(__file__).parent
APP = HERE / "app.py"
S = json.loads((HERE / "i18n/strings.json").read_text(encoding="utf-8"))


def _fresh():
    at = AppTest.from_file(str(APP), default_timeout=90)
    at.run()
    assert not at.exception, f"App raised on initial load: {at.exception}"
    return at


def _click(at, label):
    next(b for b in at.button if b.label == label).click()
    at.run()
    assert not at.exception, at.exception


def _md(at):
    return " ".join(m.value for m in at.markdown if isinstance(m.value, str))


def _estimate(at, lang="en"):
    _click(at, S["estimate"][lang])


def test_every_string_has_both_languages():
    for k, v in S.items():
        if k.startswith("_"):
            continue
        assert v.get("en") and v.get("fr"), f"missing translation for {k}"


def test_loads_and_shows_disclaimer():
    at = _fresh()
    assert "not a medical device" in " ".join(w.value for w in at.warning).lower()


def test_default_patient_scores():
    at = _fresh()
    _estimate(at)
    assert S["risk_label"]["en"] in _md(at)
    assert S["top_reasons"]["en"] in _md(at)


@pytest.mark.parametrize("preset,band", [("example_low", "Low risk"), ("example_high", "High risk")])
def test_examples_land_in_expected_band(preset, band):
    at = _fresh()
    _click(at, S[preset]["en"])
    _estimate(at)
    assert f'<span class="tag">{band}</span>' in _md(at)


def test_hidden_attributes_not_asked_or_shown():
    at = _fresh()
    _click(at, S["example_high"]["en"])
    _estimate(at)
    labels = " ".join(w.label for w in at.selectbox).lower()
    for word in ("sex", "race", "payer", "insurance", "gender"):
        assert word not in labels
    text = _md(at).lower()
    for word in ("payer", "race:", "sex:", "gender"):
        assert word not in text


def test_died_or_hospice_not_scored():
    at = _fresh()
    at.selectbox(key="k_disch").set_value("excluded")
    next(b for b in at.button if b.label == S["estimate"]["en"]).click()
    at.run()
    assert not at.exception
    assert "excluded from training" in " ".join(i.value for i in at.info)
    assert S["risk_label"]["en"] not in _md(at)


def test_french_toggle():
    at = _fresh()
    at.radio(key="lang").set_value("fr").run()
    assert not at.exception
    _estimate(at, "fr")
    assert S["risk_label"]["fr"] in _md(at)
    assert "dispositif médical" in " ".join(w.value for w in at.warning)


def test_patient_view_after_check():
    at = _fresh()
    _click(at, S["example_high"]["en"])
    _estimate(at)
    text = _md(at)
    assert S["patient_headline"]["en"] in " ".join(h.value for h in at.subheader)
    assert "<svg" in text and "100 people" in text


def test_worklist_demo_ranks_and_flags():
    at = _fresh()
    _click(at, S["worklist_demo"]["en"])
    df = at.dataframe[0].value
    assert len(df) == 30
    assert df["Risk"].is_monotonic_decreasing
    n_flag = (df["Follow up?"] == "Yes").sum()
    assert 0 < n_flag < 30


def test_worklist_validation_reports_bad_rows():
    import importlib.util, sys, types
    # exercise parse_worklist directly without the UI
    at = _fresh()
    bad = pd.DataFrame({"patient_id": ["A", "B", "C"], "number_inpatient": [1, 99, 0], "number_emergency": [0, 0, 0],
                        "discharge_disposition_id": [1, 1, 11], "time_in_hospital": [3, 3, 3], "number_diagnoses": [5, 5, 5],
                        "diag_1_group": ["Circulatory", "Circulatory", "Circulatory"], "age": ["70-80", "70-80", "70-80"],
                        "insulin": ["No", "No", "No"]})
    src = APP.read_text()
    ns = {}
    # pull the pure helpers out of the module text (they do not touch the UI)
    start = src.index("TEMPLATE_COLS =")
    end = src.index("def demo_worklist")
    exec(compile("import numpy as np, pandas as pd\n", "x", "exec"), ns)
    cfg = json.loads((HERE / "model/config.json").read_text())
    ns.update(cfg=cfg, DISCH_OPTS={f"discharge_disposition_{int(v.rsplit('_', 1)[1])}": None for v in cfg["choices"]["discharge_disposition_id"]},
              complete_row=lambda inp: inp)
    exec(src[start:end], ns)
    good, problems = ns["parse_worklist"](bad)
    assert [g[0] for g in good] == ["A"]
    assert {p["patient_id"] for p in problems} == {"B", "C"}


def test_how_this_works_stepper():
    at = _fresh()
    assert S["how_1_t"]["en"] in " ".join(s.value for s in at.subheader)
    _click(at, S["next"]["en"])
    assert S["how_2_t"]["en"] in " ".join(s.value for s in at.subheader)


def test_french_dropdowns_are_translated():
    """In French, the selected choices and the lists must be French: no English labels, no raw dataset codes."""
    at = _fresh()
    _click(at, S["example_high"]["en"])
    at.radio[0].set_value("fr").run()
    assert not at.exception, at.exception
    boxes = {s.key: s for s in at.selectbox}
    assert boxes["k_disch"].format_func(boxes["k_disch"].value) == "Établissement de soins infirmiers"
    assert boxes["k_insulin"].format_func(boxes["k_insulin"].value) == "Dose augmentée"
    spec = boxes["k_specialty"]
    labels = [spec.format_func(o) for o in spec.options]
    assert "Médecine interne" in labels and "InternalMedicine" not in labels


def test_french_tables_and_figures_are_translated():
    """Every text value the "How this works" tables show has a French entry, and both figures have a French copy."""
    shown = {"model_comparison.csv": ["model"], "grouped_cv_summary.csv": ["model"],
             "subgroup_performance.csv": ["attribute", "group", "note"], "temporal_external.csv": ["analysis"]}
    for f, cols in shown.items():
        df = pd.read_csv(HERE / "assets" / f)
        for c in cols:
            missing = {v for v in df[c].dropna() if f"tval:{v}" not in S}
            assert not missing, f"{f}/{c} has no French for {missing}"
    for png in ("calibration_and_decision_curve_fr.png", "clinical_impact_curve_fr.png"):
        assert (HERE / "assets" / png).exists(), png


def test_french_subgroup_table():
    at = _fresh()
    at.radio[0].set_value("fr").run()
    for _ in range(5):
        _click(at, S["next"]["fr"])
    df = at.dataframe[0].value
    df = getattr(df, "data", df)                       # a pandas Styler in French
    assert "Femme" in set(df[S["tcol_group"]["fr"]]) and "Female" not in set(df[S["tcol_group"]["fr"]])


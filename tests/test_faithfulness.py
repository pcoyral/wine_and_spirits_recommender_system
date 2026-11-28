import pandas as pd
import pytest

from sensoryrec.faithfulness import agreement, cohen_kappa, rates, read_labels


def test_read_labels_keeps_labelled_rows_and_rejects_other_words(tmp_path):
    path = tmp_path / "sheet.csv"
    pd.DataFrame({"case": [1, 2, 3], "faithful_yes_partly_no": ["Yes ", "", "partly"]}).to_csv(path, index=False)
    assert read_labels(path).to_dict() == {1: "yes", 3: "partly"}
    pd.DataFrame({"case": [1], "faithful_yes_partly_no": ["maybe"]}).to_csv(path, index=False)
    with pytest.raises(ValueError):
        read_labels(path)


def test_rates():
    r = rates(pd.Series(["yes", "yes", "partly", "no"]), "student")
    assert r == {"annotator": "student", "n": 4, "pct_yes": 50.0, "pct_partly": 25.0, "pct_no": 25.0}


def test_kappa_by_hand():
    a = pd.Series(["yes", "yes", "partly", "no"])
    b = pd.Series(["yes", "partly", "partly", "no"])
    # observed 3/4; expected .5*.25 + .25*.5 + .25*.25 = .3125; (.75-.3125)/.6875
    assert cohen_kappa(a, b) == pytest.approx(0.636364, abs=1e-6)
    assert cohen_kappa(a, a) == pytest.approx(1.0)


def test_agreement_on_cases_both_labelled():
    a = pd.Series({1: "yes", 2: "no", 3: "partly"})
    b = pd.Series({1: "yes", 2: "partly"})
    out = agreement(a, b)
    assert out["n"] == 2 and out["pct_exact"] == 50.0


def test_sheet_checks(tmp_path):
    from sensoryrec.faithfulness import sheet_checks
    path = tmp_path / "sheet.csv"
    pd.DataFrame({"source": ["llm", "fallback"], "quotes": [5, 3], "quotes_found_in_notes": [5, 2]}).to_csv(path, index=False)
    out = sheet_checks(path)
    assert out["fallbacks"] == 1 and out["quotes"] == 8 and out["quotes_found"] == 7
    assert out["pct_quotes_found"] == pytest.approx(87.5)

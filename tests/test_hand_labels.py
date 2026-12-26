import pandas as pd
import pytest
from openpyxl import load_workbook

from sensoryrec.hand_labels import PROMPTS, SCORES, build_cases, compare, read_sheet, write_sheet

KEY = pd.DataFrame({"case": [1, 2, 3], "query_id": [7, 8, 9], "model": ["secret_model", "other_model", "secret_model"]})


def cases():
    wines = pd.DataFrame({"variety": ["Merlot", "Malbec"], "country": ["Chile", "Spain"], "price": [10.0, None],
                          "description": ["Soft plum.", "Dark fruit."]}, index=[100, 101])
    items = pd.DataFrame([{"query_id": q, "model": m, "rank": r, "wine_id": w, "relevance": 4}
                          for q, m in zip(KEY["query_id"], KEY["model"]) for r, w in [(2, 101), (1, 100)]])
    sample = pd.DataFrame({"query_id": [7, 8, 9], "query": ["A red", "A cheap red", "A smooth red"]})
    return build_cases(KEY, items, sample, wines)


def fill(path, scores):
    """scores: case -> the three values to type in."""
    book = load_workbook(path)
    ws = book["Score here"]
    for row in range(2, ws.max_row + 1):
        for i, v in enumerate(scores.get(ws.cell(row, 1).value, [])):
            ws.cell(row, 6 + i, v)
    book.save(path)


def test_cases_keep_rank_order_and_say_when_the_price_is_unknown():
    c = cases()
    assert c[c["case"] == 1]["rank"].tolist() == [1, 2]
    assert "$10" in c["what"].iloc[0] and "price unknown" in c["what"].iloc[1]


def test_sheet_is_blind(tmp_path):
    write_sheet(cases(), tmp_path / "s.xlsx")
    text = " ".join(str(v) for ws in load_workbook(tmp_path / "s.xlsx")
                    for row in ws.iter_rows(values_only=True) for v in row)
    assert "secret_model" not in text and "query_id" not in text


def test_read_back_scores_skips_empty_cases_and_reads_na(tmp_path):
    path = tmp_path / "s.xlsx"
    write_sheet(cases(), path)
    assert read_sheet(path).empty
    fill(path, {1: [5, 4, "n/a"], 3: ["2", 1, 3]})
    got = read_sheet(path).set_index("case")
    assert got.index.tolist() == [1, 3]
    assert got.loc[1, "relevance"] == 5 and pd.isna(got.loc[1, "price_fit"]) and got.loc[3, "price_fit"] == 3


@pytest.mark.parametrize("scores", [[5, 4, None], [6, 4, "n/a"], ["n/a", 4, 5], [3.5, 4, 5]])
def test_half_filled_or_invalid_cases_are_reported(tmp_path, scores):
    path = tmp_path / "s.xlsx"
    write_sheet(cases(), path)
    fill(path, {2: scores})
    with pytest.raises(ValueError, match="case 2"):
        read_sheet(path)


def test_compare_uses_only_the_cases_scored_by_hand():
    hand = pd.DataFrame({"case": [1, 2], "relevance": [5, 3], "query_fit": [4, 2], "price_fit": [None, 5]})
    second = pd.DataFrame({"case": [1, 2, 3], "relevance": [5, 2, 1], "query_fit": [4, 2, 1], "price_fit": [None, 5, 1]})
    judge = KEY[["query_id", "model"]].assign(relevance=[4, 3, 1], query_fit=[4, 2, 1], price_fit=[3, 5, 1])
    t = compare(hand, second, KEY, judge).set_index(["comparison", "score"])
    assert t.loc[("student_vs_judge", "relevance"), "pct_exact"] == 50
    assert t.loc[("student_vs_judge", "relevance"), "mean_diff"] == 0.5
    assert t.loc[("student_vs_judge", "price_fit"), "n"] == 1
    assert t.loc[("second_judge_vs_judge", "relevance"), "n"] == 2


def test_prompts_fit_excels_limit():
    assert set(PROMPTS) == set(SCORES) and all(len(p) <= 255 for p in PROMPTS.values())


def test_rows_are_tall_enough_to_show_the_price_after_a_long_grape_name(tmp_path):
    c = cases()
    c.loc[0, "what"] = "Bordeaux-style White Blend\nFrance\n$20"     # wraps: 4 lines
    write_sheet(c, tmp_path / "s.xlsx")
    assert load_workbook(tmp_path / "s.xlsx")["Score here"].row_dimensions[2].height >= 4 * 15

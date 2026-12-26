import json

import pandas as pd
import pytest

from sensoryrec.judge_v2 import assign_lists, calibration_sample, comparison, parse_v2
from tests.test_judge import queries


def answer(k=2, price=None):
    wine = {"reason": "r", "relevance": 5, "query_fit": 3, "price_fit": price}
    return json.dumps({"wines": [wine] * k, "set": {"relevance": 4, "query_fit": 3, "price_fit": price}})


def test_parse_v2_accepts_null_price_only():
    items, the_set = parse_v2(answer(price=None), k=2)
    assert items[0] == {"relevance": 5, "query_fit": 3, "price_fit": None} and the_set["relevance"] == 4
    assert parse_v2(answer(price=2), k=2)[1]["price_fit"] == 2
    with pytest.raises(ValueError):
        parse_v2(answer(k=3), k=2)                                   # wrong number of wines
    bad = json.loads(answer())
    bad["set"]["relevance"] = None                                   # only price_fit may be null
    with pytest.raises(TypeError):
        parse_v2(json.dumps(bad), k=2)
    bad["set"]["relevance"] = 6
    with pytest.raises(ValueError):
        parse_v2(json.dumps(bad), k=2)


def test_calibration_sample_never_reuses_judged_requests():
    q = queries(30)
    used = [1, 2, 3, 4, 5, 6]
    s = calibration_sample(q, used, [2, 2, 2], seed=42)
    assert not set(s["query_id"]) & set(used) and 0 not in set(s["query_id"])   # 0 is flagged
    assert s.groupby("tier", observed=True).size().tolist() == [2, 2, 2]
    assert s.equals(calibration_sample(q, used, [2, 2, 2], seed=42))


def test_assign_lists_is_balanced():
    lists = assign_lists(pd.DataFrame({"query_id": range(12)}), ["a", "b", "c"], seed=0)
    assert pd.Series(lists).value_counts().tolist() == [4, 4, 4]


def test_comparison_puts_v1_next_to_v2():
    v1 = pd.DataFrame({"model": ["m", "m"], "set_relevance": [2, 4], "parsed": [True, True]})
    v2 = pd.DataFrame({"model": ["m", "m"], "relevance": [4, 5], "query_fit": [3, 3], "price_fit": [None, 5],
                       "parsed": [True, True]})
    t = comparison(v1, v2).set_index(["rubric", "score_name", "model"])
    assert t.loc[("v1", "set_relevance", "m"), "mean"] == 3.0
    assert t.loc[("v2", "relevance", "all"), "mean"] == 4.5
    assert t.loc[("v2", "price_fit", "m"), "n"] == 1                 # null price is not a score


def test_second_judge_agreement_per_dimension():
    from sensoryrec.judge_v2 import second_judge_agreement
    key = pd.DataFrame({"case": [1, 2], "query_id": [10, 11], "model": ["a", "b"]})
    second = pd.DataFrame({"case": [1, 2], "relevance": [4, 2], "query_fit": [3, 3], "price_fit": [None, 5]})
    v2 = pd.DataFrame({"query_id": [10, 11], "model": ["a", "b"], "relevance": [4, 3], "query_fit": [3, 1],
                       "price_fit": [2, None]})
    t = second_judge_agreement(second, key, v2).set_index("dimension")
    assert t.loc["relevance", "pct_exact"] == 50.0 and t.loc["relevance", "pct_within_1"] == 100.0
    assert t.loc["query_fit", "mean_diff"] == 1.0                  # (0 + 2) / 2: the second judge is higher
    assert "price_fit" not in t.index                              # no case where both gave a price score


def test_lists_from_items_keep_rank_order():
    from sensoryrec.judge_v2 import lists_from_items
    items = pd.DataFrame({"model": ["a", "a", "a", "b"], "query_id": [1, 1, 2, 1], "rank": [2, 1, 1, 1],
                          "wine_id": [20, 10, 30, 40]})
    assert lists_from_items(items) == {"a": {1: [10, 20], 2: [30]}, "b": {1: [40]}}


def test_v2_summary_means_per_model():
    from sensoryrec.judge_v2 import v2_summary
    sets = pd.DataFrame({"model": ["m", "m", "m"], "tier": ["basic", "basic", "medium"], "relevance": [4, 2, 5],
                         "query_fit": [3, 3, 3], "price_fit": [None, 5, None], "parsed": [True, True, True]})
    s = v2_summary(sets)
    overall = s[s["tier"] == "all"].iloc[0]
    assert overall["relevance"] == pytest.approx(11 / 3) and overall["price_fit"] == 5 and overall["n_sets"] == 3
    assert s[(s["tier"] == "basic")]["relevance"].item() == 3


def test_budget_kind_follows_the_attribute_parser():
    from sensoryrec.judge_v2 import budget_kind
    assert budget_kind("A red under 15 euros") == "digits"
    assert budget_kind("Something between twenty and forty euros") == "words"
    assert budget_kind("A cheap white") == "cheap"
    assert budget_kind("A gift, price doesn't matter") == "no_limit"
    assert budget_kind("A sweet rosé") == "none"


def test_price_fit_by_budget_counts_scored_sets_only():
    from sensoryrec.judge_v2 import price_fit_by_budget
    sample = pd.DataFrame({"query_id": [1, 2, 3], "query": ["Red under 15", "Red under 20", "A sweet rosé"]})
    sets = pd.DataFrame({"query_id": [1, 2, 3], "model": ["m"] * 3, "price_fit": [5, 1, None]})
    t = price_fit_by_budget(sets, sample).set_index("budget")
    assert t.loc["digits", "n_sets"] == 2 and t.loc["digits", "n_scored"] == 2
    assert t.loc["digits", "mean"] == 3 and t.loc["digits", "pct_5"] == 50
    assert t.loc["none", "n_scored"] == 0 and pd.isna(t.loc["none", "mean"])

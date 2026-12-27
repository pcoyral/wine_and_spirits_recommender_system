import pandas as pd

from sensoryrec.before_after import compare_file, judge_change, side_by_side

OLD = pd.DataFrame({"model": ["a", "b"], "k": [10, 10], "hr": [0.1, None]})


def test_new_models_and_columns_are_added_not_changed():
    new = pd.DataFrame({"model": ["a", "b", "c"], "k": 10, "hr": [0.1, None, 0.3], "ild": 1.0})
    r = compare_file(OLD, new)
    assert (r["figures"], r["changed"]) == (6, 0)
    assert r["added_models"] == "c" and r["added_columns"] == "ild"


def test_a_changed_or_missing_figure_is_counted():
    assert compare_file(OLD, OLD.assign(hr=[0.2, None]))["changed"] == 1
    assert compare_file(OLD, OLD.head(1))["changed"] == 6          # a row is gone
    assert compare_file(OLD, OLD.drop(columns="hr"))["changed"] == 6


def test_side_by_side_leaves_the_old_value_empty_for_a_new_model():
    new = pd.concat([OLD, pd.DataFrame({"model": ["c"], "k": [10], "hr": [0.3]})])
    t = side_by_side(OLD, new, ["hr"]).set_index("model")
    assert t.loc["a", "hr_old"] == t.loc["a", "hr_new"] == 0.1
    assert pd.isna(t.loc["c", "hr_old"]) and t.loc["c", "hr_new"] == 0.3


def test_judge_change_ranks_models_but_not_the_total():
    rows = [("v1", "set_relevance", "a", 2.0), ("v1", "set_relevance", "b", 1.0), ("v1", "set_relevance", "all", 1.5),
            ("v2", "relevance", "a", 3.0), ("v2", "relevance", "b", 4.0), ("v2", "relevance", "all", 3.5),
            ("v2", "query_fit", "a", 5.0)]
    t = pd.DataFrame(rows, columns=["rubric", "score_name", "model", "mean"]).assign(pct_1=0.0, pct_5=0.0)
    r = judge_change(t).set_index("model")
    assert r.loc["a", ["rank_v1", "rank_v2"]].tolist() == [1, 2]
    assert r.loc["b", ["rank_v1", "rank_v2"]].tolist() == [2, 1]
    assert pd.isna(r.loc["all", "rank_v1"])

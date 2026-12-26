import numpy as np
import pandas as pd
from scipy import sparse

from sensoryrec.onboarding import (answers_from_history, compare_methods, evaluate_users, expertise_from_count,
                                   matching_mask, popular_wines, profile_vector, recommend_from_profile)


def wines():
    return pd.DataFrame({"Type": ["Red", "Red", "White", "Sparkling"],
                         "Grapes": ["['Malbec']", "['Merlot']", "['Riesling']", "['Chardonnay']"],
                         "RegionName": ["Mendoza", "Bordeaux", "Mosel", "Champagne"]})


V = np.array([[1.0, 0.0, 0.0], [0.8, 0.6, 0.0], [0.0, 0.0, 1.0], [0.0, 1.0, 0.0]])   # rows of length 1


def test_answers_from_history():
    liked = pd.DataFrame({"Type": ["Red", "Red", "White"], "Grapes": ["['Malbec']", "['Malbec', 'Merlot']", "['Riesling']"]})
    a = answers_from_history(liked, n_rated=12)
    assert a == {"expertise": "intermediate", "style": "Red", "grape_or_region": "Malbec"}
    assert expertise_from_count(9) == "beginner" and expertise_from_count(30) == "advanced"
    assert answers_from_history(liked.iloc[:0], 0)["style"] is None          # no likes yet


def test_mask_falls_back_to_style():
    mask, rule = matching_mask(wines(), "Red", "Malbec")
    assert mask.tolist() == [True, False, False, False] and rule == "style + grape or region"
    mask, rule = matching_mask(wines(), "Red", "Mosel")                       # a white region: no red match
    assert mask.tolist() == [True, True, False, False] and rule == "style only"
    mask, _ = matching_mask(wines(), "Red", "bordeaux")                       # regions match too, any case
    assert mask.tolist() == [False, True, False, False]


def test_profile_and_recommendation():
    p = profile_vector(V, np.array([True, True, False, False]))
    assert np.isclose(np.linalg.norm(p), 1.0)
    assert recommend_from_profile(V, p, k=2) == [0, 1]                       # the two reds first
    assert recommend_from_profile(sparse.csr_matrix(V), p, k=1, exclude=[0]) == [1]


def test_onboarding_beats_random_on_a_toy_user():
    users = [{"user": 1, "target": 0, "expertise": "beginner", "style": "Red", "grape_or_region": "Malbec",
              "own_likes": []}]
    per_user, summary = evaluate_users(users, wines(), V, k=1, seed=0, like_counts=np.array([1, 5, 9, 0]))
    s = summary.set_index("method")
    assert s.loc["onboarding", "hr_at_k"] == 1.0 and s.loc["onboarding", "type_match"] == 1.0
    assert set(per_user["method"]) == {"onboarding", "random", "popular_in_style", "popular_in_answers"}
    assert s.loc["popular_in_style", "hr_at_k"] == 0.0          # wine 1 is the most-liked red
    assert s.loc["popular_in_answers", "hr_at_k"] == 1.0        # wine 0 is the only red Malbec


def test_popular_wines_stay_inside_the_mask():
    counts = np.array([1, 5, 9, 5])
    assert popular_wines(counts, np.array([True, True, False, True]), k=2) == [1, 3]   # tie: by position


def test_a_users_own_likes_do_not_count_as_popularity():
    counts = np.array([5, 5, 0, 0])
    user = {"user": 1, "target": 1, "expertise": "beginner", "style": "Red", "grape_or_region": None}
    for own, hit in [([0], 1.0), ([1], 0.0)]:       # without your own like, the other red leads
        _, s = evaluate_users([{**user, "own_likes": own}], wines(), V, 1, 0, counts)
        assert s.set_index("method").loc["popular_in_style", "hr_at_k"] == hit
    assert counts.tolist() == [5, 5, 0, 0]           # the shared counts are not changed


def test_compare_methods_is_paired():
    rows = [{"user": u, "method": m, "hit": h, "type_match": t, "grape_match": 0.0}
            for u, m, h, t in [(1, "onboarding", True, 1.0), (1, "random", False, 0.5),
                               (2, "onboarding", False, 1.0), (2, "random", False, 0.5)]]
    t = compare_methods(pd.DataFrame(rows)).set_index("metric")
    assert t.loc["hit", "mean_diff"] == 0.5 and t.loc["hit", "ci_low"] < 0 < t.loc["hit", "ci_high"]
    assert t.loc["type_match", ["mean_diff", "ci_low", "ci_high"]].tolist() == [0.5, 0.5, 0.5]

import numpy as np
import pandas as pd
from scipy import sparse

from sensoryrec.onboarding import (answers_from_history, choose_mix_weight, compare_methods, evaluate_users,
                                   expertise_from_count, matching_mask, mixed_wines, popular_wines, question_tests, profile_vector, recommend_from_profile)


def wines():
    return pd.DataFrame({"Type": ["Red", "Red", "White", "Sparkling"],
                         "Grapes": ["['Malbec']", "['Merlot']", "['Riesling']", "['Chardonnay']"],
                         "RegionName": ["Mendoza", "Bordeaux", "Mosel", "Champagne"]})


V = np.array([[1.0, 0.0, 0.0], [0.8, 0.6, 0.0], [0.0, 0.0, 1.0], [0.0, 1.0, 0.0]])   # rows of length 1

TAIL = np.array([True, False, False, True])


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
    per_user, summary = evaluate_users(users, wines(), V, k=1, seed=0, like_counts=np.array([1, 5, 9, 0]),
                                       mix_weight=0.5, tail=TAIL)
    s = summary.set_index("method")
    assert s.loc["onboarding", "hr_at_k"] == 1.0 and s.loc["onboarding", "type_match"] == 1.0
    assert set(per_user["method"]) == {"onboarding", "random", "popular_overall", "popular_in_style",
                                       "popular_in_answers", "mix"}
    assert s.loc["popular_overall", "hr_at_k"] == 0.0           # wine 2, a white, is the most-liked of all
    assert s.loc["popular_in_style", "hr_at_k"] == 0.0          # wine 1 is the most-liked red
    assert s.loc["popular_in_answers", "hr_at_k"] == 1.0        # wine 0 is the only red Malbec


def test_popular_wines_stay_inside_the_mask():
    counts = np.array([1, 5, 9, 5])
    assert popular_wines(counts, np.array([True, True, False, True]), k=2) == [1, 3]   # tie: by position


def test_a_users_own_likes_do_not_count_as_popularity():
    counts = np.array([5, 5, 0, 0])
    user = {"user": 1, "target": 1, "expertise": "beginner", "style": "Red", "grape_or_region": None}
    for own, hit in [([0], 1.0), ([1], 0.0)]:       # without your own like, the other red leads
        _, s = evaluate_users([{**user, "own_likes": own}], wines(), V, 1, 0, counts, 0.5, TAIL)
        assert s.set_index("method").loc["popular_in_style", "hr_at_k"] == hit
    assert counts.tolist() == [5, 5, 0, 0]           # the shared counts are not changed


def test_compare_methods_is_paired():
    rows = [{"user": u, "method": m, "hit": h, "type_match": t, "grape_match": 0.0}
            for u, m, h, t in [(1, "onboarding", True, 1.0), (1, "random", False, 0.5),
                               (2, "onboarding", False, 1.0), (2, "random", False, 0.5)]]
    t = compare_methods(pd.DataFrame(rows)).set_index("metric")
    assert t.loc["hit", "mean_diff"] == 0.5 and t.loc["hit", "ci_low"] < 0 < t.loc["hit", "ci_high"]
    assert t.loc["type_match", ["mean_diff", "ci_low", "ci_high"]].tolist() == [0.5, 0.5, 0.5]


def test_mix_goes_from_the_profile_to_pure_popularity():
    candidates = np.array([4, 7, 9])
    likes, closeness = np.array([0, 100, 5]), np.array([0.9, 0.1, 0.8])
    assert mixed_wines(likes, closeness, candidates, 0.0, 3) == [4, 9, 7]      # closest first
    assert mixed_wines(likes, closeness, candidates, 1.0, 3) == [7, 9, 4]      # most liked first
    assert mixed_wines(likes, closeness, candidates, 0.5, 1) == [9]            # good on both
    assert mixed_wines(likes, np.ones(3), candidates, 0.0, 2) == [4, 7]        # all equal: by position


def test_mix_at_weight_one_equals_popular_in_answers():
    user = {"user": 1, "target": 1, "expertise": "beginner", "style": "Red", "grape_or_region": None, "own_likes": []}
    _, s = evaluate_users([user], wines(), V, 1, 0, np.array([1, 5, 9, 0]), 1.0, TAIL)
    s = s.set_index("method")
    assert s.loc["mix", "hr_at_k"] == s.loc["popular_in_answers", "hr_at_k"] == 1.0
    assert s.loc["mix", "tail_share"] == 0.0                                    # wine 1 is a head wine


def test_mix_weight_is_the_best_hr_and_ties_prefer_content():
    user = {"user": 1, "style": "Red", "grape_or_region": None, "own_likes": []}
    counts = np.array([1, 5, 9, 0])
    # the two reds are equally close to their average, so closeness ties and popularity decides
    best, table = choose_mix_weight([{**user, "target": 1}], wines(), V, 1, counts, [0.0, 0.5, 1.0], TAIL)
    assert table["hr_at_k"].tolist()[1:] == [1.0, 1.0] and best in (0.0, 0.5)
    best, _ = choose_mix_weight([{**user, "target": 3}], wines(), V, 1, counts, [0.0, 0.5, 1.0], TAIL)
    assert best == 0.0                                                          # no weight hits: most content


def test_question_tests_compare_each_method_with_plain_popularity():
    hits = {"popular_overall": [0, 0, 1], "popular_in_answers": [1, 1, 1], "popular_in_style": [0, 0, 1],
            "onboarding": [0, 0, 0]}
    rows = pd.DataFrame([{"user": u, "method": m, "hit": bool(h)} for m, hs in hits.items() for u, h in enumerate(hs)])
    t = question_tests(rows, "fresh", k=10).set_index("method")
    assert (t.loc["popular_in_answers", "hits_method"], t.loc["popular_in_answers", "hits_baseline"]) == (3, 1)
    assert t["only_method"].to_dict() == {"popular_in_answers": 2, "popular_in_style": 0, "onboarding": 0}
    assert t.loc["onboarding", "only_baseline"] == 1 and t.loc["popular_in_style", "p_value"] == 1.0

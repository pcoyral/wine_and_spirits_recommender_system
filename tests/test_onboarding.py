import numpy as np
import pandas as pd
from scipy import sparse

from sensoryrec.onboarding import (answers_from_history, evaluate_users, expertise_from_count, matching_mask,
                                   profile_vector, recommend_from_profile)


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
    users = [{"user": 1, "target": 0, "expertise": "beginner", "style": "Red", "grape_or_region": "Malbec"}]
    per_user, summary = evaluate_users(users, wines(), V, k=1, seed=0)
    s = summary.set_index("method")
    assert s.loc["onboarding", "hr_at_k"] == 1.0 and s.loc["onboarding", "type_match"] == 1.0
    assert set(per_user["method"]) == {"onboarding", "random"}

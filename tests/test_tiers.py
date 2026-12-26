import numpy as np
import pandas as pd

from sensoryrec.config import load_config
from sensoryrec.tiers import build_query_set, flavours_in, is_grape, matches, shares_ngram, tier_rows

T = load_config()["tiers"]
COLOURS = {"Malbec": "red", "Riesling": "white", "Red Blend": "red"}


def wines():
    return pd.DataFrame({
        "wine_id": [1, 2, 3, 4],
        "variety": ["Malbec", "Riesling", "Red Blend", "Unknown Grape"],
        "country": ["Argentina", "Germany", "US", "France"],
        "province": ["Mendoza Province", "Mosel", "California", "Loire"],
        "region_1": ["Mendoza", "Unknown", "Napa Valley", "Unknown"],
        "description": ["Dark plum and chocolate flavors with a peppery finish.",
                        "Bright lemon and peach notes, crisp and fresh.",
                        "Cherry and vanilla, soft and easy.",
                        "Apple."]})


def test_helpers():
    assert shares_ngram("plum and chocolate flavors with", "Dark plum and chocolate flavors.", 4)
    assert not shares_ngram("a red with plum", "Dark plum and chocolate flavors.", 4)
    assert flavours_in("Bright lemon and peaches.", ["lemon", "peach", "cherry"]) == ["lemon", "peach"]
    assert is_grape("Malbec") and not is_grape("Red Blend") and not is_grape("Bordeaux-style Red Blend")


def test_query_set_is_seeded_and_complete():
    a, _ = build_query_set(wines(), COLOURS, T, n_per_tier=2, seed=42, leak_ngram=4)
    b, _ = build_query_set(wines(), COLOURS, T, n_per_tier=2, seed=42, leak_ngram=4)
    pd.testing.assert_frame_equal(a, b)
    assert a["tier"].value_counts().to_dict() == {"easy": 2, "medium": 2, "hard": 2}
    assert 4 not in set(a["wine_id"])                     # no known colour -> never a target
    hard = a[a["tier"] == "hard"]
    # the Red Blend is a category, not a grape: its hard query must name a place
    for _, r in hard[hard["wine_id"] == 3].iterrows():
        assert r["stated_place"] == "Napa Valley"
    for _, r in a.iterrows():                             # the leak check holds
        note = wines().set_index("wine_id").loc[r["wine_id"], "description"]
        assert not shares_ngram(r["query"], note, 4)


def test_bounds_by_hand():
    w = wines().set_index("wine_id")
    queries = pd.DataFrame({"query_id": ["easy-001", "medium-001"], "tier": ["easy", "medium"], "wine_id": [1, 2],
                            "query": ["a red", "a white with lemon"], "stated_colour": ["red", "white"],
                            "stated_flavour": [np.nan, "lemon"]})
    # query 1: target 1 not recommended, but wine 3 is red -> exact 0, attribute match 1
    # query 2: target 2 recommended at rank 2 -> exact 1 (ndcg 1/log2(3)), match 1
    rows = {r["tier"]: r for r in tier_rows("m", [[3, 4], [4, 2]], queries, w, COLOURS, T["descriptors"], k=2)}
    assert rows["easy"]["hr@2_exact"] == 0.0 and rows["easy"]["hr@2_attribute_match"] == 1.0
    assert rows["medium"]["hr@2_exact"] == 1.0 and abs(rows["medium"]["ndcg@2_exact"] - 1 / np.log2(3)) < 1e-9
    assert rows["all"]["n_queries"] == 2 and rows["all"]["hr@2_exact"] == 0.5
    assert not matches(w.loc[1], queries.loc[1], COLOURS, T["descriptors"])        # red, not white with lemon

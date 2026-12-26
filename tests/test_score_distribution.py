import pandas as pd
import pytest

from sensoryrec.score_distribution import distribution


def test_distribution_by_hand():
    scores = pd.DataFrame({"model": ["a", "a", "a", "a", "b", "b"], "score": [1, 2, 2, 5, 3, None]})
    t = distribution(scores).set_index("model")
    # a: 1, 2, 2, 5 -> mean 2.5, median 2, sd sqrt(((1.5)^2+0.25+0.25+6.25)/3) = sqrt(3) = 1.732
    assert t.loc["a", "n"] == 4 and t.loc["a", "mean"] == 2.5 and t.loc["a", "median"] == 2
    assert t.loc["a", "std"] == pytest.approx(3 ** 0.5)
    assert t.loc["a", "pct_2"] == 50 and t.loc["a", "pct_1"] == 25 and t.loc["a", "pct_3"] == 0
    assert t.loc["b", "n"] == 1 and t.loc["b", "pct_3"] == 100        # the missing score is left out

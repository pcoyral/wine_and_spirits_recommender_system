import pandas as pd

from sensoryrec.metrics_table import best_per_block, build, fmt, to_latex


def test_table_formatting_and_best_per_block(tmp_path):
    we = tmp_path / "we.csv"
    pd.DataFrame({"model": ["tfidf", "semantic"], "hr@10": [0.21, 0.03], "ndcg@10": [0.158, 0.02],
                  "ild": [0.44, 0.26], "distinct_wines": [1500, 900], "coverage": [0.07, 0.05],
                  "gini_wine": [0.96, 0.97], "personalization": [0.98, 0.95], "tail_share": [0.44, 0.44]}).to_csv(we, index=False)
    xw = tmp_path / "xw.csv"
    pd.DataFrame({"model": ["pure_svd", "pure_svd"], "k": [5, 10], "hr": [0.0129, 0.1179], "ndcg": [0.008, 0.0111],
                  "ild": [0.5, 0.6], "distinct_wines": [10, 20], "coverage": [0.004, 0.0066], "gini": [0.99, 0.98],
                  "personalization": [0.4, 0.5], "tail_share": [0.003, 0.002]}).to_csv(xw, index=False)
    t = build(we, xw)
    assert len(t) == 3 and t["model"].tolist() == ["tfidf", "semantic", "pure_svd"]     # only k = 10 from X-Wines
    assert fmt(0.1179, True, "hr") == "11.79%" and fmt(1500, False, "distinct_wines") == "1,500"
    best = best_per_block(t)
    we_block = t["block"].iloc[0]
    assert best[(we_block, "hr")] == 0.21 and best[(we_block, "gini")] == 0.96      # Gini: lower is better
    tex = to_latex(t, best)
    assert r"\cellcolor{green!25}21.00\%" in tex and "11.79\\%" in tex

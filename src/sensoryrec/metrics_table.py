"""One metrics table for every model (supervisor meeting of 30 Nov 2026;
two blocks, DECISIONS.md 20 Dec 2026).

`make metrics-table` reads the evaluation outputs (it changes no model and
recomputes nothing) and writes
- results/metrics_table.csv    raw values
- results/metrics_table.tex    LaTeX, best value per column in green
- results/metrics_table.html   the same for slides and the progress report

Two blocks with the same columns, never compared across blocks:
- Wine Enthusiast: the 200 held-out test requests, top 10, on the
  10,000-wine sub-catalogue, the only catalogue where all six models
  (Gemini included) were run (results/subcatalogue/ablation_k10.csv).
- X-Wines: 10,000 evaluated users, each with one held-out liked wine, top 10
  (results/xwines_cf/summary.csv).
Columns: HR@10, NDCG@10, ILD, distinct wines, catalogue coverage, Gini,
personalization, long-tail share. Percentages with two decimals.
"""
import logging

import pandas as pd

from sensoryrec.config import repo_path

log = logging.getLogger(__name__)

# column -> (heading, is a percentage, higher is better)
COLUMNS = {
    "hr": ("HR@10", True, True),
    "ndcg": ("NDCG@10", True, True),
    "ild": ("ILD", False, True),
    "distinct_wines": ("Distinct wines", False, True),
    "coverage": ("Coverage", True, True),
    "gini": ("Gini", False, False),
    "personalization": ("Personalization", False, True),
    "tail_share": ("Long-tail share", True, True),
}
NAMES = {"popularity": "Popularity", "tfidf": "TF-IDF", "attribute": "Attribute",
         "semantic": "Sentence-BERT", "semantic_bge": "bge-small", "semantic_gemini": "Gemini embeddings",
         "item_knn": "Item-kNN", "pure_svd": "PureSVD", "content": "Content (attributes)", "hybrid": "Hybrid"}


def wine_enthusiast_block(path):
    t = pd.read_csv(path).rename(columns={"hr@10": "hr", "ndcg@10": "ndcg", "gini_wine": "gini"})
    return t.assign(block="Wine Enthusiast (200 test requests, 10,000-wine sub-catalogue)")


def xwines_block(path):
    t = pd.read_csv(path)
    return t[t["k"] == 10].assign(block="X-Wines (10,000 users, one held-out liked wine)")


def best_per_block(table):
    """(block, column) -> the best value, ignoring missing values."""
    best = {}
    for block, g in table.groupby("block", sort=False):
        for col, (_, _, higher) in COLUMNS.items():
            values = g[col].dropna()
            if len(values):
                best[(block, col)] = values.max() if higher else values.min()
    return best


def fmt(value, is_pct, col):
    if pd.isna(value):
        return "–"
    if col == "distinct_wines":
        return f"{int(value):,}"
    return f"{value * 100:.2f}%" if is_pct else f"{value:.3f}"


def to_latex(table, best):
    heads = " & ".join(["Model"] + [h for h, _, _ in COLUMNS.values()])
    lines = [r"% needs \usepackage[table]{xcolor}", r"\begin{tabular}{l" + "r" * len(COLUMNS) + "}",
             r"\hline", heads + r" \\", r"\hline"]
    for block, g in table.groupby("block", sort=False):
        lines.append(rf"\multicolumn{{{len(COLUMNS) + 1}}}{{l}}{{\textit{{{block}}}}} \\")
        for _, r in g.iterrows():
            cells = [NAMES.get(r["model"], r["model"])]
            for col, (_, pct, _) in COLUMNS.items():
                cell = fmt(r[col], pct, col).replace("%", r"\%").replace("–", "--")
                if best.get((block, col)) == r[col]:
                    cell = r"\cellcolor{green!25}" + cell
                cells.append(cell)
            lines.append(" & ".join(cells) + r" \\")
        lines.append(r"\hline")
    lines.append(r"\end{tabular}")
    return "\n".join(lines) + "\n"


def to_html(table, best):
    head = "".join(f"<th>{h}</th>" for h in ["Model"] + [h for h, _, _ in COLUMNS.values()])
    rows = []
    for block, g in table.groupby("block", sort=False):
        rows.append(f'<tr><td colspan="{len(COLUMNS) + 1}"><em>{block}</em></td></tr>')
        for _, r in g.iterrows():
            cells = [f"<td>{NAMES.get(r['model'], r['model'])}</td>"]
            for col, (_, pct, _) in COLUMNS.items():
                style = ' style="background:#c6efce"' if best.get((block, col)) == r[col] else ""
                cells.append(f"<td{style}>{fmt(r[col], pct, col)}</td>")
            rows.append("<tr>" + "".join(cells) + "</tr>")
    return (f"<table>\n<tr>{head}</tr>\n" + "\n".join(rows) + "\n</table>\n"
            "<p>Best value per column within each block in green; Gini: lower is better. "
            "Blocks are not comparable with each other.</p>\n")


def build(we_path, xw_path):
    table = pd.concat([wine_enthusiast_block(we_path), xwines_block(xw_path)], ignore_index=True)
    return table[["block", "model", *COLUMNS]]


def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    table = build(repo_path("results/subcatalogue/ablation_k10.csv"), repo_path("results/xwines_cf/summary.csv"))
    best = best_per_block(table)
    table.round(6).to_csv(repo_path("results/metrics_table.csv"), index=False)
    repo_path("results/metrics_table.tex").write_text(to_latex(table, best))
    repo_path("results/metrics_table.html").write_text(to_html(table, best))
    log.info("\n%s", table.to_string(index=False))


if __name__ == "__main__":
    main()

"""Distribution of the LLM judge's scores (supervisor meeting of 30 Nov 2026:
"report distributions, not just means").

`make score-distribution` reads the judge's scores as they are (they are not
changed) and writes, per model, for the set score and the per-wine score:
mean, median, standard deviation and the share of each score 1 to 5.
- results/score_distribution.csv
- results/score_distribution.png   stacked bars, one per model
"""
import logging

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from sensoryrec.config import load_config, repo_path  # noqa: E402

log = logging.getLogger(__name__)
LEVELS = [1, 2, 3, 4, 5]


def distribution(scores, model_col="model", score_col="score"):
    """One row per model: n, mean, median, std (sample, ddof=1) and the
    percentage of scores at each level 1-5. Missing scores are left out."""
    rows = []
    for model, g in scores.dropna(subset=[score_col]).groupby(model_col, sort=True):
        s = g[score_col].astype(int)
        row = {"model": model, "n": len(s), "mean": s.mean(), "median": s.median(), "std": s.std(ddof=1)}
        for level in LEVELS:
            row[f"pct_{level}"] = (s == level).mean() * 100
        rows.append(row)
    return pd.DataFrame(rows)


def plot(table, path, title):
    """Stacked horizontal bars: the share of each score per model, models
    ordered by mean score."""
    t = table.sort_values("mean")
    fig, ax = plt.subplots(figsize=(8, 0.5 * len(t) + 1.6))
    left = pd.Series(0.0, index=t.index)
    colours = ["#b2182b", "#ef8a62", "#d9d9d9", "#67a9cf", "#2166ac"]   # 1 (red) ... 5 (blue)
    for level, colour in zip(LEVELS, colours):
        ax.barh(t["model"], t[f"pct_{level}"], left=left, color=colour, label=str(level))
        left += t[f"pct_{level}"]
    for y, (mean, std) in enumerate(zip(t["mean"], t["std"])):
        ax.text(101, y, f"mean {mean:.2f}, sd {std:.2f}", va="center", fontsize=8)
    ax.set_xlim(0, 125)
    ax.set_xticks(range(0, 101, 20))
    ax.set_xlabel("Share of scores (%)")
    ax.set_title(title)
    ax.legend(title="Score", ncol=5, loc="upper center", bbox_to_anchor=(0.4, -0.18), frameon=False)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    out = repo_path(load_config()["judge"]["out_dir"])
    sets = pd.read_csv(out / "sets.csv")
    items = pd.read_csv(out / "items.csv")
    set_table = distribution(sets[sets["parsed"]].rename(columns={"set_relevance": "score"})).assign(level="set")
    item_table = distribution(items.rename(columns={"relevance": "score"})).assign(level="wine")
    table = pd.concat([set_table, item_table], ignore_index=True)
    table = table[["level", "model", "n", "mean", "median", "std"] + [f"pct_{lv}" for lv in LEVELS]]
    table.round(2).to_csv(repo_path("results/score_distribution.csv"), index=False)
    plot(set_table, repo_path("results/score_distribution.png"),
         "LLM judge: set relevance, 150 requests (rubric v1)")
    log.info("%s", table.round(2).to_string(index=False))


if __name__ == "__main__":
    main()

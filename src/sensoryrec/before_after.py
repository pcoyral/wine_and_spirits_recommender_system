"""What changed since the supervisor meeting of 30 Nov 2026.

`make before-after` reads the results as they were committed on the day of the
meeting (`before_after.commit` in config.yaml, through `git show`) and compares
them with today's files. It recomputes no result. It writes to
results/before_after/:
- unchanged.csv   per results file of 30 Nov: how many figures it had, how many
                  are different today, and which models or columns were added
- xwines.csv      X-Wines models at k = 10, old and new value side by side
- judge.csv       the judge study under rubric v1 (30 Nov) and v2 (now): the
                  same 900 lists on two scales, so a higher mean is NOT a
                  better recommendation; the rank is what can be compared
"""
import io
import logging
import subprocess

import pandas as pd

from sensoryrec.config import load_config, repo_path

log = logging.getLogger(__name__)

XWINES_METRICS = ["hr", "ndcg", "coverage", "tail_share"]


def git_show(commit, path):
    """The text of a file as it was in a commit."""
    return subprocess.run(["git", "show", f"{commit}:{path}"], cwd=repo_path("."),
                          capture_output=True, text=True, check=True).stdout


def results_files(commit):
    out = subprocess.run(["git", "ls-tree", "-r", "--name-only", commit, "results"], cwd=repo_path("."),
                         capture_output=True, text=True, check=True).stdout
    return [f for f in out.split("\n") if f.endswith(".csv")]


def compare_file(old, new):
    """Old figures against the same rows and columns today. Models that did not
    exist before are left out of the count and listed as added."""
    added_models = sorted(set(new["model"]) - set(old["model"])) if "model" in old and "model" in new else []
    kept = new[~new["model"].isin(added_models)] if added_models else new
    kept = kept.reset_index(drop=True)
    shared = [c for c in old.columns if c in kept.columns]
    if len(kept) != len(old) or len(shared) < len(old.columns):
        changed = old.size                      # rows or columns are gone: nothing can be matched
    else:
        same = (old[shared] == kept[shared]) | (old[shared].isna() & kept[shared].isna())
        changed = int((~same).to_numpy().sum())
    return {"figures": old.size, "changed": changed, "added_models": " ".join(added_models),
            "added_columns": " ".join(c for c in new.columns if c not in old.columns)}


def side_by_side(old, new, metrics, k=10):
    """One row per model today; `_old` is empty for a model that is new."""
    pick = lambda t: t[t["k"] == k].set_index("model")[metrics]
    return pick(new).join(pick(old), lsuffix="_new", rsuffix="_old").reset_index()


def judge_change(t):
    """v1 set relevance against v2 relevance, per model, with the ranks."""
    v1 = t[(t["rubric"] == "v1") & (t["score_name"] == "set_relevance")].set_index("model")
    v2 = t[(t["rubric"] == "v2") & (t["score_name"] == "relevance")].set_index("model")
    cols = ["mean", "pct_1", "pct_5"]
    out = v1[cols].join(v2[cols], lsuffix="_v1", rsuffix="_v2")
    models = out.index != "all"
    for v in ("v1", "v2"):
        out.loc[models, f"rank_{v}"] = out.loc[models, f"mean_{v}"].rank(ascending=False)
    return out.sort_values("rank_v2").reset_index()


def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    commit = load_config()["before_after"]["commit"]
    out = repo_path("results/before_after")
    out.mkdir(parents=True, exist_ok=True)
    old = {f: pd.read_csv(io.StringIO(git_show(commit, f))) for f in results_files(commit)}

    unchanged = pd.DataFrame([{"file": f, **compare_file(t, pd.read_csv(repo_path(f)))} for f, t in old.items()])
    unchanged.to_csv(out / "unchanged.csv", index=False)
    log.info("%d files, %d figures, %d changed", len(unchanged), unchanged["figures"].sum(), unchanged["changed"].sum())

    f = "results/xwines_cf/summary.csv"
    xwines = side_by_side(old[f], pd.read_csv(repo_path(f)), XWINES_METRICS)
    xwines.to_csv(out / "xwines.csv", index=False)
    judge = judge_change(pd.read_csv(repo_path("results/judge/v2/v1_vs_v2.csv")))
    judge.to_csv(out / "judge.csv", index=False)
    log.info("\n%s\n\n%s", xwines.to_string(index=False), judge.to_string(index=False))


if __name__ == "__main__":
    main()

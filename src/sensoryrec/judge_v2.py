"""Rubric v2 for the LLM judge, calibration first (supervisor meeting of
30 Nov 2026; docs/rubric_changelog.md).

Why: under rubric v1 a 5 needed every wish met, so one unmet detail pulled a
set down; no model reached a 5 on more than 2.67% of its sets
(results/score_distribution.csv). v2 splits the score in three, each with
explicit anchors at 1, 3 and 5 (2 and 4 lie between), and a 5 does not need a
perfect match on every attribute:
- relevance:  is it the right kind of wine for the request?
- query_fit:  how many of the other stated wishes does the information support?
- price_fit:  does it fit the stated budget? null when no budget is stated or
              the price is unknown, so it never inflates or deflates a score.

`make judge-calibrate` (needs GEMINI_API_KEY; ~200 cached calls):
1. A calibration sample of 100 simulated requests that are NOT among the 150
   judged under v1 (results/judge/sample.csv), balanced over the three tiers,
   seeded. Each request gets the top 5 of one list, rotating over the five
   models and the random baseline, so the sample spans the quality range.
2. The same 100 sets are judged under v1 (unchanged prompt) and v2.
3. results/judge/calibration/: sample.csv, v1_sets.csv, v2_items.csv,
   v2_sets.csv and comparison.csv (per rubric score: mean, median, sd,
   share of 1-5), so the two rubrics are compared on identical sets.

`make judge-v2` applies v2 to the 150-request study (approved by the student,
DECISIONS.md, 20 Dec 2026); `make judge-v2-price` breaks down price fit. The judge only scores lists the models already
produced; it never ranks (CLAUDE.md rule 2).
"""
import json
import logging
import re

import numpy as np
import pandas as pd

from sensoryrec import llm as llm_module
from sensoryrec.config import load_config, repo_path
from sensoryrec.judge import (OCCASION_FIELD, OCCASION_RULE, TIERS, describe, parse_scores, random_lists, tier)
from sensoryrec.score_distribution import distribution

log = logging.getLogger(__name__)
DIMENSIONS = ["relevance", "query_fit", "price_fit"]


def calibration_sample(queries, used_ids, sizes, seed):
    """Requests not used before, `sizes[i]` from each tier (seeded)."""
    usable = queries[~queries["flagged"].astype(bool) & ~queries["query_id"].isin(set(used_ids))].copy()
    usable["tier"] = usable.apply(tier, axis=1)
    parts = []
    for i, (t, n) in enumerate(zip(TIERS, sizes)):
        pool = usable[usable["tier"] == t]
        if len(pool) < n:
            raise ValueError(f"only {len(pool)} unused {t} requests, fewer than {n}")
        parts.append(pool.sample(n=n, random_state=seed + 100 + i))
    out = pd.concat(parts)
    out["tier"] = pd.Categorical(out["tier"], TIERS, ordered=True)
    return out.sort_values(["tier", "query_id"]).reset_index(drop=True)


def assign_lists(sample, names, seed):
    """One list per request, rotating over `names` in a seeded order, so each
    model judges about the same number of requests."""
    order = list(np.random.default_rng(seed).permutation(names))
    return [order[i % len(order)] for i in range(len(sample))]


def _score(value, allow_null):
    if value is None and allow_null:
        return None
    s = int(value)
    if not 1 <= s <= 5:
        raise ValueError(f"score {s} outside 1-5")
    return s


def parse_v2(text, k):
    """Read a v2 answer: per wine and for the set, relevance and query_fit
    (1-5) and price_fit (1-5 or null). Raises on anything missing or out of
    range, so a broken answer is never counted silently."""
    data = json.loads(text)
    wines = data["wines"]
    if len(wines) != k:
        raise ValueError(f"expected {k} wines, got {len(wines)}")
    items = [{d: _score(w[d], d == "price_fit") for d in DIMENSIONS} for w in wines]
    the_set = {d: _score(data["set"][d], d == "price_fit") for d in DIMENSIONS}
    return items, the_set


def judge_both(sample, lists, wines, llm, v1_prompt, v2_prompt, k):
    """v1 and v2 on the same (request, list) pairs."""
    v1_sets, v2_items, v2_sets = [], [], []
    for row in sample.itertuples():
        wine_ids = lists[row.model][row.query_id]
        shown = describe(wines, wine_ids)
        with_occasion = row.tier == "complex"
        base = {"query_id": row.query_id, "tier": row.tier, "model": row.model}
        text = llm.generate(v1_prompt.format(request=row.query, wines=shown, k=k,
                                             occasion_rule=OCCASION_RULE if with_occasion else "",
                                             occasion_field=OCCASION_FIELD if with_occasion else ""))
        try:
            _, set_score, _ = parse_scores(text, k, with_occasion)
            v1_sets.append({**base, "set_relevance": set_score, "parsed": True})
        except (ValueError, KeyError, TypeError) as error:
            log.warning("v1: unusable answer for %s: %s", row.query_id, error)
            v1_sets.append({**base, "set_relevance": None, "parsed": False})
        text = llm.generate(v2_prompt.format(request=row.query, wines=shown, k=k))
        try:
            items, the_set = parse_v2(text, k)
        except (ValueError, KeyError, TypeError) as error:
            log.warning("v2: unusable answer for %s: %s", row.query_id, error)
            v2_sets.append({**base, **{d: None for d in DIMENSIONS}, "parsed": False})
            continue
        v2_items += [{**base, "rank": r, "wine_id": w, **scores}
                     for r, (w, scores) in enumerate(zip(wine_ids, items), start=1)]
        v2_sets.append({**base, **the_set, "parsed": True})
    return pd.DataFrame(v1_sets), pd.DataFrame(v2_items), pd.DataFrame(v2_sets)


def comparison(v1_sets, v2_sets):
    """Distribution of every set-level score, v1 next to v2, per model and overall."""
    parts = []
    v1 = v1_sets[v1_sets["parsed"]]
    v2 = v2_sets[v2_sets["parsed"]]
    for rubric, frame, col in [("v1", v1, "set_relevance"), *[("v2", v2, d) for d in DIMENSIONS]]:
        scores = frame.rename(columns={col: "score"})
        by_model = distribution(scores)
        overall = distribution(scores.assign(model="all"))
        parts.append(pd.concat([by_model, overall]).assign(rubric=rubric, score_name=col))
    out = pd.concat(parts, ignore_index=True)
    return out[["rubric", "score_name", "model", "n", "mean", "median", "std",
                "pct_1", "pct_2", "pct_3", "pct_4", "pct_5"]]


def lists_from_items(items):
    """model -> {query_id: wine_ids in rank order}: the lists judged under v1."""
    lists = {}
    for (model, query_id), g in items.sort_values("rank").groupby(["model", "query_id"], sort=False):
        lists.setdefault(model, {})[query_id] = g["wine_id"].tolist()
    return lists


def judge_v2_only(sample, lists, wines, llm, prompt, k):
    """v2 on every (request, model) list; same order as judge.judge_sets, so a
    run stopped by the quota leaves complete comparisons for the requests it
    reached."""
    items, sets = [], []
    for row in sample.itertuples():
        for model, by_query in lists.items():
            wine_ids = by_query[row.query_id]
            base = {"query_id": row.query_id, "tier": row.tier, "model": model}
            text = llm.generate(prompt.format(request=row.query, wines=describe(wines, wine_ids), k=k))
            try:
                scores, the_set = parse_v2(text, k)
            except (ValueError, KeyError, TypeError) as error:
                log.warning("v2: unusable answer for %s / %s: %s", row.query_id, model, error)
                sets.append({**base, **{d: None for d in DIMENSIONS}, "parsed": False})
                continue
            items += [{**base, "rank": r, "wine_id": w, **sc}
                      for r, (w, sc) in enumerate(zip(wine_ids, scores), start=1)]
            sets.append({**base, **the_set, "parsed": True})
    return pd.DataFrame(items), pd.DataFrame(sets)


def v2_summary(sets):
    """Mean set scores per model and tier (and over all tiers)."""
    ok = sets[sets["parsed"]]
    by_tier = ok.groupby(["model", "tier"], observed=True)[DIMENSIONS].mean().reset_index()
    overall = ok.groupby("model")[DIMENSIONS].mean().reset_index().assign(tier="all")
    n = ok.groupby("model").size().rename("n_sets").reset_index()
    return pd.concat([by_tier, overall.merge(n, on="model")], ignore_index=True)


def full_main():
    """`make judge-v2`: rubric v2 on the 150 requests, the lists judged under v1."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    cfg = load_config()
    j, c = cfg["judge"], cfg["judge"]["calibration"]
    v1_dir = repo_path(j["out_dir"])
    out = v1_dir / "v2"
    out.mkdir(parents=True, exist_ok=True)
    wines = pd.read_parquet(repo_path(cfg["paths"]["processed_dir"]) / "wines.parquet").set_index("wine_id")
    sample = pd.read_csv(v1_dir / "sample.csv")
    lists = lists_from_items(pd.read_csv(v1_dir / "items.csv"))
    llm = llm_module.gemini_from_config(cfg, section="judge")
    items, sets = judge_v2_only(sample, lists, wines, llm, c["prompt_v2"], j["k"])
    items.to_csv(out / "items.csv", index=False)
    sets.to_csv(out / "sets.csv", index=False)
    v2_summary(sets).round(3).to_csv(out / "summary.csv", index=False)
    v1_sets = pd.read_csv(v1_dir / "sets.csv")
    comparison(v1_sets, sets).round(3).to_csv(out / "v1_vs_v2.csv", index=False)
    log.info("%d / %d answers usable", int(sets["parsed"].sum()), len(sets))
    if not sets["parsed"].all():
        raise SystemExit("some answers were unusable (quota or format): run again tomorrow; answers so far are cached")


# How a request states its budget, for the price-fit breakdown. Checked in
# this order; "digits" is what the Attribute model's price parser can read.
BUDGET_KINDS = ["digits", "words", "cheap", "no_limit", "none"]
NUMBER_WORDS = re.compile(r"\b(ten|fifteen|twenty|thirty|forty|fifty|sixty|hundred)\b")
NO_LIMIT = re.compile(r"price (doesn't|does not|is not|isn't|is no)|no object|not an issue")


def budget_kind(query):
    """digits: an amount the Attribute parser reads; words: an amount written
    in words; cheap: the word "cheap" with no amount; no_limit: "price
    doesn't matter"; none: no budget at all."""
    from sensoryrec.recommenders.attribute import parse_price
    text = query.lower()
    if parse_price(query) != (None, None):
        return "digits"
    if NUMBER_WORDS.search(text):
        return "words"
    if "cheap" in text:
        return "cheap"
    if NO_LIMIT.search(text):
        return "no_limit"
    return "none"


def price_fit_by_budget(sets, sample):
    """Per model and kind of budget: requests, how many sets got a price score
    (rubric v2 asks for null when no budget is stated), its mean and the share
    of each score 1-5 among the scored sets."""
    kinds = sample.set_index("query_id")["query"].map(budget_kind)
    df = sets.assign(budget=sets["query_id"].map(kinds))
    rows = []
    for (model, kind), g in df.groupby(["model", "budget"]):
        scored = g["price_fit"].dropna()
        row = {"model": model, "budget": kind, "n_sets": len(g), "n_scored": len(scored),
               "mean": scored.mean() if len(scored) else np.nan}
        for v in range(1, 6):
            row[f"pct_{v}"] = 100 * (scored == v).mean() if len(scored) else np.nan
        rows.append(row)
    out = pd.DataFrame(rows)
    out["budget"] = pd.Categorical(out["budget"], BUDGET_KINDS, ordered=True)
    return out.sort_values(["model", "budget"]).reset_index(drop=True)


def price_main():
    """`make judge-v2-price`: the price-fit breakdown by kind of budget, from
    the cached rubric v2 results (no API calls)."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    out = repo_path(load_config()["judge"]["out_dir"])
    table = price_fit_by_budget(pd.read_csv(out / "v2" / "sets.csv"), pd.read_csv(out / "sample.csv"))
    table.round(3).to_csv(out / "v2" / "price_fit_by_budget.csv", index=False)
    log.info("\n%s", table.round(2).to_string(index=False))


def second_judge_agreement(second, key, v2_sets):
    """Agreement of a second judge (another model family) with Gemini, per
    v2 dimension, on the cases both scored (price: where both gave a score).
    second: case + one column per dimension; key: case -> query_id, model."""
    from sensoryrec.judge import agreement
    merged = second.merge(key, on="case")
    rows = []
    for d in DIMENSIONS:
        human = merged[["query_id", "model", d]].dropna().rename(columns={d: "human"})
        judge = v2_sets[["query_id", "model", d]].dropna().rename(columns={d: "judge"})
        if human.merge(judge, on=["query_id", "model"]).empty:
            continue
        rows.append({"dimension": d, **agreement(human, judge)})
    return pd.DataFrame(rows)


def agree_main():
    """`make judge-calibrate-agree`: the second judge vs Gemini on rubric v2."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    cfg = load_config()
    c = cfg["judge"]["calibration"]
    out = repo_path(c["out_dir"])
    table = second_judge_agreement(pd.read_csv(repo_path(c["second_judge"])),
                                   pd.read_csv(out / "second_judge_key.csv"), pd.read_csv(out / "v2_sets.csv"))
    table.round(3).to_csv(out / "second_judge_agreement.csv", index=False)
    log.info("\n%s", table.round(3).to_string(index=False))


def main():
    from sensoryrec.recommenders import build_models
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    cfg = load_config()
    j, c = cfg["judge"], cfg["judge"]["calibration"]
    out = repo_path(c["out_dir"])
    out.mkdir(parents=True, exist_ok=True)
    processed = repo_path(cfg["paths"]["processed_dir"])
    wines = pd.read_parquet(processed / "wines.parquet")
    test_ids = pd.read_csv(processed / "test_ids.csv")["wine_id"]
    queries = pd.read_csv(repo_path(cfg["simulation"]["out"]))
    used = pd.read_csv(repo_path(j["out_dir"]) / "sample.csv")["query_id"]
    sample = calibration_sample(queries, used, c["sizes"], cfg["seed"])
    names = [*j["models"], "random"]
    sample["model"] = assign_lists(sample, names, cfg["seed"])
    sample[["query_id", "tier", "model", "query"]].to_csv(out / "sample.csv", index=False)

    k = j["k"]
    lists = {}
    for model in build_models(cfg):
        if model.name not in j["models"]:
            continue
        model.fit(wines, holdout_ids=test_ids)
        mine = sample[sample["model"] == model.name]
        lists[model.name] = {q: model.recommend(text, k=k)["wine_id"].tolist()
                             for q, text in zip(mine["query_id"], mine["query"])}
    lists["random"] = random_lists(sample["query_id"], wines["wine_id"], k, cfg["seed"])

    llm = llm_module.gemini_from_config(cfg, section="judge")
    v1_sets, v2_items, v2_sets = judge_both(sample, lists, wines.set_index("wine_id"), llm,
                                            j["prompt"], c["prompt_v2"], k)
    v1_sets.to_csv(out / "v1_sets.csv", index=False)
    v2_items.to_csv(out / "v2_items.csv", index=False)
    v2_sets.to_csv(out / "v2_sets.csv", index=False)
    table = comparison(v1_sets, v2_sets)
    table.round(3).to_csv(out / "comparison.csv", index=False)
    log.info("\n%s", table[table["model"] == "all"].round(2).to_string(index=False))
    if not (v1_sets["parsed"].all() and v2_sets["parsed"].all()):
        raise SystemExit("some answers were unusable (quota or format): run again; answers so far are cached")


if __name__ == "__main__":
    import sys
    if "--agree" in sys.argv:
        agree_main()
    elif "--price" in sys.argv:
        price_main()
    elif "--full" in sys.argv:
        full_main()
    else:
        main()

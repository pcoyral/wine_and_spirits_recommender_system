"""Query difficulty tiers (supervisor meeting of 30 Nov 2026; DECISIONS.md
20 Dec 2026). A separate benchmark, `query_set_v1`, written from templates
with a fixed seed (no LLM), 100 queries per tier, one target wine each,
drawn from the held-out test wines:

- easy:   occasion or category only   ("A red wine for a date night")
- medium: one everyday flavour word that is in the target's tasting note
          ("A white wine that tastes of peach"); flavour words are from the
          [everyday] list of data/wine_vocab.txt, so rule 5 holds
- hard:   the target's grape or region  ("A Malbec from Argentina"); the
          only tier exempt from rule 5 (DECISIONS.md)

No query may contain its target's description: a query is rejected if it
shares any run of `leak_ngram` consecutive words with the target's note.

`make tiers` writes data/queries/query_set_v1.csv. `make eval-tiers` scores
every model of the sub-catalogue study on it -> results/tiers.csv:
- lower bound: HR@10 / NDCG@10 of the exact target wine;
- upper bound: HR@10 counting any recommended wine that matches everything
  the query states (colour; + the flavour word in its note; + the grape or
  region), since an easy query has many right answers, not one.
"""
import logging
import re

import numpy as np
import pandas as pd

from sensoryrec.config import load_config, repo_path
from sensoryrec.text import normalise

log = logging.getLogger(__name__)
TIERS = ["easy", "medium", "hard"]


def colour_table(path):
    t = pd.read_csv(path)
    return dict(zip(t["variety"], t["colour"]))


def colour_phrase(colour):
    return {"red": "a red wine", "white": "a white wine", "rosé": "a rosé", "sparkling": "a sparkling wine"}[colour]


def words(text):
    return normalise(text).split()


def shares_ngram(query, note, n):
    """True if the query and the note share a run of n consecutive words."""
    q, d = words(query), words(note)
    grams = {tuple(d[i:i + n]) for i in range(len(d) - n + 1)}
    return any(tuple(q[i:i + n]) in grams for i in range(len(q) - n + 1))


def flavours_in(note, descriptors):
    """The everyday flavour words that appear in the note (whole words)."""
    text = normalise(note)
    return [d for d in descriptors if re.search(rf"\b{re.escape(d)}(?:s|es)?\b", text)]


def place_of(wine):
    """The most specific known place name: region_1, else province."""
    for col in ("region_1", "province"):
        value = wine[col]
        if isinstance(value, str) and value.lower() not in {"unknown", "other", ""}:
            return value
    return None


GENERIC_VARIETY_WORDS = {"blend", "red", "white", "rosé", "rose", "sparkling", "style", "portuguese", "champagne"}


def is_grape(variety):
    """A real grape name, not a category such as "Red Blend" or "Portuguese Red"."""
    return not (set(normalise(variety).replace("-", " ").split()) & GENERIC_VARIETY_WORDS)


def make_query(tier, wine, colour, rng, t):
    """(query, stated attributes) for one wine, or None if the wine cannot
    carry this tier (e.g. no flavour word in its note)."""
    c = colour_phrase(colour)
    if tier == "easy":
        template = t["easy"][rng.integers(len(t["easy"]))]
        occasion = t["occasions"][rng.integers(len(t["occasions"]))]
        return template.format(colour=c, occasion=occasion), {"colour": colour}
    if tier == "medium":
        found = flavours_in(wine["description"], t["descriptors"])
        if not found:
            return None
        flavour = found[rng.integers(len(found))]
        template = t["medium"][rng.integers(len(t["medium"]))]
        return template.format(colour=c, flavour=flavour), {"colour": colour, "flavour": flavour}
    # hard: half grape, half region (by the draw), falling back to the other if missing
    use_grape = rng.random() < 0.5
    place = place_of(wine)
    if not is_grape(wine["variety"]):         # "Red Blend", "Portuguese Red": categories, not grapes
        use_grape = False
    if not use_grape and place is None:
        if not is_grape(wine["variety"]):
            return None
        use_grape = True
    if use_grape:
        template = t["hard_grape"][rng.integers(len(t["hard_grape"]))]
        return template.format(grape=wine["variety"], country=wine["country"]), {"grape": wine["variety"]}
    template = t["hard_region"][rng.integers(len(t["hard_region"]))]
    return template.format(colour=c, place=place), {"colour": colour, "place": place}


def build_query_set(wines, colour_of, t, n_per_tier, seed, leak_ngram):
    """query_set_v1: n_per_tier queries per tier, targets drawn (seeded) from
    `wines` (the test wines) whose variety has a known colour. Returns
    (queries, n_rejected_for_leaks)."""
    rng = np.random.default_rng(seed)
    pool = wines[wines["variety"].map(colour_of).notna()].reset_index(drop=True)
    rows, rejected = [], 0
    for tier in TIERS:
        order = rng.permutation(len(pool))
        made = 0
        for idx in order:
            if made == n_per_tier:
                break
            wine = pool.iloc[idx]
            out = make_query(tier, wine, colour_of[wine["variety"]], rng, t)
            if out is None:
                continue
            query, stated = out
            if shares_ngram(query, wine["description"], leak_ngram):
                rejected += 1
                continue
            rows.append({"query_id": f"{tier}-{made + 1:03d}", "tier": tier, "wine_id": int(wine["wine_id"]),
                         "query": query[0].upper() + query[1:], **{f"stated_{k}": v for k, v in stated.items()}})
            made += 1
        if made < n_per_tier:
            raise SystemExit(f"only {made} {tier} queries could be made from {len(pool)} wines")
    return pd.DataFrame(rows), rejected


def matches(wine, row, colour_of, descriptors):
    """Does a recommended wine match everything the query states?"""
    if isinstance(row.get("stated_colour"), str) and colour_of.get(wine["variety"]) != row["stated_colour"]:
        return False
    if isinstance(row.get("stated_flavour"), str) and row["stated_flavour"] not in flavours_in(
            wine["description"], [row["stated_flavour"]]):
        return False
    if isinstance(row.get("stated_grape"), str) and wine["variety"] != row["stated_grape"]:
        return False
    if isinstance(row.get("stated_place"), str) and row["stated_place"] not in (wine["region_1"], wine["province"]):
        return False
    return True


def tier_rows(model_name, recs, queries, by_id, colour_of, descriptors, k):
    """Lower bound (exact target) and upper bound (any matching wine) per tier."""
    rows = []
    q = queries.reset_index(drop=True)
    for tier in [*TIERS, "all"]:
        idx = q.index if tier == "all" else q.index[q["tier"] == tier]
        if len(idx) == 0:
            continue
        exact = [q.at[i, "wine_id"] in recs[i][:k] for i in idx]
        ndcg = [1 / np.log2(recs[i][:k].index(q.at[i, "wine_id"]) + 2) if e else 0.0 for i, e in zip(idx, exact)]
        upper = [any(matches(by_id.loc[w], q.loc[i], colour_of, descriptors) for w in recs[i][:k]) for i in idx]
        rows.append({"model": model_name, "tier": tier, "n_queries": len(idx),
                     f"hr@{k}_exact": float(np.mean(exact)), f"ndcg@{k}_exact": float(np.mean(ndcg)),
                     f"hr@{k}_attribute_match": float(np.mean(upper))})
    return rows


def build_main():
    """`make tiers`: write data/queries/query_set_v1.csv."""
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    cfg = load_config()
    t = cfg["tiers"]
    processed = repo_path(cfg["paths"]["processed_dir"])
    wines = pd.read_parquet(processed / "wines.parquet")
    test = wines[wines["wine_id"].isin(pd.read_csv(processed / "test_ids.csv")["wine_id"])]
    queries, rejected = build_query_set(test, colour_table(repo_path(t["colours"])), t, t["n_per_tier"],
                                        cfg["seed"], t["leak_ngram"])
    out = repo_path(t["out"])
    out.parent.mkdir(parents=True, exist_ok=True)
    queries.to_csv(out, index=False)
    log.info("%d queries (%s), %d rejected for sharing %d words with their note -> %s", len(queries),
             queries["tier"].value_counts().to_dict(), rejected, t["leak_ngram"], out)


def eval_main():
    """`make eval-tiers`: every model of the sub-catalogue study on query_set_v1."""
    from sensoryrec.recommenders import build_models
    from sensoryrec.subcatalogue import fit_models, subcatalogue_config, subcatalogue_ids
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    cfg = load_config()
    t = cfg["tiers"]
    processed = repo_path(cfg["paths"]["processed_dir"])
    full = pd.read_parquet(processed / "wines.parquet")
    wines = full[full["wine_id"].isin(set(subcatalogue_ids(cfg, full)))].reset_index(drop=True)
    test_ids = pd.read_csv(processed / "test_ids.csv")["wine_id"]
    queries = pd.read_csv(repo_path(t["out"]))
    colour_of = colour_table(repo_path(t["colours"]))
    by_id = wines.set_index("wine_id")
    models = fit_models(build_models(subcatalogue_config(cfg)), wines, test_ids, queries["query"].tolist())
    rows = []
    for m in models:
        recs = [m.recommend(q, k=t["k"])["wine_id"].tolist() for q in queries["query"]]
        rows += tier_rows(m.name, recs, queries, by_id, colour_of, t["descriptors"], t["k"])
    table = pd.DataFrame(rows)
    table.round(4).to_csv(repo_path("results/tiers.csv"), index=False)
    log.info("\n%s", table.round(4).to_string(index=False))


if __name__ == "__main__":
    import sys
    eval_main() if "--eval" in sys.argv else build_main()

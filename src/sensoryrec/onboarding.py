"""Cold start by onboarding questions (student's proposal of 30 Nov 2026,
endorsed by the supervisor; DECISIONS.md 20 Dec 2026).

A new user answers three questions before any history exists:
1. expertise:      beginner / intermediate / advanced
2. style:          red / white / sparkling (also rosé, dessert where the data has them)
3. grape or region (optional): one name, or nothing

The answers become an initial profile vector with the content-based
pipeline: the mean of the (L2-normalised) content vectors of the catalogue
wines that match the style and, if given, the grape or region; if no wine
matches the grape or region, the style alone is used. Recommendations are the
wines closest to that profile (cosine). Expertise does not change the vector:
it decides how the explanations are written (more definitions for
beginners), never the ranking.

Evaluation on simulated users (`make onboarding`, X-Wines; runs on GitHub
with the CF experiment's data): real X-Wines users from the CF sample whose
held-out wine is liked. Each user's answers are derived from their training
history (style = the wine type they liked most; grape = the grape they liked
most; expertise from the number of wines rated: < 10 beginner, 10-29
intermediate, 30+ advanced); the rest of the history is ignored, as for a
new user. Compared with five other ways to start:
- random:            k random wines (seeded); uses no information
- popular_overall:   the most-liked wines of all; asks no question
- popular_in_style:  the most-liked wines of the chosen style
- popular_in_answers: the most-liked wines among those that match all the
                     answers, i.e. the same information as onboarding, ranked
                     by popularity instead of by the content profile
- mix:               the wines that match all the answers, ranked by
                     w * popularity + (1 - w) * closeness to the profile.
                     w = 1 is popular_in_answers. w is chosen by HR on
                     `n_val_users` other users, never on the evaluated ones
Likes are counted in training only, minus the user's own likes, because a new
user has none. Nobody's held-out wine is counted.
Metrics:
- HR@10: the held-out liked wine in the top 10;
- type match / grape match: share of the top 10 that has the held-out
  wine's type / one of its grapes;
- distinct wines: how many different wines the method shows to all users;
- tail share: share of recommendations outside the most-liked wines that hold
  80% of training likes (the CF experiment's long tail).
Two samples: the first `n_users` (50), and `n_users_large`, the evaluated
users of the CF experiment, because with 50 users one hit moves HR by 2 points.
-> results/onboarding.csv, results/onboarding_users.csv (50 users)
-> results/onboarding_large.csv (large sample)
-> results/onboarding_comparison.csv: onboarding and mix minus each other
   method, per user, with a 95% confidence interval
-> results/onboarding_questions.csv: do the questions help? The ranking is always
   popularity and only the questions change (none, style, all answers), so
   the gap is what the questions add; exact McNemar test on fresh users
   (DECISIONS.md, 28 Dec 2026). results/onboarding_fresh.csv: their summary
-> results/onboarding_weight.csv: HR, distinct wines and tail share of every
   weight on the validation users
"""
import ast
import logging
from collections import Counter
from functools import lru_cache

import numpy as np
import pandas as pd
from sklearn.preprocessing import normalize

log = logging.getLogger(__name__)


def expertise_from_count(n_rated):
    return "beginner" if n_rated < 10 else "intermediate" if n_rated < 30 else "advanced"


@lru_cache(maxsize=None)
def grapes_of(value):
    """X-Wines stores grapes as the text of a Python list. Cached: the same
    lists are read again for every new set of answers."""
    if not isinstance(value, str) or not value:
        return []
    return [str(g) for g in ast.literal_eval(value)]


def answers_from_history(liked, n_rated):
    """What a user would answer, from the wines they liked in training
    (a DataFrame with Type and Grapes). Ties are broken alphabetically."""
    types = Counter(liked["Type"].dropna())
    grapes = Counter(g for value in liked["Grapes"] for g in grapes_of(value))
    pick = lambda c: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if c else None  # noqa: E731
    return {"expertise": expertise_from_count(n_rated), "style": pick(types), "grape_or_region": pick(grapes)}


def matching_mask(wines, style, grape_or_region):
    """Catalogue wines that match the answers; falls back to the style alone
    when nothing matches the grape or region (and to every wine if the style
    is unknown). Returns (boolean mask, which rule was used)."""
    by_style = (wines["Type"] == style).to_numpy() if style else np.ones(len(wines), dtype=bool)
    if grape_or_region:
        name = grape_or_region.lower()
        has_grape = wines["Grapes"].map(lambda v: name in [g.lower() for g in grapes_of(v)]).to_numpy()
        in_region = (wines["RegionName"].fillna("").str.lower() == name).to_numpy()
        both = by_style & (has_grape | in_region)
        if both.any():
            return both, "style + grape or region"
    if by_style.any():
        return by_style, "style only"
    return np.ones(len(wines), dtype=bool), "no match: all wines"


def profile_vector(vectors, mask):
    """Mean of the matching wines' content vectors, scaled to length 1.
    vectors: wines x features (dense or sparse), rows L2-normalised."""
    mean = np.asarray(vectors[np.flatnonzero(mask)].mean(axis=0)).ravel()
    norm = np.linalg.norm(mean)
    return mean / norm if norm > 0 else mean


def recommend_from_profile(vectors, profile, k, exclude=()):
    """Top k wine positions by cosine with the profile (ties by position)."""
    scores = np.asarray(vectors @ profile).ravel().astype(np.float64)
    scores[list(exclude)] = -np.inf
    return np.argsort(-scores, kind="stable")[:k].tolist()


def popular_wines(like_counts, mask, k):
    """The k most-liked wine positions inside the mask (ties by position)."""
    allowed = np.flatnonzero(mask)
    return allowed[np.argsort(-like_counts[allowed], kind="stable")[:k]].tolist()


def unit_range(x):
    """Stretch the values to 0-1 so two scores can be added (all equal -> 0)."""
    span = x.max() - x.min()
    return (x - x.min()) / span if span > 0 else np.zeros(len(x))


def mixed_wines(likes, closeness, candidates, weight, k):
    """Top k of the candidates by weight * popularity + (1 - weight) *
    closeness to the profile. likes and closeness: one value per candidate.
    Popularity is log(1 + likes): likes are so uneven that one very popular
    wine would push all the others to almost 0. The log keeps the order, so
    weight 1 is exactly the popularity ranking (ties by position)."""
    score = weight * unit_range(np.log1p(likes)) + (1 - weight) * unit_range(closeness)
    return candidates[np.argsort(-score, kind="stable")[:k]].tolist()


def compare_methods(per_user, method="onboarding"):
    """One method minus each other method on the same users (paired): the mean
    difference per metric and its 95% interval, mean +- 1.96 standard errors."""
    rows = []
    wide = per_user.astype({"hit": float}).pivot(index="user", columns="method",
                                                 values=["hit", "type_match", "grape_match"])
    for metric in ["hit", "type_match", "grape_match"]:
        for other in wide[metric].columns.drop(method):
            diff = wide[metric][method] - wide[metric][other]
            half = 1.96 * diff.std(ddof=1) / np.sqrt(len(diff))
            rows.append({"method": method, "minus": other, "metric": metric, "n_users": len(diff),
                         "mean_diff": diff.mean(), "ci_low": diff.mean() - half, "ci_high": diff.mean() + half})
    return pd.DataFrame(rows)


def question_tests(per_user, sample, k, baseline="popular_overall"):
    """Each questionnaire method against plain popularity, on exact hits."""
    from sensoryrec.xwines_cf import paired_hit_test

    rows = per_user.rename(columns={"method": "model"}).assign(k=k)
    out = []
    for m in ["popular_in_answers", "popular_in_style", "onboarding"]:
        r = paired_hit_test(rows, m, baseline, k)
        out.append({"sample": sample, "method": m, "baseline": baseline,
                    **{key.replace(m, "method").replace(baseline, "baseline"): v for key, v in r.items()}})
    return pd.DataFrame(out)


def likes_without(like_counts, own_likes):
    """The likes as they were before this user arrived."""
    counts = like_counts.copy()
    counts[own_likes] -= 1
    return counts


def candidates_for(user, wines, vectors, cache):
    """(positions of the wines that match the answers, their closeness to the
    profile); the same answers always give the same result, so it is cached."""
    answers = (user["style"], user["grape_or_region"])
    if answers not in cache:
        mask, _ = matching_mask(wines, *answers)
        positions = np.flatnonzero(mask)
        cache[answers] = (positions, np.asarray(vectors[positions] @ profile_vector(vectors, mask)).ravel())
    return cache[answers]


def choose_mix_weight(users, wines, vectors, k, like_counts, weights, tail):
    """HR@k, distinct wines and tail share of every weight on validation users.
    The best HR wins; ties go to the smaller weight (more content), the same
    rule as the X-Wines hybrid. Returns (weight, table)."""
    cache, hits, shown = {}, {w: 0 for w in weights}, {w: [] for w in weights}
    for u in users:
        candidates, closeness = candidates_for(u, wines, vectors, cache)
        likes = likes_without(like_counts, u["own_likes"])[candidates]
        for w in weights:
            rec = mixed_wines(likes, closeness, candidates, w, k)
            hits[w] += u["target"] in rec
            shown[w] += rec
    table = pd.DataFrame([{"weight": w, "hr_at_k": hits[w] / len(users), "distinct_wines": len(set(shown[w])),
                           "tail_share": float(tail[shown[w]].mean()), "k": k, "n_val_users": len(users)}
                          for w in weights])
    best = table.sort_values(["hr_at_k", "weight"], ascending=[False, True]).iloc[0]["weight"]
    return float(best), table


def evaluate_users(users, wines, vectors, k, seed, like_counts, mix_weight, tail):
    """users: rows with answers, the held-out target position and the positions
    of the user's own training likes (`own_likes`). like_counts: training likes
    per wine; tail: True for the long-tail wines. Returns (per-user rows,
    summary per method)."""
    rng = np.random.default_rng(seed)
    types = wines["Type"].to_numpy()
    grapes = [set(grapes_of(v)) for v in wines["Grapes"]]
    rows, shown, cache, mix_cache = [], {}, {}, {}
    for u in users:
        answers = (u["style"], u["grape_or_region"])
        if answers not in cache:             # same answers, same profile and same masks
            mask, rule = matching_mask(wines, *answers)
            style_mask, _ = matching_mask(wines, u["style"], None)
            cache[answers] = (mask, rule, style_mask,
                              recommend_from_profile(vectors, profile_vector(vectors, mask), k))
        mask, rule, style_mask, from_profile = cache[answers]
        counts = likes_without(like_counts, u["own_likes"])
        candidates, closeness = candidates_for(u, wines, vectors, mix_cache)
        recs = {"onboarding": from_profile,
                "random": rng.choice(len(wines), size=k, replace=False).tolist(),
                "popular_overall": popular_wines(counts, np.ones(len(wines), dtype=bool), k),
                "popular_in_style": popular_wines(counts, style_mask, k),
                "popular_in_answers": popular_wines(counts, mask, k),
                "mix": mixed_wines(counts[candidates], closeness, candidates, mix_weight, k)}
        t = u["target"]
        for method, rec in recs.items():
            shown.setdefault(method, []).extend(rec)
            rows.append({"user": u["user"], "method": method, "expertise": u["expertise"], "style": u["style"],
                         "grape_or_region": u["grape_or_region"], "rule": rule if method in ("onboarding", "popular_in_answers", "mix") else "",
                         "hit": t in rec,
                         "type_match": float(np.mean([types[i] == types[t] for i in rec])),
                         "grape_match": float(np.mean([bool(grapes[i] & grapes[t]) for i in rec]))})
    per_user = pd.DataFrame(rows)
    summary = per_user.groupby("method", sort=False).agg(
        n_users=("user", "size"), hr_at_k=("hit", "mean"), type_match=("type_match", "mean"),
        grape_match=("grape_match", "mean")).reset_index().assign(k=k)
    summary["distinct_wines"] = summary["method"].map(lambda m: len(set(shown[m])))
    summary["tail_share"] = summary["method"].map(lambda m: float(tail[shown[m]].mean()))
    return per_user, summary


def main():
    from scipy import sparse
    from sensoryrec.config import load_config, repo_path
    from sensoryrec.xwines import find_files
    from sensoryrec.xwines_cf import Content, head_items, leave_last_out, read_sampled, wine_text
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    cfg = load_config()
    c, o = cfg["xwines_cf"], cfg["onboarding"]
    wines_path, ratings_path = find_files(repo_path(cfg["xwines"]["dir"]))
    wines = pd.read_csv(wines_path, usecols=["WineID", "Type", "Grapes", "Harmonize", "Body", "Acidity",
                                             "Country", "RegionName"])
    ratings = read_sampled(ratings_path, c["min_ratings"], c["n_users"], cfg["seed"])
    train, test = leave_last_out(ratings)
    test = test[test["Rating"] >= c["like_threshold"]]
    pos = {w: i for i, w in enumerate(wines["WineID"])}
    vectors = normalize(Content().fit(sparse.csr_matrix((1, len(wines))), wine_text(wines)).V)   # attribute TF-IDF
    liked = train[train["Rating"] >= c["like_threshold"]]
    like_counts = np.bincount(liked["WineID"].map(pos), minlength=len(wines))
    n_rated = train["UserID"].value_counts()
    likes_of = liked.groupby("UserID")["WineID"].apply(lambda w: [pos[i] for i in w]).to_dict()

    def simulated_users(sample):
        users = []
        for r in sample.itertuples():
            own = likes_of.get(r.UserID, [])
            users.append({"user": int(r.UserID), "target": pos[r.WineID], "own_likes": own,
                          **answers_from_history(wines.iloc[own], int(n_rated[r.UserID]))})
        return users

    tail = np.ones(len(wines), dtype=bool)
    tail[list(head_items(like_counts, c["head_share"]))] = False
    samples = {name: test.sample(n=min(n, len(test)), random_state=cfg["seed"])
               for n, name in [(o["n_users"], "onboarding"), (o["n_users_large"], "onboarding_large")]}
    evaluated = set().union(*(s["UserID"] for s in samples.values()))
    others = test[~test["UserID"].isin(evaluated)]
    validation = others.sample(n=min(o["n_val_users"], len(others)), random_state=cfg["seed"])
    weight, weights = choose_mix_weight(simulated_users(validation), wines, vectors, o["k"], like_counts,
                                        o["mix_weights"], tail)
    weights.round(4).to_csv(repo_path("results/onboarding_weight.csv"), index=False)
    log.info("mix weight chosen on validation users: %s\n%s", weight, weights.round(4).to_string(index=False))

    comparisons, questions = [], []
    for name, sample in samples.items():
        per_user, summary = evaluate_users(simulated_users(sample), wines, vectors, o["k"], cfg["seed"], like_counts,
                                           weight, tail)
        if name == "onboarding":
            per_user.to_csv(repo_path("results/onboarding_users.csv"), index=False)
        summary.round(4).to_csv(repo_path(f"results/{name}.csv"), index=False)
        comparisons += [compare_methods(per_user, m) for m in ("onboarding", "mix")]
        log.info("\n%s", summary.round(4).to_string(index=False))
    questions.append(question_tests(per_user, "evaluated", o["k"]))      # per_user: the large sample, last in the loop

    # Fresh users: outside both evaluated samples. The weight's validation users
    # are included, because no method compared here uses the weight.
    per_fresh, summary = evaluate_users(simulated_users(others), wines, vectors, o["k"], cfg["seed"], like_counts,
                                        weight, tail)
    summary.round(4).to_csv(repo_path("results/onboarding_fresh.csv"), index=False)
    questions.insert(0, question_tests(per_fresh, "fresh", o["k"]))
    questions = pd.concat(questions).round(6)
    questions.to_csv(repo_path("results/onboarding_questions.csv"), index=False)
    log.info("\n%s\n\n%s", summary.round(4).to_string(index=False), questions.to_string(index=False))
    pd.concat(comparisons).round(4).to_csv(repo_path("results/onboarding_comparison.csv"), index=False)

if __name__ == "__main__":
    main()

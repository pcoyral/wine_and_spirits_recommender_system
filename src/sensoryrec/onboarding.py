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
new user. Compared with a random cold start (k random wines, seeded):
- HR@10: the held-out liked wine in the top 10;
- type match / grape match: share of the top 10 that has the held-out
  wine's type / one of its grapes.
-> results/onboarding.csv, results/onboarding_users.csv
"""
import ast
import logging
from collections import Counter

import numpy as np
import pandas as pd
from sklearn.preprocessing import normalize

log = logging.getLogger(__name__)


def expertise_from_count(n_rated):
    return "beginner" if n_rated < 10 else "intermediate" if n_rated < 30 else "advanced"


def grapes_of(value):
    """X-Wines stores grapes as the text of a Python list."""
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


def evaluate_users(users, wines, vectors, k, seed):
    """users: rows with answers and the held-out target position.
    Returns (per-user rows, summary per method)."""
    rng = np.random.default_rng(seed)
    types = wines["Type"].to_numpy()
    grapes = [set(grapes_of(v)) for v in wines["Grapes"]]
    rows = []
    for u in users:
        mask, rule = matching_mask(wines, u["style"], u["grape_or_region"])
        recs = {"onboarding": recommend_from_profile(vectors, profile_vector(vectors, mask), k),
                "random": rng.choice(len(wines), size=k, replace=False).tolist()}
        t = u["target"]
        for method, rec in recs.items():
            rows.append({"user": u["user"], "method": method, "expertise": u["expertise"], "style": u["style"],
                         "grape_or_region": u["grape_or_region"], "rule": rule if method == "onboarding" else "",
                         "hit": t in rec,
                         "type_match": float(np.mean([types[i] == types[t] for i in rec])),
                         "grape_match": float(np.mean([bool(grapes[i] & grapes[t]) for i in rec]))})
    per_user = pd.DataFrame(rows)
    summary = per_user.groupby("method", sort=False).agg(
        n_users=("user", "size"), hr_at_k=("hit", "mean"), type_match=("type_match", "mean"),
        grape_match=("grape_match", "mean")).reset_index().assign(k=k)
    return per_user, summary


def main():
    from scipy import sparse
    from sensoryrec.config import load_config, repo_path
    from sensoryrec.xwines import find_files
    from sensoryrec.xwines_cf import Content, leave_last_out, read_sampled, wine_text
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    cfg = load_config()
    c, o = cfg["xwines_cf"], cfg["onboarding"]
    wines_path, ratings_path = find_files(repo_path(cfg["xwines"]["dir"]))
    wines = pd.read_csv(wines_path, usecols=["WineID", "Type", "Grapes", "Harmonize", "Body", "Acidity",
                                             "Country", "RegionName"])
    ratings = read_sampled(ratings_path, c["min_ratings"], c["n_users"], cfg["seed"])
    train, test = leave_last_out(ratings)
    test = test[test["Rating"] >= c["like_threshold"]].sample(n=o["n_users"], random_state=cfg["seed"])
    pos = {w: i for i, w in enumerate(wines["WineID"])}
    vectors = Content().fit(sparse.csr_matrix((1, len(wines))), wine_text(wines)).V   # attribute TF-IDF, L2-normalised
    by_id = wines.set_index("WineID")
    users = []
    for r in test.itertuples():
        history = train[train["UserID"] == r.UserID]
        liked = by_id.loc[history.loc[history["Rating"] >= c["like_threshold"], "WineID"]]
        users.append({"user": int(r.UserID), "target": pos[r.WineID],
                      **answers_from_history(liked, len(history))})
    per_user, summary = evaluate_users(users, wines, normalize(vectors), o["k"], cfg["seed"])
    per_user.to_csv(repo_path("results/onboarding_users.csv"), index=False)
    summary.round(4).to_csv(repo_path("results/onboarding.csv"), index=False)
    log.info("\n%s", summary.round(4).to_string(index=False))


if __name__ == "__main__":
    main()

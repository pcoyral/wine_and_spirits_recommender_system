"""Why does TF-IDF beat the embedding models? (supervisor meeting of
30 Nov 2026). `make embedding-diagnosis` checks four explanations on the
10,000-wine sub-catalogue and the 200 held-out test requests, the setting of
results/subcatalogue/. It changes no model and writes only to
results/diagnosis/ (the main results are not overwritten):

1. Truncation: does a tasting note exceed the model's input limit?
   token_lengths.csv: per model, the length of every note in that model's own
   tokens (special tokens included) against the limit the model actually
   applies (sentence-transformers' max_seq_length). Gemini's tokenizer is not
   public: its limit (2,048 tokens, Google's model page) is compared with the
   longest count of the local tokenizers, marked as a proxy.
2. Normalisation: are the vectors unit length when they are compared?
   normalization.csv: norms of the raw encoder output and of the stored note
   vectors and query vectors that the recommender actually uses.
3. Shared words: the test requests were written from their target note. If
   TF-IDF wins mainly where a request repeats words of its note, its lead is
   word matching, not understanding. overlap_hr.csv: HR@10 and NDCG@10 per
   model in three equal-size groups of requests by text.overlap_share.
4. Sensitivity: does another embedding model change the picture?
   sensitivity.csv: HR@10 and NDCG@10 of every model plus the extra models of
   config `diagnosis.extra_models` (exact revision logged).
"""
import copy
import logging

import numpy as np
import pandas as pd

from sensoryrec import metrics
from sensoryrec.config import load_config, repo_path
from sensoryrec.evaluate import load_queries
from sensoryrec.recommenders import build_models
from sensoryrec.subcatalogue import fit_models, subcatalogue_config, subcatalogue_ids
from sensoryrec.text import overlap_share

log = logging.getLogger(__name__)


def length_summary(counts, limit, model, note=""):
    """One row: the distribution of note lengths (tokens) against a limit."""
    c = np.asarray(counts)
    return {"model": model, "n_notes": len(c), "mean_tokens": c.mean(), "p50": np.percentile(c, 50),
            "p95": np.percentile(c, 95), "p99": np.percentile(c, 99), "max_tokens": int(c.max()),
            "limit": limit, "pct_truncated": float((c > limit).mean() * 100), "note": note}


def token_counts(tokenizer, texts, batch=1000):
    """Number of tokens of each text, special tokens included, never cut."""
    counts = []
    for start in range(0, len(texts), batch):
        enc = tokenizer(texts[start:start + batch], add_special_tokens=True, truncation=False)
        counts += [len(ids) for ids in enc["input_ids"]]
    return counts


def norm_row(model, what, vectors):
    n = np.linalg.norm(np.asarray(vectors, dtype=np.float64), axis=1)
    return {"model": model, "vectors": what, "n": len(n), "min_norm": n.min(), "max_norm": n.max(),
            "mean_norm": n.mean()}


def overlap_groups(shares, n_groups=3):
    """Equal-size groups (low / medium / high) by overlap share; ties are
    broken by position so the groups are always the same."""
    order = pd.Series(shares).rank(method="first")
    labels = ["low", "medium", "high"] if n_groups == 3 else [f"g{i + 1}" for i in range(n_groups)]
    return pd.qcut(order, n_groups, labels=labels).astype(str).tolist()


def accuracy_by_group(recs, targets, groups, model, k):
    rows = []
    frame = pd.DataFrame({"recs": recs, "target": targets, "group": groups})
    for g, part in [*frame.groupby("group", sort=False), ("all", frame)]:
        rows.append({"model": model, "overlap_group": g, "n_queries": len(part),
                     f"hr@{k}": metrics.hit_rate_at_k(part["recs"].tolist(), part["target"].tolist(), k),
                     f"ndcg@{k}": metrics.ndcg_at_k(part["recs"].tolist(), part["target"].tolist(), k)})
    return rows


def resolved_revision(name, revision):
    """The exact model version: the pinned one, else the hub's current commit."""
    if revision:
        return revision
    from huggingface_hub import model_info
    return model_info(name).sha


def main():
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    cfg = load_config()
    d = cfg["diagnosis"]
    out = repo_path(d["out_dir"])
    out.mkdir(parents=True, exist_ok=True)
    processed = repo_path(cfg["paths"]["processed_dir"])
    full = pd.read_parquet(processed / "wines.parquet")
    wines = full[full["wine_id"].isin(set(subcatalogue_ids(cfg, full)))].reset_index(drop=True)
    test_split = pd.read_csv(processed / "test_ids.csv")
    queries = load_queries(cfg, "test", test_split).reset_index(drop=True)

    # the main comparison's models plus the extra ones, in the sub-catalogue setting
    scfg = subcatalogue_config(cfg)
    extras = []
    for m in d["extra_models"]:
        m = copy.deepcopy(m)
        m["revision"] = resolved_revision(m["model"], m.get("revision"))
        extras.append(m)
    scfg["extra_embedding_models"] = [*scfg.get("extra_embedding_models", []), *extras]
    pd.DataFrame([{"model": m["name"], "hub_model": m["model"], "revision": m["revision"]} for m in extras]
                 ).to_csv(out / "extra_model_revisions.csv", index=False)
    models = fit_models(build_models(scfg), wines, test_split["wine_id"], queries["query"].tolist())
    notes = wines["description"].tolist()

    # 1. truncation
    lengths, local_max = [], 0
    for m in models:
        if not hasattr(m, "embeddings"):
            continue
        enc = m.encoder()                          # loaded even if the notes came from the cache
        if not hasattr(enc, "tokenizer"):          # Gemini: no local tokenizer
            continue
        counts = token_counts(enc.tokenizer, notes)
        local_max = max(local_max, max(counts))
        lengths.append(length_summary(counts, enc.max_seq_length, m.name))
    if any(m.name == "semantic_gemini" for m in models):
        lengths.append({"model": "semantic_gemini", "n_notes": len(notes), "max_tokens": local_max,
                        "limit": d["gemini_input_tokens"],
                        "pct_truncated": 0.0 if local_max <= d["gemini_input_tokens"] else float("nan"),
                        "note": "proxy: longest count of the local tokenizers; Gemini's tokenizer is not public"})
    pd.DataFrame(lengths).round(2).to_csv(out / "token_lengths.csv", index=False)

    # 2. normalisation
    norms = []
    sample = notes[:200]
    for m in models:
        if not hasattr(m, "embeddings"):
            continue
        enc = m.encoder()
        if hasattr(enc, "tokenizer"):              # raw output, before our unit_vectors()
            norms.append(norm_row(m.name, "raw encoder output (200 notes)", enc.encode(sample)))
        norms.append(norm_row(m.name, "stored note vectors", m.embeddings))
        norms.append(norm_row(m.name, "query vectors used",
                              m.encode_queries([m.query_prefix + q for q in queries["query"]])))
    pd.DataFrame(norms).round(6).to_csv(out / "normalization.csv", index=False)

    # 3 + 4. shared words and sensitivity (same top-k lists)
    k = d["k"]
    by_id = wines.set_index("wine_id")["description"]
    shares = [overlap_share(q, by_id[w]) for q, w in zip(queries["query"], queries["wine_id"])]
    groups = overlap_groups(shares)
    pd.DataFrame({"wine_id": queries["wine_id"], "overlap_share": shares, "overlap_group": groups}
                 ).round(4).to_csv(out / "query_overlap.csv", index=False)
    rows = []
    for m in models:
        recs = [m.recommend(q, k=k)["wine_id"].tolist() for q in queries["query"]]
        rows += accuracy_by_group(recs, queries["wine_id"].tolist(), groups, m.name, k)
    by_group = pd.DataFrame(rows)
    by_group.round(4).to_csv(out / "overlap_hr.csv", index=False)
    by_group[by_group["overlap_group"] == "all"].drop(columns="overlap_group").round(4).to_csv(
        out / "sensitivity.csv", index=False)
    log.info("\n%s", pd.DataFrame(lengths).round(2).to_string(index=False))
    log.info("\n%s", pd.DataFrame(norms).round(4).to_string(index=False))
    log.info("\n%s", by_group.round(4).to_string(index=False))


if __name__ == "__main__":
    main()

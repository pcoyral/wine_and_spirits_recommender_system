"""Faithfulness of the chat's explanations, from the hand labels
(`make faithfulness-summary`; DECISIONS.md, 19 and 28 Nov 2026).

Reads the student's labels (data/faithfulness_filled.csv) and, if present,
the second annotator's (an LLM from another family than Gemini,
data/faithfulness_llm.csv). Writes:
- results/faithfulness_summary.csv    share of yes / partly / no per annotator
- results/faithfulness_agreement.csv  student vs LLM: exact agreement, Cohen's kappa
The student's row is the thesis figure; the LLM row is never reported as
human validation.
"""
import logging

import pandas as pd

from sensoryrec.config import load_config, repo_path

log = logging.getLogger(__name__)
LABELS = ["yes", "partly", "no"]
COLUMN = "faithful_yes_partly_no"


def read_labels(path):
    """case -> label, keeping only labelled rows; any other word is an error."""
    sheet = pd.read_csv(path, dtype={COLUMN: str})
    labels = sheet[COLUMN].fillna("").str.strip().str.lower()
    wrong = sorted(set(labels) - set(LABELS) - {""})
    if wrong:
        raise ValueError(f"{path}: labels must be yes, partly or no, found {wrong}")
    return pd.Series(labels.values, index=sheet["case"])[labels.values != ""]


def rates(labels, annotator):
    """n labelled and the percentage of each label."""
    row = {"annotator": annotator, "n": len(labels)}
    for label in LABELS:
        row[f"pct_{label}"] = (labels == label).mean() * 100 if len(labels) else float("nan")
    return row


def cohen_kappa(a, b):
    """Agreement beyond chance between two label lists of equal length:
    (observed - expected) / (1 - expected); 1 = perfect, 0 = chance."""
    observed = (a == b).mean()
    expected = sum((a == label).mean() * (b == label).mean() for label in LABELS)
    return float("nan") if expected == 1 else (observed - expected) / (1 - expected)


def agreement(a, b):
    """Student vs second annotator on the cases both labelled."""
    both = pd.concat([a.rename("a"), b.rename("b")], axis=1, join="inner")
    if both.empty:
        raise ValueError("no case was labelled by both")
    return {"n": len(both), "pct_exact": (both["a"] == both["b"]).mean() * 100,
            "cohen_kappa": cohen_kappa(both["a"], both["b"])}


def sheet_checks(path):
    """Automatic checks of one explanation sheet: fallbacks and the share of
    quotes found word for word in the notes."""
    sheet = pd.read_csv(path)
    quotes, found = int(sheet["quotes"].sum()), int(sheet["quotes_found_in_notes"].sum())
    return {"n": len(sheet), "fallbacks": int((sheet["source"] != "llm").sum()), "quotes": quotes,
            "quotes_found": found, "pct_quotes_found": found / quotes * 100 if quotes else float("nan")}


def compare_versions(r, v1_labels, v2_labels):
    """One row per prompt version: the four numbers of the switch rule
    (DECISIONS.md, 28 Nov 2026)."""
    rows = []
    for version, sheet, labels in (("prompt", r["faithfulness_out"], v1_labels),
                                   ("prompt_v2", r["faithfulness_v2_out"], v2_labels)):
        rate = rates(labels, "second_llm")
        rows.append({"version": version, "pct_yes": rate["pct_yes"], "pct_no": rate["pct_no"],
                     **sheet_checks(repo_path(sheet))})
    return pd.DataFrame(rows)


def main():
    import argparse
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    parser = argparse.ArgumentParser(description="faithfulness rate from the labels")
    parser.add_argument("--v2", action="store_true", help="the explanations written with rag.prompt_v2")
    args = parser.parse_args()
    r = load_config()["rag"]
    if args.v2:     # only the second LLM has labelled v2 so far -> results/faithfulness_summary_v2.csv
        labels = read_labels(repo_path(r["faithfulness_v2_llm"]))
        pd.DataFrame([rates(labels, "second_llm")]).round(1).to_csv(
            repo_path("results/faithfulness_summary_v2.csv"), index=False)
        log.info("%s", rates(labels, "second_llm"))
        both = compare_versions(r, read_labels(repo_path(r["faithfulness_llm"])), labels)
        both.round(2).to_csv(repo_path("results/faithfulness_v1_vs_v2.csv"), index=False)
        log.info("\n%s", both.round(2).to_string(index=False))
        return
    annotators = {"student": read_labels(repo_path(r["faithfulness_filled"]))}
    llm_path = repo_path(r["faithfulness_llm"])
    if llm_path.exists():
        annotators["second_llm"] = read_labels(llm_path)
    annotators = {name: labels for name, labels in annotators.items() if len(labels)}   # skip an empty sheet
    if not annotators:
        raise SystemExit("No labels yet: fill data/faithfulness_filled.csv (or add data/faithfulness_llm.csv).")
    rows = [rates(labels, name) for name, labels in annotators.items()]
    if len(annotators) == 2:
        agree = agreement(annotators["student"], annotators["second_llm"])
        pd.DataFrame([agree]).round(3).to_csv(repo_path("results/faithfulness_agreement.csv"), index=False)
        log.info("agreement: %s", agree)
    pd.DataFrame(rows).round(1).to_csv(repo_path("results/faithfulness_summary.csv"), index=False)
    log.info("%s", rows)


if __name__ == "__main__":
    main()

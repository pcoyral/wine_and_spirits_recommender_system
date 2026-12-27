# LLM judge: rubric changelog

Every change to the judge's rubric, with its date, its reason and what it was
tested on. The judge only scores lists the models have already produced; it
never ranks (CLAUDE.md rule 2). Model, temperature and prompts are in
`config.yaml`, section `judge`.

## v1 — 16 Nov 2026 (used for results/judge/)

- One 1–5 relevance score per wine and one for the set; an occasion score
  for complex requests.
- Anchors: 5 = "matches every wish in the request", 4 = "matches the main
  wishes, misses a minor one", 3 = partly, 2 = a small part, 1 = no match.
- Run on 150 simulated requests (50 per tier) × 5 models + random.

## v2 — 20 Dec 2026 (calibrated first, then applied to the 150 requests on 22 Dec)

**Disclosure for the thesis:** v2 was written **after** the v1 results had
been seen. The supervisor (30 Nov 2026) noted that the v1 means were low
because a 5 required every wish to be met; the score distributions confirm
it: no model received a 5 on more than 2.67% of its sets
(`results/score_distribution.csv`). To keep this from being a tuning of the
metric to the results:

1. v2 is calibrated on a **separate sample**: 100 simulated requests that
   were not among the 150 judged under v1, balanced over the three tiers,
   seeded (`results/judge/calibration/sample.csv`).
2. The **same 100 sets** are scored under v1 and v2, and both are reported
   side by side (`results/judge/calibration/comparison.csv`).
3. v1 and all its results are kept unchanged.
4. v2 is applied to the 150 requests only after the student's approval, and
   both versions are then reported.

**What changed**

| | v1 | v2 |
|---|---|---|
| Scores | one relevance score | three: relevance, query fit, price fit |
| Top anchor | "matches every wish" | "the right kind of wine and nothing contradicts a main wish" / "most wishes supported, none contradicted": a 5 does not need a perfect match |
| Anchors | 1–5 described loosely | explicit anchors at 1, 3 and 5; 2 and 4 lie between |
| Unconfirmable wish | "neither a match nor a mismatch" | "counts as half met" |
| Price | mixed into relevance | its own score; null when no budget is stated or the price is unknown |
| Set score | "how useful together" | the same three scales; 5 = most wines are good answers, 3 = one or two, 1 = none |

**Known limitation.** The judge (Gemini Flash-Lite) and one of the compared
models (Gemini embeddings) come from the same provider, so the judge could
favour that model's lists. Gemini embeddings are not in the judged lists so
far (v1 and the calibration use the full-catalogue models), and a second
judge from another model family scores a subset of the calibration sets
before v2 is applied.

**Calibration result** (20 Dec 2026; no numbers are written here by hand):
- v1 next to v2 on the same 100 sets: `results/judge/calibration/comparison.csv`
  (`make judge-calibrate`, run 50607275598; every answer parsed).
- Second judge from another model family (Claude), blind to the model and
  to Gemini's scores, on 30 of the 100 sets (5 per list):
  `data/judge_v2_second_judge.csv`, agreement per dimension in
  `results/judge/calibration/second_judge_agreement.csv`
  (`make judge-calibrate-agree`). Caveat: this annotator also wrote the
  project's code, so it is independent of Gemini but not of the project.
- **Status:** approved by the student on 20 Dec 2026 and applied to the
  150-request study (`make judge-v2`, finished 22 Dec 2026). Results:
  `results/judge/v2/` (`v1_vs_v2.csv`, `summary.csv`, `sets.csv`, `items.csv`).
- **Hand labels:** the student scores the same 30 sets as the second judge,
  blind, in `data/judge_v2_hand_labels.xlsx` (`make hand-sheet`); agreement
  goes to `results/judge/calibration/hand_agreement.csv` (`make hand-agree`).
  Not scored yet.

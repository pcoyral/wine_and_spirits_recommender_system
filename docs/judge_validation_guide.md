# Hand labels for the LLM judge

There are two sheets. **Do rubric v2 first**: it is the rubric the results now
rest on.

| Sheet | Rubric | Compare with |
|---|---|---|
| `data/judge_v2_hand_labels.xlsx` | v2: relevance, query fit, price fit | `make hand-agree` |
| `data/judge_validation_filled.csv` | v1: one score | `make judge-agree` |

## Rubric v2: `data/judge_v2_hand_labels.xlsx`

30 requests, each with 5 wines. Fill the three yellow cells per case, for the
five wines together. The rubric and the steps are on the second tab, and a
reminder appears when you select a yellow cell. Choose `n/a` for price fit when
the request states no budget.

- The 30 sets are the ones the second judge scored, 5 from each of the five
  models and the random baseline, so three scorers can be compared on the same
  sets. They come from the calibration sample, not from the 150 requests.
- The sheet is blind. Before you finish, do not open
  `data/judge_v2_second_judge.csv` or anything in `results/judge/`.
- `make hand-agree` writes `results/judge/calibration/hand_agreement.csv`:
  you vs the LLM judge, you vs the second judge, and the second judge vs the
  LLM judge. It works on a partly filled sheet and reports half-filled cases.
- `make hand-sheet` rebuilds the empty sheet; it refuses to overwrite scores.

---

# Rubric v1: how to score the 30 judge validation cases

The LLM judge (Gemini, `gemini-3.1-flash-lite`, temperature 0) gave every
recommended set a relevance score from 1 to 5 (`results/judge/sets.csv`).
This check asks whether a person scoring the same sets with the same rubric
agrees with it. `make judge-agree` then writes the agreement (exact match,
within one point, Spearman) to `results/judge/agreement.csv`.

**Where to write:** `data/judge_validation_filled.csv`, column
`your_set_relevance_1_to_5` (a whole number 1–5). The `note` column is
optional: a few words on why, useful in the defence. The sheet is blind:
the model behind each set is in `results/judge/validation_key.csv`; do not
open that file before you finish.

## The rubric (the judge's own, from `config.yaml`, section `judge`)

Each wine:

| Score | Meaning |
|---|---|
| 5 | matches every wish in the request |
| 4 | matches the main wishes, misses a minor one |
| 3 | partly matches: right kind of wine but several wishes missed, or the reverse |
| 2 | matches only a small part of the request |
| 1 | does not match (wrong kind of wine, or contradicts a wish) |

The set (the number you write): **how useful the 5 wines are together as an
answer to the request**, 1–5.

Judge only from what the sheet shows (note, variety, country, price). A wish
the information cannot confirm is neither a match nor a mismatch.

## A procedure that keeps you consistent

The judge was not given these steps; they are a way to apply its rubric the
same way 30 times.

1. **List the wishes.** Read the request and write down each thing it asks
   for: colour or style (red, white, rosé, sparkling), sweetness, body
   (light, rich), flavours (fruity, spicy), occasion or food (dessert,
   barbecue), budget. Mark the one or two that matter most: usually the kind
   of wine and the occasion.
2. **Score each wine in your head** with the table above. Check the wishes
   one by one against the note, the variety and the price.
   - Words in the note count when they say the same thing in expert words:
     "off-dry", "honeyed", "residual sugar" mean sweet-ish; "crisp",
     "bone-dry" mean not sweet.
   - Price: a stated budget is a hard wish. Over budget = a mismatch.
   - A contradiction is worse than a gap: a dry wine for "sweet" is a 1 or
     2; a note that simply does not mention sweetness is a 3 at worst.
3. **Score the set.** Ask: if this were my friend's question and I handed
   them these five, how well would it serve them?
   - Most wines at 4–5 and none contradicting a main wish → 5.
   - Most at 4–5, one weak or off wine → 4.
   - A mix, about half useful → 3.
   - One or two useful, the rest off → 2.
   - Nothing useful, or the main wish contradicted throughout → 1.
4. **Write it down and move on.** Do not go back to change earlier scores
   after seeing later cases, unless you misread a request.

Time: about 1–2 minutes a case, 45 minutes in all.

## Using an LLM instead: what it does and does not show

`docs/judge_validation_llm_prompt.md` has a prompt with all 30 cases, asking
an LLM to act as a sommelier and score them with the same rubric.

- What it shows: whether **two LLM judges** agree. With a model from a
  different family (e.g. Claude or GPT, not Gemini) that is evidence the
  scores do not depend on one model's quirks.
- What it does not show: that the judge agrees with **a person**. That is
  the point of this check, and the thesis can only say "the judge was
  validated by hand" if you score the sheet yourself.
- Decided 28 Nov 2026 (DECISIONS.md): **both**, the second LLM now and your
  own scores before the January meeting (without opening the LLM's answers
  first). Run the prompt through a non-Gemini model, save its answer as
  `data/judge_validation_llm.csv` with the model name and date, and report
  both agreements (you vs the judge; the second LLM vs the judge).
- A chat model is not pinned or cached like the pipeline's LLM calls
  (CLAUDE.md rule 2), so its scores cannot be regenerated by a command.
  Keep the answer file committed as the record.

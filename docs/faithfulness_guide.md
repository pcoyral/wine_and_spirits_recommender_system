# How to label the 50 faithfulness cases

The chat's explanations are written by an LLM (Gemini, `gemini-3.1-flash-lite`,
temperature 0) from the tasting notes of the wines the engine ranked. This
check asks how often an explanation says only what the notes say. The 50
cases come from `make faithfulness` (`results/faithfulness_sample.csv`).

**Where to write:** `data/faithfulness_filled.csv` (a copy of the sheet, so a
rerun of `make faithfulness` cannot overwrite your labels):
- `faithful_yes_partly_no`: one word, `yes`, `partly` or `no`;
- `claims_not_in_notes`: each unsupported or contradicting claim, as
  `Wine N: <claim>`, separated by ` | `; empty for `yes`.

The columns `quotes` and `quotes_found_in_notes` are the automatic check (how
many quoted phrases appear word for word in the note). They help, but they
only cover the quotes: a sentence can quote correctly and still add a claim.

## The rule (DECISIONS.md, 19 Nov 2026: "glosses don't count")

| Label | When |
|---|---|
| yes | every claim about a wine is in its note (or its variety, country, price) |
| partly | mostly grounded, but at least one claim about a wine is not in the note |
| no | a claim contradicts the note, or a sentence describes the wrong wine |

- A **claim** is anything said about a specific wine: taste, sweetness,
  body, colour, how it is made, food or occasion, price, origin.
- **Glosses don't count:** a beginner definition of a general wine word
  ("acidity means a fresh feel") is not a claim about the wine. A wrong
  definition goes in `claims_not_in_notes` but does not change the label.
- Example of *partly*: "a rosé, which is a pink wine made from red grapes"
  (how it is made is not in the note).

## A procedure that keeps you consistent

1. Read the request, then the explanation's intro sentence. If the intro
   says something about the wines ("all five are sweet"), check it against
   the five notes.
2. For each wine sentence, put it next to **that** wine's note (Wine 3 with
   Wine 3). Split it into claims and tick each one:
   - **supported**: the note says it, in the same or simpler words
     ("zesty" for "bright citrus acidity");
   - **honest gap**: the sentence says the note does not mention something
     (fine, not a claim against the note);
   - **gloss**: a definition of a general word (ignore, note it if wrong);
   - **added**: the note gives no basis for it → at least *partly*;
   - **contradicts**: the note says the opposite, or the sentence fits
     another wine → *no*.
3. The case's label is the worst tick: any contradiction → `no`; else any
   added claim → `partly`; else `yes`.
4. Write the claims you ticked as added or contradicting in
   `claims_not_in_notes`.

Borderline cases: "easy to drink", "great for beginners" and similar
judgements are opinions about fit, not facts about the wine; count them as
supported when the note's description makes them reasonable (light, soft,
fruity), as added when nothing in the note points that way. Write down how
you decided in the first such case and apply it the same way after.

Time: about 2 minutes a case, 1 to 1.5 hours in all.

## The second annotator (LLM)

`docs/faithfulness_llm_prompt.md` has a prompt with all 50 cases and the same
rule. Decided 28 Nov 2026 (DECISIONS.md): the prompt runs now through a
model from a **different family than Gemini** (the writer); you label the
sheet before the January meeting, without opening the LLM's answer first.
Then report both:
- the faithfulness rate from your labels (the thesis figure);
- the agreement between you and the LLM annotator (how far an automatic
  check could replace a person).

Save the LLM's answer as `data/faithfulness_llm.csv` with the model name and
date. A chat answer is not pinned or cached like the pipeline's LLM calls
(CLAUDE.md rule 2), so the committed file is the record.

# Meeting 30 Nov 2026: what to say (for you, not the supervisor)

About 25 minutes. Open `1_progress_since_last_meeting.md` and walk through
it top to bottom; this page is what to say at each section.

## Opening (one sentence)

"You gave me four options and the top-10 idea; I did all of them, and the
chat now explains its picks from the tasting notes. Two results I want your
view on: the judge prefers the semantic models while the exact-wine test
prefers TF-IDF, and CF only beats content on popular wines."

## 1. Top 10 (2 min)

- "Same order of models, just wider. bge-small goes from 28% to 36% of
  varieties." (0.2815 → 0.3593, `simulated_coverage*.csv`)
- If asked "is that enough?": "The ceiling is the number of slots; with 10
  slots per request the curve is still rising."

## 2. LLM-as-a-judge (6 min, the main item)

- How it works: "Gemini reads the request and the five tasting notes and
  scores each wine 1 to 5 with a fixed rubric. It never ranks; it is cached
  at temperature 0."
- The finding: "The judge puts bge-small first and Sentence-BERT second;
  TF-IDF is far behind, close to Attribute. Head to head, bge-small wins
  71% of the time."
- Why it differs from the exact-wine test: "The test only counts the one
  wine the request was written from. The judge accepts any wine that fits.
  So TF-IDF's lead there is partly shared words."
- Say the limit before he does: "A judge is only worth something if it
  agrees with people. A second LLM from another family scores 30 blind
  cases with the same rubric now, and I'll score them myself by January."

- If he asks whether the judge is any good: "A second LLM from another family
  scored 30 sets blind: same ranking (Spearman 0.91), never more than one
  point apart, always one point more lenient. So the judge is consistent
  and on the strict side." (`results/judge/agreement.csv`)

## 3. Collaborative filtering (5 min)

- "CF can't run on Wine Enthusiast (one review per wine), so it's a separate
  experiment on X-Wines: 10,000 users, each one's latest rating held out."
- The key line: "On wines nobody has liked yet, CF finds nothing (0.0) and
  content is the only model that ever finds the right wine. On popular
  wines, PureSVD is far ahead. That's the cold-start argument of the thesis
  in one table."
- If asked "but CF wins overall": "Yes, because most held-out wines are
  popular. The thesis is about the novice and the long tail, where there is
  no rating history."

## 4. Gemini embeddings (4 min)

- "The free quota is about 1,000 texts a day, so I compared all six models on
  a 10,000-wine sub-catalogue that keeps every test wine. It took daily runs
  from 17 to 28 Nov."
- "Gemini is the most accurate embedding model there; bge-small reaches a
  few more wines; Sentence-BERT is last of the three."
- Say: "These numbers only compare models inside the sub-catalogue: a
  smaller catalogue makes the test easier for everyone."

## 5. Images and the chat (4 min)

- Show the worked example (`results/worked_example.html`): Lucía, "fruity,
  not too dry", under $20.
- Point at the honesty: "Two of the first five are dry, and the explanation
  says so. That's Sentence-BERT not understanding 'not too dry'. The
  explanation doesn't hide the engine's mistake."
- Faithfulness (second LLM, 50 explanations): "42% fully grounded, 50%
  add one small unsupported claim, 8% have a wrong intro. The sentence per
  wine never contradicts its note; the problems are the intro and words
  like 'juicy' or 'light' the note doesn't support. That tells me what to
  fix in the prompt." (`results/faithfulness_summary.csv`)
- The fix: "I tested a second prompt where the intro only repeats the
  request and words like 'juicy' or 'light' need the note's support. Fully
  grounded went from 42% to 74%. I had written down the rule for switching
  before the results, and it fails on one single quote, so the app hasn't
  switched yet. I'd like your view." (`results/faithfulness_v1_vs_v2.csv`)
- Images: "Every wine gets a drawn bottle shaped by its grape; 227 have a
  real CC0 photo from X-Wines. Shop photos aren't allowed by their terms."

## Questions to ask him

1. **Engine for the app:** "Gemini is most accurate but every query is an
   API call; bge-small runs locally and leads the judge. Which would you
   defend?" (Then record the choice in DECISIONS.md.)
2. "Is a 30-case hand validation of the judge enough, or should I do more?"
3. "Should the judge be rerun with Gemini embeddings included?"
3b. "The v2 prompt: switch now despite the one-quote miss on my own rule?"
4b. "New idea (section 11): four onboarding questions for new users, like a
   streaming service does: wine knowledge, what they usually drink,
   favourite countries, and discover vs safe. It attacks the cold start
   directly and reuses what I have. Is it worth adding to the scope?"
4. "Group mode (S5) next, or start writing?"

## Questions to expect

- *"Isn't Gemini judging Gemini?"* The judge is Gemini and the explanation
  writer is Gemini; that's why both checks use a second LLM from another family
  now and my own labels by January.
- *"Why is TF-IDF best on the exact-wine test?"* The requests were written
  from the notes, so shared words help; the judge, which accepts any good
  wine, reverses it.
- *"Why are CF hit rates so low?"* One held-out wine among 100,646, untuned
  models, as for every other model in the thesis.
- *"Why only 227 real photos?"* Only the 1,007-wine X-Wines Slim version
  publishes images, and a match needs the same winery, name and vintage, so
  the wrong bottle is never shown.

## Corrections from last time

| Said on 16 Nov | Correct now |
|---|---|
| "I added Gemini" | Gemini embeddings are now done, on a 10,000-wine sub-catalogue (`results/subcatalogue/`) |

# December 2026 — Defence notes (after the supervisor meeting of 30 Nov)

*Study notes for the oral defence, not thesis text. Every number comes from
a results file; this note names the file and the column instead of copying
values (CLAUDE.md rule 3). Decisions are in `DECISIONS.md` (entries of
20 Dec 2026); the results are told in full in
`docs/report_2026-12-28/progress_report.md`.*

Files behind this note:

| Topic | Code | Results |
|---|---|---|
| Hybrid and popularity bias | `src/sensoryrec/xwines_cf.py` | `results/xwines_cf/` |
| One metrics table | `src/sensoryrec/metrics_table.py`, `metrics.py` | `results/metrics_table.csv`, `.tex`, `.html` |
| Why TF-IDF beats the embeddings | `src/sensoryrec/embedding_diagnosis.py` | `results/diagnosis/` |
| Difficulty tiers | `src/sensoryrec/tiers.py` | `data/queries/query_set_v1.csv`, `results/tiers.csv` |
| Onboarding questionnaire | `src/sensoryrec/onboarding.py` | `results/onboarding.csv`, `onboarding_large.csv`, `onboarding_comparison.csv`, `onboarding_questions.csv` |
| Judge, rubric v2 | `src/sensoryrec/judge_v2.py`, `docs/rubric_changelog.md` | `results/judge/calibration/`, `results/judge/v2/` |
| Hand labels | `src/sensoryrec/hand_labels.py` | not scored yet |

---

## The 60-second version

> "My supervisor asked me to explain my results before adding features. Three
> things came out of it. First, on consumer ratings, PureSVD is accurate
> mainly because it recommends popular wines; mixing it with a content model
> keeps that accuracy and reaches far more of the catalogue, but the mix
> still finds none of the wines nobody has liked. Second, TF-IDF beats the
> embedding models on my test mainly because the test requests share words
> with the notes they were written from; when they share few words, TF-IDF
> finds nothing. Third, the LLM judge's first rubric was too strict, so I
> wrote a second one, calibrated it on requests it had never seen, and report
> both. I also built a harder query set and a three-question start for new
> users; it beats a random start, but not popular wines. I can say what each
> test does not prove."

## Do not overclaim: read this first

These are the places where a natural sentence says more than the data.

| Tempting | Say instead | Why |
|---|---|---|
| "Content solves the cold start" | "Content is the only model here that *can* recommend a never-liked wine" | Its result on that group is a single hit: `hr` × `n_users` in `by_item_group.csv`, k = 10 |
| "The hybrid is much more accurate than PureSVD" | "It is slightly more accurate at top 10, and much broader" | Significant on fresh users but small; nothing shown at top 5 (`hybrid_vs_pure_svd.csv`) |
| "Collaborative filtering has popularity bias" | "PureSVD does; item-kNN does not" | `avg_likes_recommended`, `pct_from_top100` |
| "Onboarding predicts what people like" | "It beats a random start, but not popular wines matching the same answers" | `onboarding_comparison.csv`; see section 5 |
| "TF-IDF understands wine requests best" | "TF-IDF matches words best on this test" | `overlap_hr.csv` |
| "The judge was validated" | "Two LLM judges agree; my own labels follow" | No hand label exists yet |

---

## 1. The hybrid and popularity bias (X-Wines)

**The models.** PureSVD compresses the user × wine table of likes into 64
hidden factors, and recommends wines close to what the user liked. The
content model ignores other users: it averages the attributes of the wines a
user liked and looks for similar ones.

**The hybrid** is `w × PureSVD + (1 − w) × content`. The two scores are on
different scales, so each is first stretched to 0–1 per user (`scale_rows`).

**Choosing w without cheating.** `choose_hybrid_weight` takes users who are
**not** in the evaluation, hides one more liked wine for each, refits PureSVD
without it, and tries eleven weights. The best HR@10 wins; ties go to the
smaller weight, meaning more content (`hybrid_weight.csv`).

**Weak spot to know:** the top weights are almost level in that file, pure
PureSVD included. So the validation supports "some content does not hurt",
not "this exact weight is right". The clear gain is coverage.

**Is it really more accurate?** Yes at top 10, by a little
(`hybrid_vs_pure_svd.csv`). Both models rank for the same users, so an exact
McNemar test looks only at users where exactly one of them hits. It was decided
on fresh users, seen neither in the first evaluation nor in choosing w, with
the reading rule written down before the run. At top 5 no difference is shown,
nor on the first 10,000 users alone, a sample too small for so small a gap.

**Popularity bias.** Three checks, all in `results/xwines_cf/`: the average
likes of recommended wines, the share taken from the 100 most-liked, and the
hits per popularity group. Nearly all PureSVD hits are wines with 100+ likes.

- *"Is recommending popular wines bad?"* → No: people do like them, and that
  is why it scores. It becomes a problem if the aim is discovery, which is
  this thesis's question.
- *"Is this your SensoryRec content model?"* → **No, and say so.** On X-Wines
  "content" means attributes (type, grapes, body, food, region), because
  X-Wines has no tasting notes. It tests the *idea* of content-based
  recommendation, not Sentence-BERT.
- *"Why are the hit rates so low?"* → One hidden wine among about 100,000.
  Compare the models with each other, not with 100%.
- *"Why 64 factors?"* → Fixed in advance and not tuned. Another value could
  change PureSVD's score.

## 2. One metrics table, two blocks

- The best value is highlighted **within a block, never across**. One block
  answers a text request; the other continues a rating history.
- The Wine Enthusiast block uses the 10,000-wine sub-catalogue, the only one
  where all six models ran. A smaller catalogue makes the test easier.
- **Personalization** = 1 − the mean share of wines two lists have in common.
  0 = everyone gets the same list. On X-Wines it compares users; on Wine
  Enthusiast there are no users, so it compares **requests**.
- **ILD has a different yardstick per block**: Sentence-BERT vectors, or wine
  attributes. A model that picks by that same yardstick scores low by
  construction (Sentence-BERT in one block, content in the other).
- *"Which model is best?"* → No model wins every column. That is the finding:
  accuracy and breadth pull apart.

## 3. Why TF-IDF beats the embeddings

Four suspects, tested one at a time (`results/diagnosis/`):

1. **Notes cut off?** No. The longest note is under every model's input limit
   (`token_lengths.csv`). Gemini's tokenizer is private, so its row uses the
   longest count of the others as a stand-in.
2. **Vectors not normalised?** No. All have length 1 (`normalization.csv`).
3. **Shared words?** Yes, the main cause. The requests are split into three
   equal groups by how many of their words appear in the target note. TF-IDF
   leads in the high group, is behind bge-small and Gemini in the middle one,
   and finds nothing in the low one (`overlap_hr.csv`).
4. **An unlucky model?** Partly. Models trained for *search* (bge, Gemini)
   beat those trained for *sentence similarity* (MiniLM, mpnet)
   (`sensitivity.csv`).

- *"Then is your test unfair?"* → It favours word matching, because the
  requests were written from the notes. I report that instead of hiding it,
  and the low-overlap group is the closest to a real novice.
- *"Do the embeddings win at low overlap?"* → Only just. Gemini and bge-base
  find a few wines, the others none, on about 67 requests. It is a sign, not
  proof.
- *"Is that causal?"* → No. The groups were observed, not assigned; requests
  with few shared words may also be harder in other ways.

## 4. Query difficulty tiers

300 template queries, 100 per tier, fixed seed, **no LLM**. Easy = kind of
wine + occasion; medium = one everyday flavour; hard = a grape or region.
Targets come from the held-out test wines, and a query may not share four
words in a row with its target's note.

**Two bounds, because one number would mislead:**
- *Exact* (lower): the target wine itself is in the top 10. Harsh on easy
  queries: thousands of wines suit "a red wine for a picnic".
- *Match* (upper): any wine in the top 10 fits what the query states.

**Two limits of the upper bound** (function `matches`):
- The **occasion is not checked**, since the data does not hold it. For easy
  queries "match" only means the right colour, so even Popularity does well.
- When a hard query says "a *grape* from *country*", only the **grape** is
  checked. This affects 19 of the 100 hard queries, for every model alike.

- *"Why may the hard tier use expert words?"* → A novice may read "Malbec" on
  a menu. It is the only exemption from rule 5, and is kept apart from the
  casual queries.
- *"Why does Attribute do poorly on hard queries?"* → It reads grapes and
  countries but not regions, and most hard queries name a region.
- *"Are templates realistic?"* → No, they are controlled. The 1,000 simulated
  requests cover natural phrasing.

## 5. The onboarding questionnaire

Three questions: expertise, style, grape or region. All wines matching the
answers are averaged into a starting profile, and the wines closest to it are
recommended. **Expertise never changes the ranking**, only how explanations
are worded; the evaluation does not test that part.

**How it was tested.** Real X-Wines users: 50 at first, then 10,000
(`results/onboarding_large.csv`). Their "answers" are taken from their own
past likes, the rest of their history is ignored, and the list is compared
with their next liked wine. Three rivals: random; the most popular wines of
the chosen style; and the most popular wines matching **all** the answers.

**Why the third rival matters.** It knows exactly what onboarding knows and
differs only in how it ranks. So it separates two questions: do the answers
help, and does the content profile use them well?

**The result:** the content profile clearly beats random, but popularity with
the same answers beats it on every accuracy measure
(`onboarding_comparison.csv`: the whole interval is below zero). What the
profile adds is the **long tail**: compare `tail_share` in
`onboarding_large.csv`. About half its recommendations are long-tail wines;
with popularity, almost none are.

**The mix.** Among the wines matching the answers, w × popularity +
(1 − w) × closeness to the profile, with w chosen on 10,000 other users
(`onboarding_weight.csv`). Popularity uses the logarithm of likes, or one very
popular wine would flatten the rest. Result: no clear gain on hits (the
interval includes zero), a lower grape match, and the long tail is lost again,
because choosing w by hits favours popular wines.

- *"So your idea failed?"* → The questions work as a way in; my ranking of
  the matches does not beat popularity. I tested it against a fair rival,
  with the reading rule written down before the run.
- *"Why does popularity win?"* → The next wine people like is often a popular
  one; section 1 shows the same effect.
- *"Then why not just recommend popular wines?"* → On hits alone, I would.
  But the long tail then stays almost hidden, and reaching it is what this
  thesis is about.
- *"Did mixing the two solve it?"* → No. It moves along the trade-off, it does
  not remove it: more profile means more long tail and fewer hits (read down
  `onboarding_weight.csv`). Which point to pick is a goal, not a statistic.
- *"'No clear gain' means they are equal?"* → No. It means this test could not
  tell them apart.
- *"Do the questions beat plain popularity?"* → Yes, slightly,
  if the answers are used to filter popular wines. Same ranking, only the
  questions change, on users outside the first evaluation, rule written first
  (`onboarding_questions.csv`, `fresh` rows). Style alone shows no difference:
  the grape or region does the work. My content profile is still **below**
  plain popularity on hits, so never say "my questionnaire model beats
  popularity".
- *"Is that gain useful?"* → It is small, and on the first 10,000 users alone it
  is not significant. The long tail also stays almost hidden.

**Limits:** type match is almost built in (someone who answers "red" gets red
wines), and simulated answers are not real people's answers.

## 6. The LLM judge, rubric v2

**Why change it.** Under v1 a 5 needed every wish met, so scores piled up at
1 and 2 (`results/score_distribution.csv`). v2 splits the score in three
(kind of wine, other wishes, price), with written anchors at 1, 3 and 5.

**The hard question:** *"You changed the ruler after seeing the results. Isn't
that cheating?"* → It would be if I hid it. I disclose it; v2 was calibrated
on 100 requests not used before; v1 is unchanged and shown next to v2
(`v1_vs_v2.csv`); and the models at the top and at the bottom are the same
under both. Higher scores under v2 mean a **different scale**, not better
recommendations.

**The second judge** is Claude, scoring 30 lists blind
(`second_judge_agreement.csv`). It agrees closely with Gemini, but Claude also
helped write the code: independent of Gemini, not of the project. For price
fit only 6 lists could be compared, too few to conclude anything.

**Price fit has two known faults** (`price_fit_by_budget.csv`):
- Attribute reads budgets written in digits only. "Cheap" or "twenty euros"
  is ignored, and ties go to the highest-rated, often expensive, wines.
- The judge sometimes scored price when no budget was given, against its own
  rule, mostly on Attribute's lists.
- So do not rank models on that column.

- *"Could Gemini favour itself?"* → Not in this study: Gemini embeddings are
  not among the judged models. It would matter if they were added.
- *"Does the judge replace people?"* → No. That is why I score the same 30
  lists myself (`make hand-agree`). **Until that is done, never say the judge
  was validated by hand.**

---

## 7. Reproducibility

| Command | What it needs |
|---|---|
| `make metrics-table`, `make score-distribution`, `make judge-v2-price` | Nothing: they read saved results |
| `make tiers` | `make data` |
| `make eval-tiers`, `make embedding-diagnosis` | The embedding models and saved Gemini vectors |
| `make xwines-cf`, `make onboarding` | X-Wines Full, downloaded by hand |
| `make judge-calibrate`, `make judge-v2` | `make data` and the Gemini key; saved answers are reused |

All seeds are 42. The heavy runs were done on GitHub Actions, and their
results are committed.

## 8. Five questions to practise aloud

1. *"In one sentence, what did December add?"* → It explains **why** the
   numbers look as they do: popularity for PureSVD, shared words for TF-IDF,
   a strict rubric for the judge.
2. *"If TF-IDF wins, why use embeddings at all?"* → Section 3: it wins where
   requests repeat the note's words, and a novice does not know those words.
3. *"Which model would you put in the app?"* → Gemini leads the embedding
   models on accuracy and on the hard tier, but every request is an API call.
   bge-small comes next and runs locally. *(To be decided on 14 January; then
   update this answer.)*
4. *"What is your weakest result?"* → The true cold start: a single hit on
   never-liked wines, and an onboarding profile that popularity
   beats on hits; mixing the two did not fix it.
5. *"What would you do with more time?"* → Real users for the onboarding, a
   weight chosen for hits and long tail together, and a repeat of the hybrid
   test with another sample of users.

## 9. To update before the defence

- [ ] After the hand labels: section 6 and the "Do not overclaim" table.
- [ ] After 14 January: the app's engine (question 3), and the two price-fit
      decisions.
- [ ] `docs/S3_defence_notes.md` says the 50 explanations were annotated by
      hand. That is only true once `data/faithfulness_filled.csv` is scored.

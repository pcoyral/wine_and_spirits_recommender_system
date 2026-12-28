# SensoryRec: progress since the meeting of 30 Nov 2026

**Paul Coyral, IE University BDBA Capstone · report of 28 Dec 2026 for the meeting of 14 Jan 2027**

At the last meeting you asked me to close this chapter before adding
features: fix the judge's rubric, report distributions, build one metrics
table, introduce the two datasets, explain the results before claiming them,
and test a cold-start questionnaire. All of it is done; the next section shows
what changed since then. Every number below is copied from the results file named next to it; every file is regenerated
by one command.

| You asked for | Status | Where |
|---|---|---|
| 1. Recalibrate the 1–5 judge rubric | Done: rubric v2 (three scores, explicit anchors), calibrated on 100 new requests, checked by a second judge, then applied to the 150 requests | `docs/rubric_changelog.md`, `results/judge/` |
| 2. Distributions, not just means | Done: mean, median, sd and share of 1–5 per model | `results/score_distribution.csv` |
| 3. One unified metrics table | Done: two blocks, best value per column in green, LaTeX version | `results/metrics_table.*` |
| 4. Intro to the two datasets | Done, with the likes distribution | `docs/datasets.md` |
| 5. Explain before claiming | Done: popularity-bias check; why TF-IDF beats the embeddings | `results/xwines_cf/`, `results/diagnosis/` |
| 6. Storyline: SVD / content / hybrid | Hybrid added; the storyline holds with two corrections | section 6 |
| 7. Cold start: onboarding questionnaire | Done, on 10,000 simulated users: the answers help slightly when used to filter popular wines; the content profile beats random, not popularity; the mix shows no clear gain | section 7, `results/onboarding_large.csv`, `onboarding_questions.csv` |
| 8. Query difficulty tiers | Done: 300 template queries, lower and upper bound | `results/tiers.csv` |
| 9. Gemini budget | Free tier was enough for everything so far | section 9 |

Two points in the meeting summary did not match the data and are corrected
here: Wine Enthusiast has **one review per wine** (19 named critics in all), not one per
critic; and "very few items have 0 likes" holds for the held-out wines, not
for the catalogue (section 4).

---

## Before and after: 30 November against today

**The results you saw on 30 November have not moved.** All 42,937 values in
the 61 results files of that day are identical today
(`results/before_after/unchanged.csv`, `make before-after`). So the difference
is not that the old models improved. It is one new model, a better measuring
scale, and explanations for results that had none.

**1. A new model.** The four earlier models are unchanged; the hybrid is new
(`results/before_after/xwines.csv`). Its accuracy gain is small but
significant on fresh users; its gain in coverage is the large one (section 6).

| X-Wines, top 10 | HR@10: 30 Nov | HR@10: now | Coverage: 30 Nov | Coverage: now | Long-tail share: 30 Nov | Long-tail share: now |
|---|---|---|---|---|---|---|
| Popularity | 1.18% | 1.18% | 0.02% | 0.02% | 0.00% | 0.00% |
| Item-kNN | 0.72% | 0.72% | 24.69% | 24.69% | 89.39% | 89.39% |
| PureSVD | 2.27% | 2.27% | 0.66% | 0.66% | 0.21% | 0.21% |
| Content (attributes) | 0.75% | 0.75% | 18.37% | 18.37% | 33.91% | 33.91% |
| **Hybrid (new)** | not built | 2.41% | not built | 10.29% | not built | 5.98% |
| *Hybrid minus PureSVD (best on 30 Nov)* |  | +0.14 points |  | +9.63 points |  | +5.77 points |

**2. A new scale for the judge** (`results/before_after/judge.csv`). These are
the same lists scored twice, so a higher mean is **not** a better
recommendation: the ruler changed, not the wines. What can be compared is the
order of the models (sections 1 and 1b).

| Judge, same 900 lists | Mean: v1 (30 Nov) | Mean: v2 (now) | 5s: v1 | 5s: v2 | 1s: v1 | 1s: v2 | Rank: v1 → v2 |
|---|---|---|---|---|---|---|---|
| bge-small | 2.72 | 3.83 | 2.67% | 32.67% | 10.67% | 0.67% | 1 → 1 |
| Sentence-BERT | 2.42 | 3.49 | 1.33% | 22.67% | 17.33% | 3.33% | 2 → 2 |
| Attribute | 1.78 | 3.25 | 2.67% | 32.67% | 50.00% | 10.00% | 4 → 3 |
| TF-IDF | 1.84 | 2.57 | 0.67% | 7.33% | 38.67% | 20.00% | 3 → 4 |
| Random | 1.24 | 1.73 | 0.00% | 2.67% | 79.33% | 53.33% | 5 → 5 |
| Popularity | 1.07 | 1.55 | 0.00% | 0.67% | 94.00% | 67.33% | 6 → 6 |
| All models | 1.85 | 2.73 | 1.22% | 16.44% | 48.33% | 25.78% |  |

**3. The same accuracy, now explained.** On 30 November each model had one
figure. Split by how many words the request shares with the note it was written
from, that figure tells a different story (`results/diagnosis/overlap_hr.csv`,
section 5):

| HR@10, 200 test requests | 30 Nov: one figure | Now: many shared words | some | few |
|---|---|---|---|---|
| TF-IDF | 21.00% | 49.25% | 13.64% | 0.00% |
| Gemini | 16.00% | 23.88% | 16.67% | 7.46% |
| bge-small | 13.00% | 20.90% | 18.18% | 0.00% |
| Sentence-BERT | 3.00% | 4.48% | 4.55% | 0.00% |

**4. What I can claim.**

| Topic | What I said on 30 November | What I can say now |
|---|---|---|
| TF-IDF | It is the most accurate on the exact-wine test, with a caveat about shared words | Shared words are the main cause: 49.25% with many, 0.00% with few |
| PureSVD | It has the best accuracy, because most held-out wines are popular | Corrected: only 1,900 of the 10,000 held-out wines have 100+ likes. PureSVD wins because it recommends popular wines (72.4% come from the 100 most liked) |
| Content and cold wines | Only content ever finds a wine nobody has liked | Still true, but it rests on 1 hit in 320 users, so it shows that it is possible, not that it works well |
| The LLM judge | bge-small leads; the scores look strict | bge-small still leads under a rubric that uses the whole scale; Attribute and TF-IDF swap places |
| New users | A proposal for onboarding questions | Tested on 10,000 simulated users: the content profile finds fewer exact wines than popular wines do (0.26% against 1.35%) but shows far more long-tail wines (48.7% against 2.8%). The questions themselves help a little: 1.31% against 1.08% for plain popularity, on 27,920 other users |

**Planned on 30 November and still open:** my own hand labels, the choice of
engine and explanation prompt for the app, group mode, and the thesis chapters.
Your requests came first. The app itself has not changed since then: the
hybrid and the questionnaire are experiments, not app features yet.

---

## 1. The judge's rubric: v1, v2 and a second judge

**The problem.** Under rubric v1 a 5 required every wish to be met, so one
unmet detail pulled a set down. The distribution shows it: no model received
a 5 on more than 2.67% of its 150 sets (`results/score_distribution.csv`).

**Rubric v2** (`config.yaml`, section `judge.calibration`): three separate
scores, relevance (the right kind of wine), query fit (the other wishes) and
price fit (null when no budget is stated), each with explicit anchors at 1,
3 and 5; a 5 no longer needs a perfect match.

**Calibration first, on a separate sample.** 100 simulated requests that
were never judged before, the same 100 sets scored under v1 and v2
(`results/judge/calibration/comparison.csv`), all sets of every model:

| Rubric | Score | Mean | Share of 5s | Share of 1s |
|---|---|---|---|---|
| v1 | set relevance | 1.85 | 2.00% | 54.00% |
| v2 | relevance | 2.62 | 12.00% | 29.00% |
| v2 | query fit | 2.30 | 5.00% | 21.00% |
| v2 | price fit (30 sets with a budget) | 3.30 | 30.00% | 20.00% |

**Second judge.** The judge is Gemini, and so are the Gemini embeddings. A
judge from another model family (Claude), blind to the model and to Gemini's
scores, scored 30 of the 100 sets (`results/judge/calibration/second_judge_agreement.csv`):

| v2 score | Sets | Exact | Within 1 point | Spearman | Mean difference |
|---|---|---|---|---|---|
| relevance | 30 | 40.0% | 93.3% | 0.812 | +0.20 |
| query fit | 30 | 73.3% | 96.7% | 0.895 | +0.10 |
| price fit | 6 | 83.3% | 100.0% | 0.985 | +0.17 |

Caveat: this second judge also wrote the project's code, so it is
independent of Gemini but not of the project. My own hand labels are still
to come (planned before 14 January).

**Disclosure for the thesis.** v2 was written after the v1 results had been
seen. It was calibrated on a separate sample, v1 is kept unchanged, and both
are reported side by side (`docs/rubric_changelog.md`).

## 1b. Rubric v2 on the 150 requests

The same 900 lists (150 requests × 6 models) were re-scored with rubric v2;
all 900 answers parsed. Values come from `results/judge/v2/v1_vs_v2.csv`
(per tier: `results/judge/v2/summary.csv`). Price fit should be scored only
for requests that state a budget, hence the smaller n (the judge did not
always follow this rule; see below).

| Model | v1 relevance: mean | v1: % of 5s | v2 relevance: mean | v2: % of 5s | v2 query fit: mean | v2 price fit: mean (n) |
|---|---|---|---|---|---|---|
| bge-small | 2.72 | 2.67% | 3.83 | 32.67% | 3.37 | 3.39 (46) |
| Sentence-BERT | 2.42 | 1.33% | 3.49 | 22.67% | 2.90 | 3.56 (48) |
| Attribute | 1.78 | 2.67% | 3.25 | 32.67% | 2.35 | 3.65 (51) |
| TF-IDF | 1.84 | 0.67% | 2.57 | 7.33% | 2.49 | 3.41 (44) |
| Random | 1.24 | 0.00% | 1.73 | 2.67% | 1.81 | 2.96 (44) |
| Popularity | 1.07 | 0.00% | 1.55 | 0.67% | 1.48 | 2.45 (42) |
| All models | 1.85 | 1.22% | 2.73 | 16.44% | 2.40 | 3.26 (275) |

What changes and what does not:

- **The scale is used.** The share of 5s across all models rises from 1.22%
  under v1 to 16.44% under v2, and the share of 1s and 2s falls from 77.0%
  to 46.8%.
- **The ranking of models holds at the top and bottom.** bge-small, then
  Sentence-BERT, lead under both rubrics; Popularity and Random are last
  under both. The one swap is in the middle: Attribute moves above TF-IDF
  under v2.
- **Query fit is stricter than relevance** for every model except Random,
  which is the point of splitting the score: a list can be good wine for the
  request without matching every word of it.
- **Price fit for Attribute is two-sided:** almost all its scored sets get
  either 1 or 5. The breakdown below explains why.
- Gemini embeddings are not among the six models in this study, so the
  same-provider bias you asked about does not apply to this table.

### Why Attribute's price fit is 1 or 5

Attribute's sets, by how the request states its budget
(`results/judge/v2/price_fit_by_budget.csv`, `make judge-v2-price`):

| How the request states its budget | Sets | Given a price score | Mean price fit | % of 1s | % of 5s |
|---|---|---|---|---|---|
| Amount in digits ("under 15 euros") | 32 | 32 | 5.00 | 0.00% | 100.00% |
| Amount in words ("between twenty and forty") | 4 | 4 | 1.50 | 75.00% | 0.00% |
| "Cheap", no amount | 5 | 5 | 1.00 | 100.00% | 0.00% |
| "Price doesn't matter" | 11 | 1 | 4.00 | 0.00% | 0.00% |
| No budget stated | 98 | 9 | 1.22 | 88.89% | 0.00% |

- **The 5s: the price filter works.** Attribute reads amounts written in
  digits and puts the wines inside that range first.
- **1s on "cheap" or amounts in words: the filter is not used.** The parser
  reads neither, so no price wish is applied. Ties are then broken by critic
  points, which favours highly rated and often expensive wines.
- **1s with no budget stated: the judge broke its own rule.** Rubric v2 asks
  for no price score in this case. The judge gave one to 12 of the 588 sets
  without a budget, and 9 of those 12 are Attribute's.

So part of the low price scores is a real weakness of Attribute, and part is a
judge error. The mean price fit in the table above includes both and should not
be used to rank the models. Neither the parser nor the scores have been changed.

## 2. Score distributions (rubric v1, 150 requests)

![Score distribution](img/score_distribution.png)

Means hide that most sets sit at 1 or 2. The semantic models have the
largest share of 4s (22.00% for bge-small, 12.67% for Sentence-BERT, 4.67%
for TF-IDF and Attribute), and 5s stay rare for every model
(`results/score_distribution.csv`).

## 3. One unified metrics table

Two blocks with the same columns, never compared across blocks: the
Wine Enthusiast block is the 200 held-out test requests on the
10,000-wine sub-catalogue (the only catalogue where all six models, Gemini
included, ran); the X-Wines block is 10,000 users, each with one held-out
liked wine. Top 10 (`results/metrics_table.csv`, `make metrics-table`).

<table>
<tr><th>Model</th><th>HR@10</th><th>NDCG@10</th><th>ILD</th><th>Distinct wines</th><th>Coverage</th><th>Gini</th><th>Personalization</th><th>Long-tail share</th></tr>
<tr><td colspan="9"><em>Wine Enthusiast (200 test requests, 10,000-wine sub-catalogue)</em></td></tr>
<tr><td>Popularity</td><td>0.00%</td><td>0.00%</td><td>0.490</td><td>10</td><td>0.10%</td><td>0.999</td><td>0.000</td><td>0.00%</td></tr>
<tr><td>TF-IDF</td><td style="background:#c6efce">21.00%</td><td style="background:#c6efce">15.80%</td><td>0.441</td><td>748</td><td>7.48%</td><td>0.965</td><td>0.954</td><td style="background:#c6efce">44.65%</td></tr>
<tr><td>Attribute</td><td>0.00%</td><td>0.00%</td><td style="background:#c6efce">0.499</td><td>31</td><td>0.31%</td><td>0.998</td><td>0.477</td><td>16.20%</td></tr>
<tr><td>Sentence-BERT</td><td>3.00%</td><td>1.99%</td><td>0.261</td><td>516</td><td>5.16%</td><td>0.978</td><td>0.940</td><td>44.15%</td></tr>
<tr><td>bge-small</td><td>13.00%</td><td>8.12%</td><td>0.321</td><td>714</td><td>7.14%</td><td>0.964</td><td>0.963</td><td>38.45%</td></tr>
<tr><td>Gemini embeddings</td><td>16.00%</td><td>9.92%</td><td>0.399</td><td style="background:#c6efce">804</td><td style="background:#c6efce">8.04%</td><td style="background:#c6efce">0.955</td><td style="background:#c6efce">0.980</td><td>43.05%</td></tr>
<tr><td colspan="9"><em>X-Wines (10,000 users, one held-out liked wine)</em></td></tr>
<tr><td>Popularity</td><td>1.18%</td><td>0.55%</td><td>0.805</td><td>18</td><td>0.02%</td><td>1.000</td><td>0.032</td><td>0.00%</td></tr>
<tr><td>Item-kNN</td><td>0.72%</td><td>0.38%</td><td style="background:#c6efce">0.845</td><td style="background:#c6efce">24,852</td><td style="background:#c6efce">24.69%</td><td style="background:#c6efce">0.901</td><td style="background:#c6efce">0.997</td><td style="background:#c6efce">89.39%</td></tr>
<tr><td>PureSVD</td><td>2.27%</td><td>1.11%</td><td>0.745</td><td>662</td><td>0.66%</td><td>0.999</td><td>0.922</td><td>0.21%</td></tr>
<tr><td>Content (attributes)</td><td>0.75%</td><td>0.35%</td><td>0.077</td><td>18,490</td><td>18.37%</td><td>0.943</td><td>0.993</td><td>33.91%</td></tr>
<tr><td>Hybrid</td><td style="background:#c6efce">2.41%</td><td style="background:#c6efce">1.22%</td><td>0.467</td><td>10,355</td><td>10.29%</td><td>0.985</td><td>0.962</td><td>5.98%</td></tr>
</table>
<p>Best value per column within each block in green; Gini: lower is better. Blocks are not comparable with each other.</p>

Models: Sentence-BERT = `sentence-transformers/all-MiniLM-L6-v2`;
bge-small = `BAAI/bge-small-en-v1.5`; Gemini = `gemini-embedding-001`
(768 dimensions); exact revisions pinned in `config.yaml`.
Personalization = 1 − the mean overlap between two users' lists (Zhou et al.
2010). ILD is measured with Sentence-BERT vectors (Wine Enthusiast) and the
attribute vectors (X-Wines), one yardstick per block.

## 4. The two datasets

Full text in `docs/datasets.md`. In short:

- **Wine Enthusiast** (the catalogue): 119,954 wines after cleaning, **one
  review per wine**, with a rich tasting note (19 named critics; 20.77% of
  reviews name none). No two
  "users" rate the same wine, so collaborative filtering cannot run on it;
  this is why SensoryRec is content-based (`results/eda/summary.csv`).
- **X-Wines** (CC0, consumer ratings): 100,646 wines, 21,013,536 ratings by
  1,056,079 users; many users rate the same wines, so it is the only place
  where collaborative filtering works (`results/xwines/summary.csv`).
- **Likes distribution** in the CF sample of 50,000 users
  (`results/xwines_cf/likes_distribution.csv`): 32.10% of wines have no
  like, 53.75% have 1–9, 13.51% have 10–99, 0.63% have 100+. Among the
  10,000 held-out wines the users liked next, only 320 had no like and 5,031
  had 10–99 (`results/xwines_cf/by_item_group.csv`): people move on to
  wines others already liked.

## 5. Explaining the results before claiming them

**Popularity bias on X-Wines** (your hypothesis): it holds for PureSVD, not
for item-kNN. PureSVD mostly recommends very popular wines, and 224 of its 227
hits are wines with 100+ likes, although only 1,900 of the 10,000 held-out
wines are that popular (`results/xwines_cf/summary.csv` and
`by_item_group.csv`, top 10):

| | HR@10 | Avg likes of recommended wines | From the 100 most-liked |
|---|---|---|---|
| Popularity | 1.18% | 710 | 100.0% |
| PureSVD | 2.27% | 320 | 72.4% |
| Item-kNN | 0.72% | 22 | 3.1% |
| Hybrid | 2.41% | 237 | 47.8% |
| Content | 0.75% | 57 | 6.0% |

The two models that do not follow popularity, content and item-kNN, are the
least accurate and reach the most of the long tail. On wines nobody has liked
yet, content is the only model with a hit, but it is **one hit in 320 users**
(0.31%; `results/xwines_cf/by_item_group.csv`). That shows content *can*
recommend a cold wine, which the purely collaborative models cannot; it does not show that it does
so well.

**Why TF-IDF beats the embeddings** (`results/diagnosis/`, `make embedding-diagnosis`):

| Suspect | Finding |
|---|---|
| Truncation | Ruled out: the longest note is 188 tokens; limits are 256 (Sentence-BERT), 384 (mpnet), 512 (bge) and 2,048 (Gemini, Google's model page); 0% of notes truncated (`token_lengths.csv`) |
| Normalisation | Ruled out: every vector the recommender compares has length 1.0 (`normalization.csv`) |
| Shared words | **The main cause**: the test requests were written from their target note. TF-IDF finds 49.25% of the requests that share many words with their note and 0.00% of those that share few; at low overlap only Gemini (7.46%) and bge-base (2.99%) ever find the wine (`overlap_hr.csv`) |
| The model | Matters: two more models confirm it; mpnet (3.50%) behaves like Sentence-BERT (3.00%), bge-base (13.00%) like bge-small (13.00%) (`sensitivity.csv`). Models trained for search (bge, Gemini) do much better than those trained for sentence similarity (MiniLM, mpnet) |

So TF-IDF's lead on the exact-wine test is word matching, not understanding.

## 6. The storyline

The table supports it, with two corrections:

- **PureSVD is the accurate one, content the broad one**: PureSVD has the
  higher HR@10 (2.27% vs 0.75%), content the higher coverage (18.37% vs
  0.66%) and long-tail share (33.91% vs 0.21%).
- **The hybrid is the trade-off** (weight 0.7 PureSVD / 0.3 content, chosen
  on 2,000 validation users, `results/xwines_cf/hybrid_weight.csv`): it is
  the most accurate (2.41%) while reaching 10.29% of the catalogue. Its lead
  over PureSVD is small but significant at top 10 (test below); the gain in
  coverage is the large one.
- Correction 1: on diversity, **item-kNN** leads, not content (coverage
  24.69%, long-tail share 89.39%), at low accuracy (0.72%).
- Correction 2: the hybrid finds **no** cold wine in its top 10. Content is
  the only model that found one (one hit in 320), so for the true cold start
  it is the only option here, not yet a proven one.

**Is the hybrid really more accurate than PureSVD?** Both models ranked wines
for the same users, so an exact McNemar test compares only the users where
exactly one of them finds the wine. The deciding sample, fixed with the reading
rule before the run (`DECISIONS.md`, 27 Dec), is 26,379 fresh users: used
neither in the first evaluation of the hybrid nor to choose its weight
(`results/xwines_cf/hybrid_vs_pure_svd.csv`):

| Sample | Top | Hybrid hits | PureSVD hits | Difference in HR (95% interval) | p |
|---|---|---|---|---|---|
| **26,379 fresh users** | 10 | 632 | 577 | +0.21 points (+0.05 to +0.37) | 0.013 |
| **26,379 fresh users** | 5 | 365 | 346 | +0.07 points (−0.04 to +0.19) | 0.250 |
| First 10,000 users | 10 | 241 | 227 | +0.14 points (−0.12 to +0.40) | 0.330 |
| First 10,000 users | 5 | 141 | 129 | +0.12 points (−0.07 to +0.31) | 0.246 |

At top 10 the hybrid is more accurate, by a small margin (2.40% against
2.19%). At top 5 no difference is shown, and the first 10,000 users alone
are too few to show a gap of this size.

![HR by item group](img/fig_hr_by_item_group.png)

## 7. Cold start: the onboarding questionnaire

Three questions (expertise, preferred style, grape or region) become a
starting profile: the mean content vector of the wines that match; expertise
only changes how explanations are written, never the ranking
(`src/sensoryrec/onboarding.py`). Tested on simulated X-Wines users whose
answers come from their own history. The first test had 50 users and only a
random baseline (`results/onboarding.csv`). This one uses the 10,000 users of
section 5, two fairer baselines, and a mix of popularity and the content
profile (`results/onboarding_large.csv`):

| Top 10, 10,000 users | Exact held-out wine | Same type | Shares a grape | Different wines shown | Long-tail share |
|---|---|---|---|---|---|
| Onboarding (content profile) | 0.26% | 73.8% | 26.7% | 2,361 | 48.7% |
| Most popular, matching all answers | 1.35% | 74.1% | 28.4% | 1,706 | 2.8% |
| Mix (70% popularity, 30% profile) | 1.44% | 74.1% | 26.9% | 1,779 | 2.9% |
| Most popular, chosen style | 1.16% | 74.1% | 16.7% | 60 | 0.0% |
| Random | 0.00% | 47.2% | 7.8% | 63,488 | 79.9% |

The mix ranks the wines that match all the answers. Its weight was chosen on
10,000 other users (`results/onboarding_weight.csv`). The rules for reading
the results were fixed before each run (`DECISIONS.md`, 26 Dec): a difference
counts only if its 95% interval excludes zero
(`results/onboarding_comparison.csv`).

- **The content profile beats random, but not popularity.** Against the most
  popular wines matching the same answers, its exact-hit rate is 1.09
  points lower (95% interval 0.86 to 1.32).
- **What the profile adds is the long tail:** 48.7% of its recommendations
  are long-tail wines, against 2.8% for popularity with the same answers.
- **The mix shows no clear gain in accuracy.** It is 0.09 points above
  popularity with the same answers, but the interval includes zero
  (−0.08 to +0.26), and its grape match is 1.57 points lower.
- **The mix also gives up the long tail** (2.9%). Choosing the weight by
  hits favours popular wines. On the validation users, a weight of 0.1 keeps
  14.5% long-tail wines but finds 61 exact wines instead of 131.

So for a new user, accuracy and the long tail pull apart, and this mix does
not reconcile them. By the letter of the rule the mix is preferred, because it
shows slightly more different and long-tail wines, but that gain is too small
to matter.

**Do the questions help at all?** To isolate them, the ranking stays the same
(most-liked wines first) and only the answers used change. The test uses
27,920 other users, with the reading rule fixed before the run
(`DECISIONS.md`, 27 Dec; `results/onboarding_questions.csv`):

| Top 10, 27,920 users | Exact wine found | Points against no questions (95% interval) | p |
|---|---|---|---|
| Most popular of all, no questions | 302 (1.08%) | – | – |
| Most popular, chosen style | 310 (1.11%) | +0.03 (−0.03 to +0.09) | 0.410 |
| **Most popular, matching all answers** | 366 (1.31%) | +0.23 (+0.07 to +0.38) | 0.004 |
| Onboarding (content profile) | 78 (0.28%) | −0.80 (−0.94 to −0.67) | < 0.001 |

The answers help, but only a little: about one extra hit for every 440
users. Style alone shows no difference, so the gain comes from the grape or
region. The list also stops being the same 10 wines for everyone (2,629
different wines across users), but only 2.8% of it is long tail. On
the first 10,000 users alone the gap points the same way without being
significant (135 hits against 115, p = 0.16).

Limits: the type match is partly built in, since a user who answers "red" is
shown red wines; and the answers are simulated, not given by real people.

## 8. Query difficulty tiers

300 template queries, 100 per tier, seeded, targets from the held-out test
wines, none sharing 4 consecutive words with its note
(`data/queries/query_set_v1.csv`). Lower bound = the exact target in the
top 10; upper bound = any wine matching the colour, flavour, grape or region
the query states
(`results/tiers.csv`, sub-catalogue, top 10):

| | Easy exact | Easy match | Medium exact | Medium match | Hard exact | Hard match |
|---|---|---|---|---|---|---|
| Popularity | 0.0% | 94.0% | 0.0% | 51.0% | 0.0% | 10.0% |
| TF-IDF | 0.0% | 96.0% | 4.0% | 100.0% | 9.0% | 73.0% |
| Attribute | 0.0% | 100.0% | 0.0% | 68.0% | 8.0% | 48.0% |
| Sentence-BERT | 0.0% | 100.0% | 1.0% | 95.0% | 5.0% | 64.0% |
| bge-small | 0.0% | 100.0% | 0.0% | 98.0% | 13.0% | 73.0% |
| Gemini | 1.0% | 100.0% | 4.0% | 98.0% | 20.0% | 86.0% |

Easy queries have many right answers (the exact target is a meaningless
lower bound there); hard queries separate the models, and Gemini leads.

Two things the match does not check, for any model: the occasion in easy
queries, which the data does not hold, so an easy match only means the right
colour; and the country in the 19 of 100 hard queries that name a grape and a
country, where only the grape is checked. The upper bound is therefore
slightly generous.

## 9. Gemini budget

Everything so far ran on the free tier: 10,000 note embeddings over 12 days
in November, about 1,500 query embeddings, and the judge runs (cached,
resumable). Embedding all ~120,000 notes would take about four months of
free quota, or a paid key. **Decision for 14 January:** keep the
10,000-wine sub-catalogue for Gemini, or pay to embed the full catalogue.

## 10. Next steps

1. **Decisions for 14 January:**
    - Gemini budget (section 9).
    - The engine for the app: Gemini is the most accurate embedding model and
      leads the hard tier; bge-small comes next and runs locally.
    - Attribute's price filter (section 1b): should it read amounts in words,
      and what price should "cheap" mean? This would change its results.
    - The explanation prompt, open since 30 November: v2 is much better grounded
      (74.0% fully grounded against 42.0% by the second LLM's labels,
      `results/faithfulness_v1_vs_v2.csv`) but missed my pre-set switch rule by one quote.
    - Onboarding (section 7): favour exact hits or the long tail for new users?
      One option is to ask them, with the "discover or play safe" question from
      my November proposal.
    - Price scores on requests with no budget (section 1b): report them as a
      limitation of the judge, or remove them with a fixed rule?
2. Before 14 January: my hand labels of the judge and faithfulness checks.
3. Group mode for two friends (S5).
4. Thesis chapters: data, method, evaluation design, results (this report).

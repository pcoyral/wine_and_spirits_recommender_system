# Decisions

Methodological choices, with date and reason. Numbers that support a decision
come from files in `results/`, never typed by hand.

## 2026-10-21 — Data source
- `winemag-data-130k-v2.csv` (Wine Reviews by zackthoutt, Kaggle). Kaggle is
  blocked from the cloud environment, so this copy was downloaded from the
  R4DS TidyTuesday mirror (`rfordatascience/tidytuesday`,
  `data/2019/2019-05-28/winemag-data-130k-v2.csv`).
- Checks: the row count (`raw_rows` in `results/eda/data_manifest.json`)
  matches the ~129,971 in CLAUDE.md; the 14 expected columns are present; and
  in a one-off check on 21 Oct 2026, every row of
  `data/raw/03_Sample_Data.csv` was found in it unchanged. The SHA-256 is in
  `results/eda/data_manifest.json`. **To do:** compare it with the SHA-256 of
  the file downloaded from Kaggle (`shasum -a 256 winemag-data-130k-v2.csv`).

## 2026-10-21 — Cleaning
- **Duplicates:** drop rows whose `description` is an exact duplicate (after
  trimming spaces), keeping the first. A repeated note is the same review
  scraped twice and would give two identical targets in self-retrieval.
  `results/eda/duplicate_check.csv` compares each removed duplicate with the
  kept copy (same title, winery, points and price = same wine).
- **Missing variety:** drop the row. Variety is needed for the test/dev
  stratification and for the attribute baseline. This step runs *before*
  de-duplication, so a duplicate that has a variety is never dropped in
  favour of a copy without one (code review, 21 Oct 2026).
- **Missing price:** keep the row, do not impute; add `price_missing`. An
  invented price would distort the attribute baseline and price filters.
- **Missing country, province, region, designation, taster:** fill with
  `"Unknown"`; flags `region_1_missing`, `taster_name_missing`.
- **`taster_twitter_handle`:** dropped (duplicates `taster_name`).
- **`wine_id`:** the original row index of the Kaggle CSV, so IDs are stable
  across runs. The raw file's SHA-256 is saved in
  `results/eda/data_manifest.json` to detect a different file.

## 2026-10-21 — Test and dev hold-out
- **Test set:** 200 wines. **Dev set:** 100 wines, disjoint from test, for
  tuning settings (k, refinement step size, ...). The test set is used only
  for the final numbers.
- **Stratification:** by variety frequency band, using the number of reviews
  of the wine's variety: 1–10, 11–100, 101–1,000, >1,000. Fixed bands, so the
  split does not depend on the tail definition chosen later.
- **Allocation (option 1c):** every band gets a minimum (test 30, dev 15),
  the rest is shared in proportion to band size. Results will be reported per
  band as well as overall. The minimums were proposed by Claude and
  **confirmed by the student on 21 Oct 2026**: 30 per band is enough for a
  rough per-band estimate while leaving most of the 200 proportional.
  `allocate()` raises an error if the settings cannot be met, so the sizes are
  always exactly 200 / 100.
- **Eligibility:** only notes with at least 20 words can be picked for test or
  dev; very short notes give the retriever too little to match. They stay in
  the catalogue.
- **Test/dev wines stay in the catalogue** as retrieval targets. Following
  CLAUDE.md rule 4, anything *fitted* in S1+ (TF-IDF vocabulary, popularity
  counts, attribute stats, direction vectors) is fitted on the catalogue
  minus test wines.

## 2026-10-21 — Long-tail definition
- **Decision:** a wine is in the long tail if its **winery has at most 10
  reviews** (`tail` in `config.yaml`). Size of the tail:
  `results/eda/tail_summary.csv`.
- **Options considered:** all in `results/eda/tail_options.csv` (written by
  `make data`), for both wineries and varieties:
  - (A) Pareto cut: items outside the top 20% by review count. For wineries
    the head starts at 10 reviews, so the A tail (`tail_max_reviews` 9)
    nearly coincides with the choice.
  - (B) Fixed threshold, winery with ≤ k reviews (k = 5, 10, 20). **Chosen
    with k = 10.**
  - (C) Head = most-reviewed items holding the first 20% / 50% of reviews.
    For wineries this puts most wineries in the tail (`tail_items_pct`), too
    broad to be informative.
  - Variety as the unit was rejected: varieties are so concentrated that the
    variety tail holds either very few wines or almost all varieties
    (`tail_wines_pct`, `tail_items_pct`).
- **Why:** one sentence to state and defend; close to the 80/20 split; about
  a third of wines and enough test wines fall in the tail to report results
  for the tail separately; the winery is also the unit the Popularity
  baseline can count, so baseline and tail are measured the same way.
- **From S1 on:** the winery counts behind the tail label are taken from the
  catalogue minus test wines (CLAUDE.md rule 4). The S0 EDA uses the full
  catalogue, which is descriptive only.

## Open
- **Scrape date** — check the Kaggle dataset page; `latest_vintage_in_titles`
  in `results/eda/summary.csv` is a lower bound. The vintage is the first year
  after the winery name in the title, so years in winery or cuvée names
  ("1912 Winemakers", "Vignes de 1939") are not counted.

## 2026-10-21 — S1: recommenders
- **Interface** (`recommenders/base.py`): `fit(catalogue, holdout_ids)`,
  `score(query)`, `recommend(query, k, filters)`. `recommend()` is shared, so
  models differ only in how they score. Ties are broken by `wine_id`.
- **Filters:** `max_price`, `min_price`, `country`, `variety`. A wine without a
  price never passes a price filter (its price is unknown, not cheap). Any
  other filter name is an error, so a misspelled filter is never ignored.
- **Popularity (option 1a):** score = number of reviews of the wine's winery,
  counted on the catalogue **minus test wines**; points break ties.
  Alternatives: (b) points only — "most acclaimed", unrelated to the tail
  definition; (c) like (a) but one wine per winery — closer to a shop's
  bestseller list, but adds a diversity rule to the baseline and distorts the
  ILD comparison. Why (a): same unit as the long-tail definition, and it is
  what a popularity baseline does — the same list for every query.
- **Semantic:** `sentence-transformers/all-MiniLM-L6-v2`, embeddings scaled to
  length 1 so cosine similarity is a dot product. The model is pretrained and
  learns nothing from our data, so test wines are embedded too (as retrieval
  targets). Embeddings are cached with a fingerprint of model name, model
  revision, wine_ids and notes. **To do:** pin the model `revision` in
  `config.yaml` after the first download; until then `make embed` warns.
- **Where the model runs:** `make embed` / `make demo` run on the student's
  laptop; the cloud environment cannot reach huggingface.co.

## 2026-10-21 — S1: metric definitions
Fixed before any results exist, so the choice cannot be tuned to the results.
- **HR@k, NDCG@k:** one relevant wine per query (self-retrieval target).
- **Catalogue coverage:** distinct recommended wines / catalogue size.
- **Tail share:** share of recommendation slots filled by tail wines.
- **Gini of recommendations:** reported at **both wine and winery level**.
  With 200 queries × 5 slots over ~120k wines, almost every wine is never
  recommended, so the wine-level Gini is close to 1 for every model; the
  winery level makes differences easier to see.
- **Novelty:** mean of −log2(p), with p = the wine's winery share of all
  reviews. Each wine has exactly one review, so wine-level popularity would
  give every wine the same novelty.
- **Intra-list diversity:** 1 − mean pairwise cosine of the k wines, using the
  SBERT embeddings **for every model**, so all are measured with one
  yardstick. Limitation: the yardstick is the Semantic model's own space.
- **Empty input:** when there is nothing to measure (no queries, no
  recommendations, no pairs), a metric raises an error instead of returning
  nan, so an empty result cannot slip into a results table. Novelty skips
  empty lists and refuses p = 0 (see the open item below).
- **Novelty when p = 0 (resolved, option C1):** p and the tail label are
  counted on the catalogue minus test wines, so a test wine whose winery has
  no other reviews would get p = 0 (−log2 0 is infinite). **Add-one
  smoothing:** p = (winery reviews + 1) / (reviews counted + number of
  wineries). Every winery gets one extra review, so p > 0 and the shares
  still sum to 1. Rejected (C2): counting on the full catalogue, which avoids
  the problem but is inconsistent with how the tail label is counted.

## 2026-10-21 — S1: TF-IDF and Attribute baselines
- **TF-IDF (option A1):** standard settings, not tuned (Semantic is not tuned
  either, so the comparison stays fair): single words, English stop words
  removed, words in at least 2 notes, dampened counts (`sublinear_tf`),
  cosine similarity. Vocabulary and IDF learned on the catalogue minus test
  wines; test wines are still turned into vectors (they are the targets).
  Rejected (A2): adding word pairs; they still do not understand negation and
  make the vocabulary much larger.
- **TF-IDF stop words (option b):** scikit-learn's English list (318 words)
  also removes "not", "no", "too", "very", "less", "more", "without" and
  "full", so "not too heavy for a barbecue" became just "heavy barbecue" and
  "full-bodied" lost "full". These 8 words are kept (`tfidf.keep_words` in
  `config.yaml`). Reason: they carry meaning in tasting notes and novice
  queries, and removing them would weaken the baseline Semantic most needs
  to beat fairly. Rejected (a): the standard list with the limitation stated.
- **Attribute (option B2):** a rule-based reader (no LLM, rule 2) finds
  variety, country, colour and explicit price wishes in the query; score =
  number of wishes the wine matches, points as tie-breaker. A soft score, so
  k wines always come back; with no wish at all, the ranking is by points.
  Variety and country lists are learned on the catalogue minus test wines.
- **Colour table** `data/variety_colour.csv`: the dataset has no colour, so a
  hand-made table maps the 71 most common varieties (92.2% of reviews,
  `results/eda/top_share.csv`) to red / white / rosé / sparkling. Drafted by
  Claude; **to be checked by the student** (the `note` column flags the
  uncertain ones). Varieties not in the table have no colour.
  Rejected (B1): no colour — most novice queries would then match nothing.
- **Hand-made word lists** in `recommenders/attribute.py`: everyday words for
  colours ("pink", "bubbly"), country adjectives ("italian"), and names never
  read as a variety or country because they are everyday words (Melon, Apple,
  Other, Mission, Debit, Vital, "us").
- **Prices:** only explicit amounts ("under 20", "between 10 and 20"); vague
  words like "cheap" are ignored, because any threshold would be arbitrary.
  Dataset prices are US dollars and the number is not converted, so "under
  20 euros" is read as under $20 — a limitation to state.

## 2026-10-21 — S1: evaluation protocol (`make eval`)
- **Input:** `data/queries/{test,dev}_queries.csv` (wine_id, query), written in
  S2. Until it exists, `make eval` stops without producing numbers.
- **Fitting:** every model is fitted with the **test wines held out**, also
  when evaluating on the dev split.
- **Output:** `results/ablation.csv` (one row per model) and
  `results/ablation_by_band.csv` (per variety band); `_dev` for the dev split.
- **Robustness (option D):** tail share is also reported with the tail at
  ≤ 5 and ≤ 20 winery reviews (`eval.robustness_tail`), to show the
  conclusions do not depend on the threshold of 10.
- **ILD** uses the SBERT embeddings for all four models (see metric
  definitions), so `make eval` needs the embedding cache.

## 2026-10-21 — S2: casual queries (student decisions D1–D3, D6, D7)
- **D1 — who writes the queries:** an LLM writes all 300 casual queries
  (200 test + 100 dev). About 30 hand-written queries from novices on test
  wines serve as a validity check (`results/llm_vs_human.csv`).
- **D2 — which LLM:** a local model via Ollama, run on the student's laptop
  (8 GB RAM): **Llama 3.2 3B Instruct**. Candidates considered: Qwen2.5 7B
  Instruct and Llama 3.1 8B Instruct (both need ~16 GB). Temperature 0, fixed
  seed; the exact tag, model digest and Ollama version are pinned in
  `config.yaml`. Every output is cached in `data/llm_cache/` (JSON keyed by a
  prompt hash) and committed: temperature 0 + seed is reproducible on the
  same machine and Ollama version, not guaranteed elsewhere, so the cache is
  the record of the queries.
- **D3 — vocabulary check, two tiers** (`data/wine_vocab.txt`): "expert"
  terms are banned from queries; "everyday" taste words (sweet, dry, fruity,
  light, ...) are allowed. The student approves every word.
  - "oaky", "tannic" and "acidic" are in the **banned** tier for queries; a
    novice would more likely say "woody", "drying" or "sour". Refinement
    phrases are not queries, so the check does not apply to them.
- **D6 — human protocol:** the participant reads the tasting note once, the
  note is hidden, then they write the query in their own words.
- **D7 — test queries describe taste only:** no occasion, food or price.
  **Colour words are allowed** ("red", "white", "sparkling"): they are
  everyday words a novice would use, and forbidding them would leave the
  Attribute baseline almost nothing to read.
- **Leak check:** besides the vocabulary check, a query must not contain its
  own wine's variety, winery, region, province, country or designation, so
  "no name, region or variety" is verified, not only instructed.
- **Retries:** on a violation, the retry prompt names the banned words that
  were used and asks for a rewrite (up to 3 retries, then the query is
  flagged). With temperature 0, repeating the same prompt would repeat the
  same answer; the retry prompt is deterministic and cached.
- **Copying from the note:** `results/queries_quality.csv` also reports the
  share of each query's content words that appear in its tasting note, for
  LLM and human queries alike. Limitation: the LLM sees the note while
  writing; humans write from memory (D6).

## 2026-10-21 — S2: splits
- The test (200) and dev (100) wines from S0 are kept unchanged. The S0 dev
  set already meets the S2 requirement (drawn from non-test wines,
  stratified like the test set).
- **Training** = catalogue minus test wines (as in S1). Direction vectors are
  built from training notes; the step size is tuned on dev queries; test is
  never used for either.

## 2026-10-21 — S2: refinement (student decisions D4, D5)
- **D4 — traits:** 6 taste traits in both directions — sweeter / drier,
  lighter / heavier, more / less fruity, oaky, acidic, tannic — plus
  "cheaper" as a price filter, not an embedding shift. Refinement applies to
  the Semantic model (the others have no embedding to shift).
- **D5 — split lexicons:** per trait, one word list builds the direction
  vector and a separate, non-overlapping list measures the effect (a test
  checks the lists share no word stem). A sommelier checks ~10 cases later.
- **Direction vector:** mean embedding of training notes containing a build
  word minus the mean of those without, scaled to length 1. "More X":
  q' = normalise(q + α·d); "less X": −d.
- **Negation guard:** a lexicon word right after "not", "no", "without" or
  "never" does not count, when building or when measuring.
- **Step size α:** one value for all traits, chosen on dev from
  {0.05, 0.1, 0.2, 0.3, 0.5}: the **smallest** α whose mean directional
  success is within 2 percentage points of the best — the gentlest shift
  that works. A larger α always "succeeds" more but costs more.
- **Success:** the share of top-5 notes containing a measurement word goes up
  ("more") or down ("less"). Cases where this cannot happen (for "less", no
  top-5 note has the trait; for "more", all five do) are **excluded and
  counted** (`n_eligible`).
- **Controls:** (a) 10 random directions (fixed seed, same α) — success
  should be clearly lower; (b) the cost — the target wine's rank before and
  after (median change; share of cases where it leaves the top 5).
- **"Cheaper":** maximum price = median price of the current top 5; wines
  without a price are excluded.

## 2026-10-21 — S2: implementation details
- **Retries stop early** when the model repeats the same answer: the next
  retry prompt would be identical, and with temperature 0 so would the
  answer. `attempts` counts only genuinely different tries.
- **Numbers and prices:** a query containing a digit or a currency symbol is
  a violation (D7: no price), handled like an expert term.
- **Flagged queries** (still breaking a rule after the retries) are left out
  of `make eval`, `make refine` and `make compare-human`; their number is in
  `results/queries_quality.csv` (`pct_flagged`) and in the log.
- **Copy share:** content words are words of 3+ letters that are not English
  stop words or "wine(s)" (too generic to show copying).
- **Refinement summary:** mean success = mean of the 12 per-refinement rates
  (each refinement counts equally). Random control: 10 random unit
  directions (seed 42), success averaged over them. Cost: rank after minus
  rank before for the target wine, and the share of targets in the top k
  that leave it. ("Cheaper": see the code-review entry below.)
- **α at the edge of the grid:** if the largest α is chosen, `make refine`
  warns; extending the grid must be decided on dev, before looking at test.
- **Sommelier sample:** 10 eligible test cases (seed 42) with the query, the
  refinement and the top 5 before and after, in
  `results/refinement_sommelier_sample.csv`, with empty columns for the
  sommelier's verdict.
- **Human cards:** 30 test wines (at least 5 per band, shuffled). Some notes
  name the grape or region; the instructions ask participants not to repeat
  names, and the leak check flags it if they do (kept as written).

## 2026-10-21 — S2: changes after code review
- **Leak check, partial names (option A-b):** besides full names, the
  distinctive single words of the wine's variety, region and province count
  as leaks ("cabernet" from "Cabernet Sauvignon", "willamette" from
  "Willamette Valley"). Words of 4+ letters only, excluding stop words,
  everyday words and generic place words (valley, county, coast, ...; list
  in `vocab.py`). Winery and designation names are still matched only in
  full, because their single words are often ordinary ("Black Stallion"
  would flag "black cherry"). Rejected (A-a): full names only.
- **Names that cannot be checked:** a name that normalises to fewer than 3
  characters or only to everyday words and stop words ("[+]", "i",
  "Dry White") is skipped; otherwise it would match ordinary text and flag
  harmless queries.
- **"Cheaper" (option B-b):** no success rate — with the maximum price at the
  old median, the new median is lower almost by construction. Instead:
  median price drop (%), mean **relevance cost** (mean cosine similarity of
  the top k to the query, before minus after), and the share of targets that
  leave the top k. Rejected (B-a): keeping the success rate with a label.
- **`attempts`** counts different answers only (a repeated answer is not a
  new attempt), as decided above.
- **The LLM refuses to generate while `llm.digest` is null.** The digest is
  part of the cache key, so pinning it after a run would orphan the cache
  and a re-run could write different queries.
- **LLM vs human, like for like:** HR@k is compared on the same wines (those
  with a usable LLM query) for three sources: `llm`, `human_all` (as
  written) and `human_clean` (human queries passing the same checks). The
  quality table uses all LLM queries of the human wines, flagged included,
  and counts the wines lost because their LLM query was flagged.

## 2026-11-12 — After the supervisor meeting (Nov 2026)
The supervisor asked for five things; the student approved these choices
("all recommended", 12 Nov 2026). `CLAUDE.md` scope updated accordingly.

- **Roger Voss's review count: checked, real.** He wrote most French and
  nearly all Portuguese reviews (`results/eda/taster_by_country.csv`), spread
  over about a decade of vintages. Limitation to state: with one critic per
  region, a text model can partly learn a critic's writing style.
- **"Reviews with no taster":** the reviewer's name is missing mainly for
  older vintages (`results/eda/missing_taster_by_vintage.csv`); the reviews
  themselves exist.
- **A — consumer data (option A1):** no scraping of Vivino (terms of service;
  CLAUDE.md). Use the published open dataset **X-Wines** (de Azambuja, Morais
  & Filipe 2023, CC0) for **analysis only**: long tail and sparsity in real
  consumer ratings. Rejected (A2): a collaborative-filtering baseline on it —
  CF stays OUT unless agreed with the supervisor.
- **B — 1,000 simulated queries (option B1):** written by **Gemini's free
  tier** (supervisor's suggestion; key as a GitHub secret, never in the
  repo), every answer cached and committed (rule 2). To get 1,000 *different*
  queries reproducibly, 1,000 "briefs" are built by combining facets with the
  fixed seed (`data/simulation_facets.yaml`), and the LLM only phrases each
  brief as a sentence. These queries have no correct wine, so they measure
  **coverage, diversity, tail share, Gini and novelty, not accuracy**; they
  complement the 300 self-retrieval queries (S2), they do not replace them.
  Rejected (B2): the local Ollama model — too slow for 1,000 queries.
- **C — content of simulated queries (option C1):** broader than the test
  queries (occasion, budget and country allowed), still novice language: the
  expert-word check applies, with feedback retries; failures are flagged,
  excluded and counted. Rejected (C2): taste only.
- **D — extra embedding models (option D1):** first an open model that runs
  on GitHub Actions without a key (`BAAI/bge-small-en-v1.5`), then Gemini
  embeddings if the free quota covers ~120,000 notes. This adds models to the
  original four; ILD keeps using the MiniLM embeddings for every model
  (decision of 21 Oct). Rejected (D2): Gemini embeddings only.
- **E — map (option E1):** a comparison note of three Python map libraries
  and one mock-up: a real map of where recommended wines come from, plus a
  "where to buy" layer with invented pins labelled MOCK. Maps stay OUT of
  the core (Future Work).
- **Metrics for the simulated study, fixed before any result:** catalogue
  coverage (wines), winery coverage, variety coverage, tail share (also at
  ≤ 5 and ≤ 20), Gini at wine and winery level, novelty, ILD — the same
  definitions as `make eval`, plus a coverage curve (distinct wines after n
  queries).

### Implementation details (S2b, 13 Nov 2026)
- **One list of models everywhere:** `build_models(cfg)` returns Popularity,
  TF-IDF, Attribute, Semantic and every entry of `extra_embedding_models`;
  the demo, `make eval`, `make eval-simulated` and `make compare-human` all
  use it. Refinement stays on Semantic (MiniLM) only, as decided on 21 Oct.
- **Query instruction for bge:** the model's authors recommend putting
  "Represent this sentence for searching relevant passages: " in front of
  short queries, not in front of the documents (`query_prefix` in
  `config.yaml`). Followed as documented, not tuned.
- **Briefs:** one `experience`, one `kind`, and each optional wish with its
  own probability (`chance` in the facets file). A sweet dessert wine never
  gets a sweetness wish (it would contradict itself). Duplicated briefs are
  redrawn, so the 1,000 briefs are all different. The facet lists were
  drafted by Claude and are the student's to edit; changing them changes the
  briefs, the prompts and therefore the cache.
- **Checks on simulated queries:** only the expert-word check (and "no text
  at all"). The leak check of S2 does not apply: there is no target wine
  whose name could leak. Country names are allowed by decision C1.
- **Gemini as the LLM:** called through its HTTP API with temperature 0 and
  the fixed seed; the pinned model name is part of the cache key.
  `simulation.llm.model` stays `null` until the exact name from the course
  notebook is set; `make simulate` refuses to run before that. The free tier
  limits requests per minute and per day, so the code pauses between calls
  and a run that hits the limit can be continued later from the cache.
- **Extra columns in `simulated_coverage.csv`:** `slots` (queries × k) and
  `distinct_wines`. Coverage has a ceiling of slots / catalogue size (about
  4% for 1,000 queries and k = 5), so models are compared with each other,
  not against 100%.
- **Trial runs** (`LIMIT=N`) save only the LLM answers; their tables are not
  results.
- **X-Wines analysis (`make xwines`):** the authors publish three versions.
  Only the 100-wine Test sample is in their GitHub repository; Slim and Full
  are on their Google Drive and must be downloaded by hand into
  `data/raw/xwines/` (not committed; names and SHA-256 go to
  `results/xwines/data_manifest.json`). Test and Slim are samples picked by
  the authors, so only the **Full** version shows the real distribution: the
  script warns, and marks the manifest, when a smaller version is used. No
  result from the Test sample is committed. A wine with no rating counts as
  0; a user who rated several vintages of one wine counts once for density;
  "few ratings" uses the thesis's tail threshold (`tail.max_reviews`). The
  same table shows Wine Enthusiast reviews per winery and variety, so the
  two long tails can be compared side by side. X-Wines wines are **not**
  matched to Wine Enthusiast wines and no model uses the ratings.
- **Map mock-up (`make map-mockup`):** built with **plotly**, chosen after
  comparing folium, plotly and pydeck (`docs/map_libraries.md`): it places
  countries from their ISO code, so the "where from" map needs no
  coordinates (the dataset has none), and it is supported directly by both
  Streamlit and Gradio. Map 1 (real): countries of origin of the top k for
  one demo query and one model, named in the title. Map 2 (MOCK): four
  shops invented in the code, each pin and the title labelled MOCK, plus a
  banner on the page. Country level only: finer places would need geocoding
  (an external service), which stays Future Work. The country-to-ISO table
  (`data/country_iso3.csv`) was written by Claude from the ISO 3166 standard
  ("England" is mapped to GBR, "Macedonia" to MKD).

## 2026-11-14 — Gemini model for the simulated queries
- **Model: `gemini-3.6-flash`** (student's decision). The course notebook
  uses `gemini-2.5-flash`, which Google has retired ("no longer available to
  new users"). Of the current models tested with one small request each,
  `gemini-3.8-flash` (Google's suggested replacement) returned "high demand"
  errors, also after several minutes of retries; `gemini-3.6-flash` and
  `gemini-3.5-flash-lite` answered. Phrasing a short brief as one or two
  sentences does not need the newest model, and 1,000 requests on an
  overloaded model would take many runs. Rejected: `gemini-3.8-flash`
  (availability), `gemini-3.5-flash-lite` (smaller model, kept as fallback).
  The exact name is used, not an alias: `gemini-3.5-flash` was answered by
  version 3.6 in the test. The model name is part of the cache key, so every
  cached answer records which model wrote it.
- **Changed the same day to `gemini-3.5-flash-lite`** (student's decision).
  The trial showed the free-tier limits in Google AI Studio: `gemini-3.6-flash`
  and `gemini-3.8-flash` allow 5 requests per minute and 20 per day, so 1,000
  queries would take about two months. The two "lite" models allow 15 per
  minute and 500 per day, so the study takes about three daily runs. Chosen:
  `gemini-3.5-flash-lite` (answered in the test). Rejected:
  `gemini-3.1-flash-lite` (older, "high demand" in the test); splitting the
  queries over two models (harder to defend); fewer queries. The few answers
  already written by 3.6 Flash are not used: the cache is keyed by model. The
  pause between calls is 5 seconds, under 15 requests per minute.
- **Plausible briefs (option B, student's decision after the trial of 20).**
  Fully random combinations gave requests no customer would make (a white
  wine that tastes like coffee, a rosé that tastes like mushrooms). The
  facets file now lists, per kind of wine, the flavours, weights and feels
  that are not offered (`not_for`); "any kind of wine" has no limits. The
  lists were drafted by Claude and are the student's to edit. Rejected (A):
  keeping it fully random. The trial answers written before this change are
  not part of the study unless the same brief comes up again.

## 2026-11-16 — Simulated study run; model versions pinned
- **Run:** the 1,000 simulated queries were written over three daily runs
  (free-tier limit of 500 requests per day) and evaluated in the run of
  16 Nov 2026. Queries: `data/queries/simulated_queries.csv`; results:
  `results/simulated_*.csv`, `results/fig_simulated_coverage.png`.
- **Model versions pinned** in `config.yaml` from
  `results/simulated_model_revisions.txt`, i.e. the versions that produced
  the results. Pinning after the run changes no number; it makes later runs
  use the same versions.
- **"Wedding toast":** the occasion contains "toast", which is on the
  expert list ("toasty oak"). Queries for this occasion needed one retry each
  and all passed after it; the retry rate in
  `results/simulated_queries_quality.csv` is caused by this. Left as it is:
  changing the wish now would rewrite queries already written.
- **Cache entries not used by the study:** the cache also holds the answers
  of the first trials (`gemini-3.6-flash`, and the 3.5 Flash Lite trial before
  the per-wine-type limits). They are kept as the record of what the LLM
  wrote, but they belong to no brief of the final study.

## 2026-11-16 — S2 queries and evaluation run on GitHub instead of the laptop
- **What:** the casual test/dev queries (Llama 3.2 3B through Ollama), the
  embeddings, `make eval`, `make eval-dev`, `make refine`, the demo and the
  X-Wines analysis run in the workflow "S2 evaluation" on GitHub's machines,
  at the student's request, so the results exist before the supervisor
  meeting of 16 Nov 2026.
- **Same method as D2:** same model tag, temperature 0, fixed seed, same
  prompts and checks. The digest and Ollama version are read from the
  machine that ran the model and pinned in `config.yaml` by the workflow,
  exactly as the student would on the laptop. The cache in `data/llm_cache/`
  remains the record of every answer.
- **Difference:** the answers were written on a Linux CPU machine, not the
  student's Mac. Temperature 0 is reproducible on the same machine and Ollama
  version only; a laptop re-run could word some queries differently. The
  committed cache is what the results are based on.
- **X-Wines:** the Full version is downloaded from the authors' Google Drive
  (CC0) inside the workflow; the data is not committed, only
  `results/xwines/`.
- **Not run:** `make compare-human` (no hand-written queries exist yet).

## 2026-11-16 — S3 chat prototype (first version)
- Approved by the student the same day, for the supervisor meeting. Streamlit
  (pinned), `make app`: request → top k of the chosen model → refinement →
  the tasting notes. Same models and fitting as `make eval`.
- Refinement in the prototype: the taste buttons use the direction vectors of
  `make refine` (Semantic models only, as decided in S2) with the alpha chosen
  on dev (`results/refinement_alpha_dev.csv`); until that file exists the
  screen says the step size is a placeholder. "Cheaper" = at most the median
  price of the wines on screen, as in `make refine`.
- Not yet: the LLM explanation (rag.py, grounded in the retrieved notes) and
  bottle images. The screen shows, instead, the words each note shares with
  the request, labelled as a prototype hint.
- `requirements.lock.txt` does not list Streamlit's own dependencies yet; it
  is regenerated on Python 3.11 with the other pending lock update.
- **Look: "French Maison"** (student's design brief, 16 Nov 2026): palette
  (burgundy #49272D, champagne cream #F8F4EB, antique gold #B59A68, ivory,
  charcoal), Cormorant Garamond for titles and wine names, Inter for text,
  thin gold borders, pastel badge per wine category (red, white, rosé,
  sparkling; from `data/variety_colour.csv`). Visual only: nothing changes
  what is recommended. The parts of the brief outside the frozen scope
  (spirits, "My Cellar", purchasing, a questionnaire replacing the free-text
  request) are not built; they wait for the student's decision.

## 2026-11-16 — First S2 results: observations and open decisions
Results of the cloud run (`results/ablation*.csv`, `results/refinement*.csv`,
`results/queries_quality.csv`). Recorded here because they raise decisions;
the numbers stay in the files.
- **Exact-wine test:** TF-IDF has the highest HR@5 and NDCG@5 on the test
  queries; both semantic models are lower. Likely causes: the LLM queries
  copy part of the note's wording (`copy_share_*`), which favours keyword
  matching, and one correct wine among ~120,000 penalises models that return
  similar but different wines. Not changed after seeing the result.
- **Open (student and supervisor to decide):** add graded relevance
  (sommelier ratings of the top 5, already planned) and/or a closeness
  measure (rank of the target, hits in a larger top k). Any new metric must
  be fixed before its numbers are looked at.
- **Refinement:** alpha chosen on dev is the largest value in the grid
  (`make refine` warns about this). Open: extend the grid, decided before
  looking at the test results again.
- **The app shows Sentence-BERT only** (student's decision, 16 Nov 2026).
  Gemini embeddings will be added as the single alternative engine later.
  The baselines (Popularity, TF-IDF, Attribute) and bge-small remain in the
  evaluation tables; whether the thesis comparison changes is a separate
  question for the student and supervisor.

## 2026-11-16 — Plan after the supervisor meeting of 16 Nov ("all recommended")
The supervisor offered four options for the next two weeks (collaborative
filtering, explaining the metric columns, LLM-as-a-judge, images) and asked
for top 10 next to top 5. The student chose to do all of them, in this order:
(1) top 10 + metric definitions, (2) LLM-as-a-judge, (3) collaborative
filtering on X-Wines, (4) Gemini embeddings, (5) images. Decisions, all as
recommended:
1. **k:** report k = 5 and k = 10. k = 5 stays the primary cut-off for the
   accuracy metrics (decided in S1, before any result); k = 10 answers the
   supervisor's question on breadth. Rejected: 10 only; 5/10/20.
2. **Judge model:** `gemini-3.1-flash-lite`, a different model from the one
   that wrote the simulated queries (`gemini-3.5-flash-lite`), to limit
   self-preference, with its own free quota. Temperature 0, cached, pinned.
   Rejected: the same model as the query writer.
3. **Query tiers** (from the wishes recorded in each brief): basic = 1–2
   wishes besides the kind of wine and no occasion; medium = 3–4 wishes and
   no occasion; complex = an occasion plus at least 2 other wishes. 50 per
   tier, drawn with the seed. As in Zhen's thesis (150 queries, 3 tiers).
4. **Judge validation:** the student scores 30 sets by hand; agreement with
   the judge is reported. Rejected: sommelier only; no check.
5. **CF data:** X-Wines Full, users with at least 5 ratings, a random sample
   of 50,000 of them (fixed seed), so it runs on GitHub's machines.
   Rejected: Slim (too small); all users.
6. **"Liked" in CF:** a rating of 4 or more. Rejected: ≥ 4.5; raw scores.
7. **Gemini embeddings:** `gemini-embedding-001`, 768 dimensions. Rejected:
   3,072 dimensions (4× the storage); `gemini-embedding-2`.
8. **Images:** bottle-shape illustrations by region/style, plus X-Wines label
   images (CC0, Slim version) for wines matched by name. Rejected: X-Wines
   labels only (they show other wines).
- **Scope change, approved by the student after the supervisor proposed it
  (16 Nov 2026):** collaborative filtering moves from OUT to IN, as a
  separate experiment on X-Wines (Wine Enthusiast has one review per wine,
  so CF cannot run on it). `CLAUDE.md` updated.
- **Streamlit moved to `requirements-app.txt`** (16 Nov 2026): Streamlit
  1.65 requires pyarrow < 26, which conflicts with the pipeline's pin
  (pyarrow 26.0.0) and broke every workflow's install. The app gets its own
  file (pyarrow 25.0.1); the pipeline's pins are unchanged.
- **X-Wines CF experiment, implementation choices** (16 Nov 2026, within the
  approved plan): one rating per (user, wine), the latest (several vintages);
  split by time, each user's latest rating held out, evaluated only if it is
  liked (≥ 4), at most 10,000 evaluated users (seeded); models popularity,
  item-kNN (cosine), PureSVD with 64 factors (Cremonesi et al. 2010) and a
  TF-IDF content model on X-Wines attributes; standard settings, not tuned
  (as for TF-IDF and Sentence-BERT). Long tail on X-Wines = wines outside
  the head holding 80% of training likes (Pareto), because the Wine
  Enthusiast rule (winery with ≤ 10 reviews) does not fit a dataset where a
  winery can have 98,000 ratings. Cold-start groups: users by training
  ratings (4–9, 10–29, 30+); target wines by training likes (0, 1–9,
  10–99, 100+).
- **Gemini embeddings, implementation** (16 Nov 2026, within the approved
  plan): notes sent 100 per request with task type RETRIEVAL_DOCUMENT,
  requests with RETRIEVAL_QUERY, 768 dimensions, normalised. Note batches are
  saved as they finish, so the free quota can be spread over several runs;
  query embeddings are cached in `data/llm_cache/` and committed. The model
  is called `semantic_gemini` and stays `enabled: false` (left out of every
  comparison) until all notes are embedded, so no other run calls the API by
  accident.
- **Label images, stricter matching** (16 Nov 2026): the first run matched
  on a shared grape word and gave one Georges Duboeuf label to 162 different
  Duboeuf wines, which would show the wrong bottle. A match now needs every
  distinctive word of the X-Wines wine name (not a grape, not "red",
  "reserva", ...) in the Wine Enthusiast title, the same winery and a listed
  vintage; a name made only of a grape never matches. Photos are stored as
  320-pixel JPEG thumbnails (the originals totalled ~580 MB).
- **Real bottle photos** (student's request and approval, 16 Nov 2026):
  real photos everywhere are not legally possible (shops' terms forbid
  copying, CLAUDE.md), so: (1) X-Wines bottle photos (CC0) for every wine
  that matches; (2) for the demo set, candidate photos from Open Food Facts
  (CC BY-SA, credit required) that the student approves one by one in
  `data/images/photo_review.csv` before they are used, each credited in
  `data/images/sources.csv`; (3) the drawn bottle for every other wine. The
  app prefers an approved photo, then an X-Wines photo, then the drawing.
  Rejected: AI-generated "photos" (not the real bottle).
- **Open Food Facts photos: none usable** (16 Nov 2026). Searched for the 25
  wines the app's demo shows: 23 candidates, none of them the actual bottle
  (supermarket products of the same grape, or another wine of the same
  producer). None was put to the student for approval. Result: 227 wines
  have a real X-Wines photo (91 distinct bottles, same wine across
  vintages), every other wine the drawn bottle. `make photos` stays
  available for wines the student adds to `data/images/demo_extra_ids.csv`.
- **Featured bottles** (student's decision, 17 Nov 2026): the app's start
  page and the prototype page show 8 wines that have a real X-Wines photo,
  one per photographed bottle (its best-rated vintage), alternating
  red / white / sparkling, order drawn with the seed. Recommendations
  themselves are unchanged: real photo where one exists, drawn bottle
  otherwise.
- **Gemini embeddings: free tier only for now** (student, 17 Nov 2026); the
  full catalogue needs ~120 days of free quota, so option A (billing) is
  set aside. Choice between B (open EmbeddingGemma) and C (Gemini API on a
  10,000-wine sub-catalogue) pending.
- **Gemini embeddings on a 10,000-wine sub-catalogue** (student's decision
  C, 17 Nov 2026). Every test and dev wine (300, the S2 query targets) plus
  9,700 wines drawn at random with SEED 42, listed once in
  `data/processed/subcatalogue_ids.csv`. Every model of the main comparison
  (Popularity, TF-IDF, Attribute, Sentence-BERT, bge-small) plus Gemini is
  refitted on these wines, test wines held out, and evaluated on the S2 test
  queries and the ~1,000 simulated queries (top 5 and top 10):
  `make gemini-subcatalogue` → `results/subcatalogue/`. Coverage is relative
  to the 10,000 wines; tail share and novelty count winery reviews in the
  full catalogue, so "tail winery" keeps its meaning. These numbers compare
  models within this study only, not with the full-catalogue tables (a
  smaller catalogue makes the exact-wine test easier for every model).
  Cost: 10,000 notes + ~1,200 queries ≈ 11,200 embedding requests, about
  12 daily runs of the free quota (one minute between batches of 100).
  Rejected: B, the open EmbeddingGemma on the full catalogue (it would not be
  the Gemini API the supervisor asked about). Gemini stays out of the
  full-catalogue tables.
- **Judge finished; blind validation sheet** (18 Nov 2026). The judge ran
  in three daily runs (free quota) and all 900 set answers and 150 pairwise
  answers are cached; results in `results/judge/`. The validation sheet for
  the student no longer shows which model made each list (it did, in a
  column named model_hidden): the model is in `validation_key.csv`, joined
  back by case number in `make judge-agree`, so the hand scores are blind.
- **S3 plan: grounded explanations** (student, 19 Nov 2026, "all
  recommended"). D1: explanations by Gemini Flash-Lite (`gemini-3.1-flash-lite`,
  free tier, temperature 0, cached). Rejected: the local Llama 3.2 3B (weaker;
  the app would need Ollama running). D2: the app's and worked example's
  engine is a config switch, `rag.engine`, Sentence-BERT until the Gemini
  sub-catalogue results are in; bge-small (preferred by the judge) is
  available through the same switch. D3: one intro sentence plus one sentence
  per wine, each quoting 3–8 words of that wine's note; the prompt holds only
  title, grape, country, price and note, and forbids changing the order. D4:
  the student annotates all 50 explanations in
  `results/faithfulness_sample.csv` (faithful yes / partly / no, claims not
  in the notes); an automatic column counts quotes found word for word in
  the notes. If the LLM cannot answer, the app shows the shared-words hint,
  labelled as such. Worked-example persona: Lucía, 24, new to wine, fruity
  and not too dry, about $20 (budget filter $20), refinement "sweeter"; the
  request passes the vocabulary check (no expert terms).

- **Faithfulness annotation rule** (student, 19 Nov 2026, "confirmed,
  glosses don't count"). In `results/faithfulness_sample.csv`: *yes* = every
  claim about the wine is in its note; *partly* = mostly grounded but at
  least one claim about the wine is not in the note (written in
  `claims_not_in_notes`); *no* = a claim contradicts the note or describes
  the wrong wine. Beginner definitions of general wine words (e.g. what
  acidity means) are not counted as claims about the wine, because the
  prompt asks for them; a definition that is wrong is noted in
  `claims_not_in_notes` but does not change the label. Reason: the label
  measures grounding in the retrieved note, not general wine knowledge.
  Example of *partly*: "a rosé, which is a pink wine made from red grapes"
  (a fact about the wine's making, not in the note).

## 2026-11-28 — Human and second-LLM checks of the judge and the explanations

- **Decision** (student, 28 Nov 2026, "both"): the 30 judge validation cases
  and the 50 faithfulness cases are labelled twice: first by the student,
  then by an LLM from a different family than Gemini (the judge and the
  explanation writer are both Gemini), using the same rubric. Guides and
  prompts: `docs/judge_validation_guide.md`, `docs/judge_validation_llm_prompt.md`,
  `docs/faithfulness_guide.md`, `docs/faithfulness_llm_prompt.md`.
- **What is reported:** the student's labels are the thesis figures (judge
  agreement with a person; faithfulness rate). The LLM labels are reported
  separately as agreement between annotators, never as human validation.
- **Order:** the student labels first, so the LLM answers do not influence
  the hand labels.
- **Reason:** an LLM checking an LLM only shows that two models agree; with a
  model from another family it at least shows the result does not hinge on
  one model's quirks. The hand labels are what the thesis can call validation.
- **Caveat:** the chat answers are not pinned or cached like pipeline calls
  (CLAUDE.md rule 2); the answer files, with model name and date, are
  committed as the record.

## 2026-11-28 — Order of the checks changed: LLM now, hand labels in January

- **Decision** (student, 28 Nov 2026, "for now we just do the llm judging
  ... for the next meeting back in january I'll rate myself too"): for the
  meeting of 30 Nov only the second LLM (a non-Gemini model) labels the 30
  judge cases and the 50 explanations. The student labels both sheets
  before the January meeting. This changes the order of the previous entry;
  everything else in it stands.
- **Consequence for reporting:** until January, the only figures are
  agreement between two LLMs (second LLM vs judge) and the second LLM's
  faithfulness rate, reported as such, never as human validation.
- **Keeping the hand labels blind:** the student labels from
  `data/judge_validation_filled.csv` and `data/faithfulness_filled.csv`
  without opening `data/judge_validation_llm.csv`, `data/faithfulness_llm.csv`
  or the result files built from them.

## 2026-11-28 — Prompt fix for the explanations, under test

- **Request** (student, 28 Nov 2026, "try the prompt fix for the intro
  sentence"), after the second LLM's faithfulness labels
  (`results/faithfulness_summary.csv`): every *no* came from the intro
  describing the wines as a group; most *partly* from words like juicy,
  light or not sweet that the note does not use.
- **Change, as a separate prompt** `rag.prompt_v2` (the original `prompt`
  is kept, so the earlier results still regenerate and the app is
  unchanged until the student chooses):
  1. the intro only restates the request; it must not describe the wines
     (no number, kind, price, "all", "popular");
  2. sweet, dry, light, full-bodied, juicy, creamy, smooth, strong, nutty or
     popular only when the wine's own note says so;
  3. re-read the note before saying it does not mention something ("dry"
     answers sweetness).
- **Test:** the same 50 requests and the same top-5 wines, only the prompt
  differs (`make faithfulness-v2` → `results/faithfulness_sample_v2.csv`).
  The second LLM labels v2 with the same rule → `data/faithfulness_v2_llm.csv`,
  `make faithfulness-summary-v2` → `results/faithfulness_summary_v2.csv`.
- **Limitation:** the annotator knows which version it is labelling, so the
  comparison is not blind; the student's January labels should cover both.
- **Switch rule, fixed before the v2 results were seen** (student, 28 Nov
  2026, "if it's better, switch the app to prompt_v2"): the app moves to
  `prompt_v2` only if, against `results/faithfulness_summary.csv`, (1) the
  share of *yes* rises, (2) the share of *no* does not rise, (3) there are no
  more fallbacks, and (4) the share of quotes found word for word in the
  notes does not fall. Otherwise the app keeps `prompt`.
- **Outcome** (28 Nov 2026, `results/faithfulness_v1_vs_v2.csv`): conditions
  1–3 hold (more *yes*, fewer *no*, no fallbacks in either). Condition 4
  fails narrowly: each version has exactly one quote not found in its note,
  but v2 writes fewer quotes, so its share is slightly lower. By the rule
  fixed in advance, **the app keeps `prompt`**. Whether that one-quote
  difference should count is the student's call; if the student overrides
  the rule, switching means pointing `app/chat.py` and the worked example at
  `prompt_v2` and rerunning `make worked-example`.

## 2026-12-20 — Plan after the supervisor meeting of 30 Nov 2026

Student's answers (20 Dec 2026) to the four open points of the meeting summary:

- **"Pure SBD" = PureSVD**, the collaborative model on X-Wines. **A hybrid is
  added** (scope change): a weighted blend of the PureSVD and content scores
  on X-Wines, the weight chosen on a validation split of the training users,
  never on the evaluated users.
- **One unified metrics table in two blocks with the same columns**: a Wine
  Enthusiast block (Popularity, TF-IDF, Attribute, Sentence-BERT, bge-small,
  Gemini) and an X-Wines block (Popularity, item-kNN, PureSVD, content,
  hybrid). The best value is highlighted within a block, never across blocks:
  the two datasets answer different tasks (text request vs rating history).
- **Query difficulty tiers** (easy: occasion or category; medium: one sensory
  descriptor; hard: region or grape) are a separate, seeded, template-generated
  benchmark `query_set_v1`, **exempt from CLAUDE.md rule 5 for the hard tier
  only**; the casual test queries and their vocabulary check are unchanged.
- **Personalization** = 1 − the mean overlap between pairs of users' top-10
  lists (share of shared wines; Zhou et al. 2010), on a seeded sample of pairs.
- **Onboarding questionnaire for the cold start** (the student's proposal of
  30 Nov, endorsed by the supervisor): moves into scope, evaluated on
  simulated users against a random cold start.

Corrections to the meeting summary, checked against the data:
- Wine Enthusiast has one review **per wine** (by 19 named critics), not one
  per critic; that is why CF cannot run on it.
- "Very few items have 0 likes" holds for the **held-out target wines** of
  the CF test (`results/xwines_cf/by_item_group.csv`), not for the catalogue:
  32,306 of 100,646 X-Wines wines have no like in training
  (`results/xwines_cf/data_summary.csv`).
- The 512-token limit is model-specific; the real limits of the models used
  are checked in the TF-IDF-vs-embeddings diagnosis, not assumed.

## 2026-12-20 — Rubric v2 applied to the 150-request judge study

- **Decision** (student, 20 Dec 2026, "Apply rubric v2"), after the
  calibration (`results/judge/calibration/`, `docs/rubric_changelog.md`).
- **How:** the same 900 lists judged under v1 (150 requests × 5 models +
  random, read from `results/judge/items.csv`) are judged again under v2;
  no model is refitted, so v1 and v2 score identical lists.
  `make judge-v2` → `results/judge/v2/`.
- **Reporting:** v1 and v2 side by side in the thesis, with the disclosure
  that v2 was written after the v1 results were seen and calibrated on a
  separate sample. v1 results are kept unchanged.
- **Cost:** ~900 Gemini calls, about two days of the free quota; the run is
  resumable from the cache.

## 2026-12-26 — Fairer baselines for the onboarding test

- **Request** (student, 26 Dec 2026, "write the fairer onboarding baseline
  test"): random is an easy baseline, and the type match is partly built in.
- **Two baselines added.** `popular_in_style`: the most-liked wines of the
  chosen style. `popular_in_answers`: the most-liked wines that match all the
  answers, so it has the same information as onboarding and differs only in
  how it ranks. Likes come from training, minus the user's own.
- **Two samples.** The first 50 users are kept. The 10,000 evaluated users of
  the CF experiment are added, because with 50 users one hit moves HR by 2
  points.
- **How to read it, fixed before the run.** The large sample decides. The
  content profile is better than a baseline on a metric only if the 95%
  interval of the paired difference (`results/onboarding_comparison.csv`) is
  above zero, and worse if it is below zero. If `popular_in_answers` wins on
  HR, the honest conclusion is that the *questions* help but the content
  *ranking* does not add accuracy; its breadth (`distinct_wines`) is then
  reported next to it.
- **Outcome** (26 Dec 2026, GitHub run 52008695346): on the 10,000 users
  `popular_in_answers` is better than the content profile on HR, type match
  and grape match; `popular_in_style` is better on HR and type match, worse on
  grape match. By the rule above, the content *ranking* does not add accuracy;
  it shows more different wines. Whether the *questions* help beyond plain
  popularity was not tested, so the "questions help" half of the rule's
  wording is claimed against random only. The 50-user figures for onboarding
  and random are unchanged.

## 2026-12-26 — Onboarding: mix of popularity and content profile

- **Request** (student, 26 Dec 2026, "try the popularity and content profile
  mix for onboarding"), after popularity beat the content profile.
- **Method.** Only wines that match all the answers are ranked, by
  w * popularity + (1 - w) * closeness to the profile. Popularity is
  log(1 + likes), and both parts are stretched to 0-1. At w = 1 the mix is
  exactly `popular_in_answers`, so the comparison isolates the profile.
- **Weight.** Chosen from 11 values by HR@10 on 10,000 users who are in
  neither evaluated sample; ties go to more content, as in the hybrid.
  10,000 and not 2,000 because hits are rare here (about 1 in 100 users).
- **How to read it, fixed before the run** (10,000 evaluated users, mix minus
  `popular_in_answers`, 95% paired interval on HR): above zero, the profile
  adds accuracy; below zero, it costs accuracy; including zero, no difference
  was shown, which is not proof that they are equal. In that last case the mix
  is preferred only if it also shows more different wines and a larger
  long-tail share. If the chosen weight is 1, the profile adds nothing to HR.
- **Outcome** (26 Dec 2026, GitHub run 52009705875): the chosen weight is 0.7
  (level with 0.9 in `results/onboarding_weight.csv`; the tie rule takes the
  smaller). On HR the interval against `popular_in_answers` includes zero: no
  difference shown. The mix shows slightly more different and long-tail wines,
  so the letter of the rule prefers it, but the gains are too small to matter
  and its grape match is lower. Conclusion reported: the mix does not solve
  the trade-off. The long-tail share, added in this run, shows that the
  content profile's real contribution is reach, not accuracy.
- **Open for the student (14 Jan 2027):** whether onboarding should favour
  hits or the long tail; a weight chosen by HR alone cannot decide that.

## 2026-12-27 — Is the hybrid more accurate than PureSVD? A paired test

- **Request** (student, 27 Dec 2026, "Run the hybrid test"). On the 10,000
  evaluated users the hybrid has 241 hits and PureSVD 227, untested.
- **Sample that decides: fresh users**, all other eligible users of the
  50,000-user sample, seen neither in the evaluation nor in the choice of the
  hybrid's weight. The 10,000 are reported next to them but do not decide,
  because their result was already known when this test was written.
- **Test.** Exact McNemar on HR@10, two-sided, level 0.05: both models rank
  for the same users, so only users where exactly one model hits count. One
  test decides; HR@5 is descriptive. No model or weight is changed.
- **How to read it, fixed before the run.** p < 0.05 and hybrid ahead: the
  hybrid is more accurate. p < 0.05 and behind: it is less accurate, and its
  coverage has a price. Otherwise: no difference shown, which is not proof
  that they are equal; the 95% interval says how large a gap is still
  possible. In every case the coverage gain is a separate result.
- **Outcome** (27 Dec 2026, GitHub run 52077852731,
  `results/xwines_cf/hybrid_vs_pure_svd.csv`): on the fresh users p < 0.05 and
  the hybrid is ahead, so by the rule above it **is more accurate than PureSVD
  at top 10**. The gain is small (`hr_diff`, with its interval). At top 5 no
  difference is shown, and on the 10,000 evaluated users alone none is shown
  either: that sample is too small for a gap of this size. All earlier results
  came out identical in this run.

## 2026-12-27 — Do the onboarding questions beat plain popularity?

- **Request** (student, "test whether the questionnaire beats plain
  popularity"): the gap left open in the report dated 28 Dec.
- **Design.** The ranking stays the same (most-liked wines first) and only the
  questions change: none (`popular_overall`), style (`popular_in_style`), all
  answers (`popular_in_answers`). The difference is then what the questions
  add. The content profile (`onboarding`) is compared with plain popularity too.
- **Sample that decides: fresh users**, all eligible users outside the
  evaluated samples. The 10,000 are shown but do not decide: close figures for
  them were known already (`xwines_cf/summary.csv`, `onboarding_large.csv`).
  The users who chose the mix's weight are included, because none of the
  methods tested here uses that weight.
- **Deciding test, fixed before the run.** `popular_in_answers` against
  `popular_overall`, HR@10, exact McNemar, two-sided, level 0.05. p < 0.05 and
  ahead: the questions help find the wine. p < 0.05 and behind: they hurt.
  Otherwise no difference was shown, which is not proof of equality. The other
  two comparisons are descriptive. Type and grape match are not used to
  decide, because they are partly built into the answers.
- **Outcome** (GitHub run 52160815520, `results/onboarding_questions.csv`):
  the deciding test passes. With all the answers, the popular list finds the
  wine more often than plain popularity. The style question alone shows no
  difference, so what helps is the grape or region. The content profile finds
  it less often than plain popularity. On the first 10,000 users the
  same comparison points the same way but is not significant.

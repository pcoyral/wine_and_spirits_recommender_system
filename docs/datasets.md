# The two datasets

SensoryRec uses two published datasets for two different questions. Every
number below is copied from the results file named next to it.

## Wine Enthusiast (the recommender's catalogue)

- **What it is:** professional tasting notes published by *Wine Enthusiast*
  magazine (Kaggle, "Wine Reviews"), 129,971 rows, 119,954 after cleaning and
  de-duplication (`results/eda/summary.csv`).
- **One review per wine.** Each wine has exactly one tasting note, written by
  one of 19 named critics (20.77% of reviews carry no critic's name). The
  critics are not users: each covers a region, and Roger Voss alone wrote
  19.64% of the reviews (`results/eda/summary.csv`).
- **What it holds per wine:** the note (median 40 words), grape variety
  (707), country (43), province and region, winery (16,755), price and the
  critic's score (80–100 points).
- **Why collaborative filtering cannot run on it:** collaborative filtering
  learns from many people rating the same wines. Here every wine has one
  rating by one critic, so there is no overlap between "users" to learn from.
  What the dataset does have is rich text, which is why SensoryRec is
  content-based: it compares a novice's words with the notes.
- **Long tail:** half the wineries have 3 reviews or fewer (median 3.0;
  4,582 have a single review); the Gini of reviews per winery is 0.6131
  (`results/eda/summary.csv`).

## X-Wines (consumer ratings, the cold-start test bed)

- **What it is:** an open dataset of consumer ratings collected on the web
  (de Azambuja, Morais & Filipe 2023, *Big Data and Cognitive Computing*
  7(1):20), licence CC0. Full version: 100,646 wines from 30,510 wineries in
  62 countries; 21,013,536 ratings by 1,056,079 users, 2012–2021
  (`results/xwines/summary.csv`).
- **Many ratings per user and per wine:** a user gave 11 ratings at the
  median and a wine received 58 ratings at the median
  (`results/xwines/long_tail.csv`). The user × wine matrix is still only
  0.0194% full (`results/xwines/summary.csv`).
- **Why it is the only place collaborative filtering works:** many users
  rate the same wines, so a model can learn "people who liked this also liked
  that". X-Wines has no tasting notes, so the content model there uses the
  wines' attributes (type, grapes, food pairings, body, acidity, country,
  region) instead of text.
- **How it is used:** (1) analysis of consumer long tail and sparsity
  (`make xwines`); (2) collaborative filtering vs content vs a hybrid, by
  cold-start group (`make xwines-cf`); (3) simulated users for the onboarding
  questionnaire (`make onboarding`). It is never mixed with Wine Enthusiast:
  the two have no shared wine IDs.

## The likes distribution (X-Wines, collaborative-filtering sample)

The collaborative-filtering experiment uses a seeded sample of 50,000 users
(at least 5 ratings each); a "like" is a rating of 4 or more.
`results/xwines_cf/likes_distribution.csv` counts the wines by how many likes
they received in training:

| Likes in training | Wines | Share of the 100,646 wines |
|---|---|---|
| 0 (cold) | 32,306 | 32.10% |
| 1–9 | 54,102 | 53.75% |
| 10–99 | 13,602 | 13.51% |
| 100+ | 636 | 0.63% |

Of the 10,000 held-out wines the evaluated users liked next, 320 had no like
in training, 2,749 had 1–9, 5,031 had 10–99 and 1,900 had 100+
(`results/xwines_cf/by_item_group.csv`).

Two different views, not to be confused:
- **Across the catalogue**, about a third of the wines have no like at all
  in the sample and most have 1–9, because 50,000 users cannot cover 100,646
  wines.
- **Among the held-out wines** that the evaluated users actually liked next
  (`results/xwines_cf/by_item_group.csv`), most had 10–99 likes and very few
  had none: people tend to move on to wines others already liked. These few
  "cold" wines are where collaborative filtering scores zero and only the
  content model can find anything.

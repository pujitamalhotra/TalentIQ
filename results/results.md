# Evaluation results

Requirements extracted from JD: SQL, A/B testing, Product strategy, Roadmap ownership, Product analytics, Stakeholder management, Python, LLM knowledge, Agile methodologies

12 synthetic resumes, labels in evaluation/test_dataset.csv (grade>=1 = relevant).
Indicative only: tiny synthetic dataset, not statistically validated.

## Keyword vs semantic (threshold sweep)

| Method            | Threshold   |   Precision@5 |   NDCG@10 |
|:------------------|:------------|--------------:|----------:|
| Keyword baseline  | -           |           0.8 |     0.688 |
| Semantic (MiniLM) | 0.30        |           1   |     0.983 |
| Semantic (MiniLM) | 0.35        |           0.8 |     0.959 |
| Semantic (MiniLM) | 0.40        |           0.8 |     0.977 |
| Semantic (MiniLM) | 0.45        |           1   |     0.989 |
| Semantic (MiniLM) | 0.50        |           1   |     0.996 |
| Semantic (MiniLM) | 0.55        |           1   |     0.994 |

Caution: choosing the best threshold on the same 12 labels is tuning on the test set. Report the sweep, not just the best row, and re-test on new resumes.

## Per-candidate ranks (semantic @ 0.45)

| Candidate | Label | Keyword rank | Semantic rank | Semantic score | Note |
|---|---|---|---|---|---|
| C01 | 2 | 3 | 4 | 54 | strong - uses the exact terms |
| C02 | 2 | 4 | 2 | 65 | strong - uses the exact terms |
| C03 | 2 | 2 | 1 | 83 | strong - technical PM |
| C04 | 2 | 10 | 3 | 59 | strong - reworded (no keywords) |
| C05 | 2 | 12 | 6 | 23 | strong - reworded (no keywords) |
| C06 | 1 | 9 | 8 | 11 | partial - reworded and junior |
| C07 | 0 | 7 | 9 | 6 | weak - developer; mentions working with PMs |
| C08 | 0 | 11 | 11 | 0 | weak - marketing; does mention split testing of emails |
| C09 | 0 | 8 | 12 | 0 | weak - HR admin |
| C10 | 1 | 5 | 10 | 0 | transferable - business analyst |
| C11 | 1 | 6 | 5 | 42 | transferable - project coordinator |
| C12 | 0 | 1 | 7 | 11 | weak - keyword-stuffed skills line; no evidence |

## Failure analysis (fill in after reading the table)

- Which weak candidates (label 0) ranked in the top 5 under each method, and why? Check C07, C08, C12.
- Which reworded strong candidates (C04, C05) did the keyword baseline miss?
- Does the semantic method reward keyword-stuffed skills lines (C12)? Look at its evidence sentences in the app.

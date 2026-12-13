# Evaluation results

Requirements extracted from JD: SQL, A/B testing, Product strategy, Roadmap ownership, Product analytics, Stakeholder management, Python, LLM knowledge, Agile methodologies

12 synthetic resumes, labels in evaluation/test_dataset.csv (grade>=1 = relevant).
Indicative only: tiny synthetic dataset, not statistically validated.

## Keyword vs semantic (threshold sweep)

| Method                        | Threshold   |   Precision@5 |   NDCG@10 |
|:------------------------------|:------------|--------------:|----------:|
| Keyword baseline              | -           |           0.8 |     0.688 |
| Semantic (v1)                 | 0.30        |           1   |     0.983 |
| Semantic (v1)                 | 0.35        |           0.8 |     0.959 |
| Semantic (v1)                 | 0.40        |           0.8 |     0.977 |
| Semantic (v1)                 | 0.45        |           1   |     0.989 |
| Semantic (v1)                 | 0.50        |           1   |     0.996 |
| Semantic (v1)                 | 0.55        |           1   |     0.994 |
| Semantic + skills-list filter | 0.30        |           1   |     0.992 |
| Semantic + skills-list filter | 0.35        |           0.8 |     0.971 |
| Semantic + skills-list filter | 0.40        |           0.8 |     0.977 |
| Semantic + skills-list filter | 0.45        |           1   |     0.989 |
| Semantic + skills-list filter | 0.50        |           1   |     0.998 |
| Semantic + skills-list filter | 0.55        |           1   |     0.996 |
| Hybrid (v2)                   | 0.30        |           1   |     0.985 |
| Hybrid (v2)                   | 0.35        |           0.8 |     0.971 |
| Hybrid (v2)                   | 0.40        |           0.8 |     0.977 |
| Hybrid (v2)                   | 0.45        |           1   |     0.99  |
| Hybrid (v2)                   | 0.50        |           1   |     0.992 |
| Hybrid (v2)                   | 0.55        |           1   |     0.978 |

Caution: choosing the best threshold on the same 12 labels is tuning on the test set. Report the sweep, not just the best row, and re-test on new resumes.

## Per-candidate ranks (threshold 0.45)

| Candidate | Label | Keyword rank | Semantic v1 rank | Hybrid v2 rank | v1 score | v2 score | Note |
|---|---|---|---|---|---|---|---|
| C01 | 2 | 3 | 4 | 2 | 54 | 88 | strong - uses the exact terms |
| C02 | 2 | 4 | 2 | 3 | 65 | 77 | strong - uses the exact terms |
| C03 | 2 | 2 | 1 | 1 | 83 | 100 | strong - technical PM |
| C04 | 2 | 10 | 3 | 4 | 59 | 59 | strong - reworded (no keywords) |
| C05 | 2 | 12 | 6 | 7 | 23 | 23 | strong - reworded (no keywords) |
| C06 | 1 | 9 | 8 | 9 | 11 | 11 | partial - reworded and junior |
| C07 | 0 | 7 | 9 | 10 | 6 | 6 | weak - developer; mentions working with PMs |
| C08 | 0 | 11 | 11 | 11 | 0 | 0 | weak - marketing; does mention split testing of emails |
| C09 | 0 | 8 | 12 | 12 | 0 | 0 | weak - HR admin |
| C10 | 1 | 5 | 10 | 6 | 0 | 37 | transferable - business analyst |
| C11 | 1 | 6 | 5 | 5 | 42 | 42 | transferable - project coordinator |
| C12 | 0 | 1 | 7 | 8 | 11 | 11 | weak - keyword-stuffed skills line; no evidence |

## Failure analysis (fill in after reading the table)

- Which weak candidates (label 0) ranked in the top 5 under each method, and why? Check C07, C08, C12.
- Which reworded strong candidates (C04, C05) did the keyword baseline miss?
- Does the semantic method reward keyword-stuffed skills lines (C12)? Look at its evidence sentences in the app.

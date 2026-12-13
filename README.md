# TalentIQ

**Live demo:** https://talentiq-talentmatch.streamlit.app/

Evidence-based talent matching: moves beyond keyword resume screening by matching job requirements to **evidence sentences** in resumes using semantic embeddings, and explains every score.

> Decision support only. Scores indicate competency alignment with a job description, not probability of job success. All demo data is synthetic.

## What it does (MVP)

1. Extracts structured requirements (skill, category, importance) from a job description; the recruiter can edit them.
2. Matches each resume to each requirement via sentence embeddings (`all-MiniLM-L6-v2`, cosine similarity) and keeps the **evidence sentence**.
3. Scores candidates with a configurable weighted formula `S = Σ wᵢsᵢ` (essential requirements count double).
4. Lists gaps, and **transferable skills** from a hand-curated relation map.
5. Generates interview questions, each traceable to a specific gap, with a rubric.
6. Evaluates semantic vs keyword baseline on hand-labelled data (Precision@5, NDCG@10).

## Run

```bash
pip install -r requirements.txt
python evaluation/evaluate.py
streamlit run app.py
```

## Results
12 synthetic resumes, labels written by the author. Semantic threshold 0.45 unless stated.

| Method | Precision@5 | NDCG@10 |
|:--|--:|--:|
| Keyword baseline | 0.80 | 0.688 |
| Semantic v1 | 1.00 | 0.989 |
| Semantic + skills-list filter | 1.00 | 0.989 |
| Hybrid v2 (keyword hit, else semantic; skills lists ignored) | 1.00 | 0.990 |

The threshold sweep (0.30 to 0.55) is in `results/results.md`. NDCG@10 differences of about 0.01 between methods are noise at this sample size and swap order across thresholds.

### Failure analysis
- **Semantic helped on reworded text:** C04 moved from rank 10 (keyword) to 4 and C05 from 12 to 7.
- **Keyword baseline failed on stuffing:** it ranked C12 (a salesperson with a "Skills:" list) first.
- **v1 missed literal evidence:** C10 scored 0/100 despite "Wrote SQL queries" (similarity 0.42, below the 0.45 threshold).
- **v2 hybrid fixed that:** C10 rose to 37/100, and exact-term evidence lifted C01 to C03 (e.g. C03 from 83 to 100). Ranking metrics barely moved, so the gain shows in score quality, not in these metrics.
- **My hypothesis about the skills-list filter was wrong:** I expected it to fix C12, but C12's score stayed at 11. It came from a false "roadmap ownership" match (similarity 0.48) on "Negotiated annual contracts with procurement teams", not from the skills line.
- **Still unresolved:** that false match, and C05 (strong, reworded) scores only 23, so C10 (partial) ranks above it.
- **Caveats:** synthetic data, author-written labels, thresholds explored on the same data. Indicative only.
- **Next:** a larger labelled set, a stricter per-requirement threshold, and a cross-encoder re-ranker for borderline matches.

## Method

* **Taxonomy:** 38 skills in `data/skills\\\_taxonomy.csv` (category, synonyms for the keyword baseline, a natural-language description used as the semantic query). Written by hand for the demo; seed a larger one from O\*NET / ESCO.
* **Semantic matching:** requirement description and resume sentences are embedded; the best-matching sentence per requirement is the evidence; a requirement counts as evidenced when cosine similarity ≥ threshold.
* **Keyword baseline:** exact match on skill name or listed synonyms.
* **Scoring:** per-category share of weighted requirements evidenced, combined with category weights (illustrative, not validated).

## Evaluation design

* 12 synthetic resumes: 3 exact-wording strong, 2 reworded strong, 1 reworded partial, 2 transferable, 4 weak (including a keyword-stuffed one and a developer who "worked with product managers").
* Labels (0/1/2) in `evaluation/test\\\_dataset.csv`, assigned before running the system.
* Precision@5 (relevant = grade ≥ 1) and NDCG@10 (linear gain, log2 discount). Ties are broken by a seeded shuffle, never by candidate ID.

## Limitations and fairness

* Tiny synthetic dataset: metrics are indicative, not statistically validated. The threshold sweep tunes on the same labels it is scored on.
* Similarity is not proficiency. A sentence can be topically close without showing skill. Keyword-stuffed "Skills:" lines can fool both methods.
* Weights, thresholds and the transfer map are illustrative and hand-set.
* Not yet implemented: PDF/DOCX parsing, spaCy NER, experience and education scoring, database, bias audit.
* Before any real use: remove names and demographic fields before scoring, measure outcomes across groups, keep a human decision-maker. Hiring AI is regulated (e.g. EU AI Act high-risk category; NYC Local Law 144). Check current requirements.

## Roadmap

PDF/DOCX upload · SQLite storage · spaCy extraction · NetworkX skills graph · larger labelled set · calibration · fairness testing · deployment.

## References (verify each link before publishing)

* Reimers \& Gurevych (2019). *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.* EMNLP.
* Model card: `sentence-transformers/all-MiniLM-L6-v2` on Hugging Face.
* Järvelin \& Kekäläinen (2002). *Cumulated gain-based evaluation of IR techniques.* ACM TOIS.
* O\*NET (US Department of Labor) and ESCO (European Commission) skills taxonomies.
* EU AI Act (Regulation (EU) 2024/1689); NYC Local Law 144 of 2021 (automated employment decision tools).




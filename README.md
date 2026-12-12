# TalentIQ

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
python -m venv .venv \\\&\\\& source .venv/bin/activate      # Windows: .venv\\\\Scripts\\\\activate
pip install -r requirements.txt
python evaluation/evaluate.py     # writes results/results.md
streamlit run app.py
```

## Results

Run on 12 synthetic resumes (labels written by the author). Semantic threshold 0.45 unless stated.

|Method|Threshold|Precision@5|NDCG@10|
|-|-|-:|-:|
|Keyword baseline|-|0.80|0.688|
|Semantic (MiniLM)|0.30|1.00|0.983|
|Semantic (MiniLM)|0.35|0.80|0.959|
|Semantic (MiniLM)|0.40|0.80|0.977|
|Semantic (MiniLM)|0.45|1.00|0.989|
|Semantic (MiniLM)|0.50|1.00|0.996|
|Semantic (MiniLM)|0.55|1.00|0.994|

Differences between thresholds are not meaningful at this sample size (one candidate moving changes the numbers). Full per-candidate output: `results/results.md`.

### Failure analysis

* **Where semantic helped:** reworded candidates moved up. C04 went from rank 10 (keyword) to 3, and C05 from 12 to 6.
* **Keyword-stuffing:** the keyword baseline ranked C12 (a salesperson with a "Skills:" list and no real evidence) first. Semantic matching did not use that list as evidence and ranked C12 7th. This is one example, not a general guarantee.
* **Semantic missed literal evidence:** at 0.45, C10 scored 0/100 despite the sentence "Wrote SQL queries", which scored only 0.42 similarity. The keyword method found it easily.
* **False match:** C12 got a "Roadmap ownership" match at 0.48 from "Negotiated annual contracts with procurement teams". That is higher than C10's correct SQL match (0.42), so no single threshold separates the two.
* **Metrics hid this:** ranking metrics measure order, not score quality, and C10 is only a partial-relevance candidate, so the failure barely moved NDCG.
* **Transfer map:** it surfaced a strong transfer (business analytics to product analytics) for C10, but the hand-written "Data analysis to Python" rule is too generous.
* **Caveats:** synthetic data, labels by the author, thresholds explored on the same data. Results are indicative only.
* **Next step:** hybrid keyword + semantic evidence, discount comma-separated skills lines, re-run the same evaluation and report the result either way.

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




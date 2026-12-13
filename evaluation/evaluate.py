"""Compare keyword baseline vs semantic matching against hand-labelled relevance grades.
Usage:  python evaluation/evaluate.py
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from modules import engine as E

HERE = Path(__file__).resolve().parent
RELEVANT_AT = 1   # grade >= 1 counts as relevant for Precision@k

def precision_at_k(ranked, rel, k=5):
    return sum(rel[c] >= RELEVANT_AT for c in ranked[:k]) / k

def ndcg_at_k(ranked, rel, k=10):
    dcg = lambda ids: sum(rel[c] / np.log2(i + 2) for i, c in enumerate(ids[:k]))
    ideal = sorted(rel, key=lambda c: -rel[c])
    return dcg(ranked) / dcg(ideal)

def run(mode, resumes, tax, reqs, embedder, skill_emb, thr):
    res = {}
    for cid, text in resumes.items():
        prof = E.build_profile(text, tax, mode, embedder, skill_emb)
        res[cid] = E.score_candidate(prof, reqs, thr, E.DEFAULT_CAT_WEIGHTS, mode)
    return res, E.rank_candidates(res)

def main(embedder=None):
    tax = E.load_taxonomy()
    resumes = E.load_sample_resumes()
    reqs = E.extract_requirements((E.DATA / "job_description.txt").read_text(), tax)
    labels = pd.read_csv(HERE / "test_dataset.csv")
    rel = dict(zip(labels.candidate_id, labels.relevance))
    embedder = embedder or E.Embedder()
    skill_emb = E.skill_embeddings(tax, embedder)

    lines = ["# Evaluation results", "", f"Requirements extracted from JD: {', '.join(reqs.skill)}", "",
             f"{len(resumes)} synthetic resumes, labels in evaluation/test_dataset.csv (grade>={RELEVANT_AT} = relevant).",
             "Indicative only: tiny synthetic dataset, not statistically validated.", ""]

    kres, krank = run("keyword", resumes, tax, reqs, embedder, skill_emb, E.KEYWORD_HIT)
    table = [("Keyword baseline", "-", precision_at_k(krank, rel), ndcg_at_k(krank, rel))]
    names = {"semantic": "Semantic (v1)", "semantic_filtered": "Semantic + skills-list filter", "hybrid": "Hybrid (v2)"}
    for mode in ["semantic", "semantic_filtered", "hybrid"]:
        for thr in [0.30, 0.35, 0.40, 0.45, 0.50, 0.55]:
            _, r = run(mode, resumes, tax, reqs, embedder, skill_emb, thr)
            table.append((names[mode], f"{thr:.2f}", precision_at_k(r, rel), ndcg_at_k(r, rel)))
    df = pd.DataFrame(table, columns=["Method", "Threshold", "Precision@5", "NDCG@10"]).round(3)
    lines += ["## Keyword vs semantic (threshold sweep)", "", df.to_markdown(index=False), "",
              "Caution: choosing the best threshold on the same 12 labels is tuning on the test set. "
              "Report the sweep, not just the best row, and re-test on new resumes.", ""]

    thr = E.DEFAULT_THRESHOLD
    sres, srank = run("semantic", resumes, tax, reqs, embedder, skill_emb, thr)
    hres, hrank = run("hybrid", resumes, tax, reqs, embedder, skill_emb, thr)
    lines += [f"## Per-candidate ranks (threshold {thr})", "",
              "| Candidate | Label | Keyword rank | Semantic v1 rank | Hybrid v2 rank | v1 score | v2 score | Note |", "|---|---|---|---|---|---|---|---|"]
    notes = dict(zip(labels.candidate_id, labels.note))
    for c in sorted(resumes):
        lines.append(f"| {c} | {rel[c]} | {krank.index(c)+1} | {srank.index(c)+1} | {hrank.index(c)+1} | {sres[c]['total']:.0f} | {hres[c]['total']:.0f} | {notes[c]} |")
    lines += ["", "## Failure analysis (fill in after reading the table)", "",
              "- Which weak candidates (label 0) ranked in the top 5 under each method, and why? Check C07, C08, C12.",
              "- Which reworded strong candidates (C04, C05) did the keyword baseline miss?",
              "- Does the semantic method reward keyword-stuffed skills lines (C12)? Look at its evidence sentences in the app.", ""]
    out = "\n".join(lines)
    (HERE.parent / "results" / "results.md").write_text(out)
    print(out)

if __name__ == "__main__":
    main()

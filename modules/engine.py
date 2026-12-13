"""TalentIQ core engine: extraction, keyword baseline, semantic matching, scoring, gaps, interview questions."""
import random
import re
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent.parent / "data"
MODEL_NAME = "all-MiniLM-L6-v2"
DEFAULT_THRESHOLD = 0.45          # starting point only: tune with evaluation/evaluate.py
KEYWORD_HIT = 0.5                 # keyword scores are 0 or 1
IMPORTANCE_WEIGHT = {"Essential": 2.0, "Preferred": 1.0}
DEFAULT_CAT_WEIGHTS = {"technical": 0.35, "functional": 0.40, "behavioural": 0.25}  # illustrative, not validated


# ---------- loading ----------
def load_taxonomy():
    return pd.read_csv(DATA / "skills_taxonomy.csv").fillna("")

def load_transfer_map():
    return pd.read_csv(DATA / "transfer_map.csv")

def load_sample_resumes():
    return {p.stem: p.read_text() for p in sorted((DATA / "resumes").glob("*.txt"))}

SKILLS_LINE = re.compile(r"^\s*(key |core |technical )?(skills|technologies|competencies|tools)\s*:", re.I)

def is_skills_list(sentence):
    """A bare list of skills ('Skills: a, b, c') is a claim, not evidence of having used them."""
    return bool(SKILLS_LINE.match(sentence)) or sentence.count(",") >= 5

def split_sentences(text, drop_lists=False):
    parts = re.split(r"(?<=[.!?])\s+|\n+", text)
    parts = [p.strip(" -•*\t") for p in parts]
    parts = [p for p in parts if len(p) > 15]
    return [p for p in parts if not is_skills_list(p)] if drop_lists else parts


# ---------- embeddings ----------
class Embedder:
    """Thin wrapper so the model loads lazily. Vectors are L2-normalised, so dot product == cosine similarity."""
    def __init__(self, model_name=MODEL_NAME):
        self.model_name, self._model = model_name, None

    def encode(self, texts):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            self._model = SentenceTransformer(self.model_name)
        return np.asarray(self._model.encode(list(texts), normalize_embeddings=True))

def skill_embeddings(tax, embedder):
    return embedder.encode(tax["description"].tolist())


# ---------- skill profiles: skill -> (score, evidence sentence) ----------
def keyword_profile(text, tax, drop_lists=False):
    sents = split_sentences(text, drop_lists)
    low_sents = [s.lower() for s in sents]
    out = {}
    for _, r in tax.iterrows():
        terms = [r.skill.lower()] + [t.strip().lower() for t in r.synonyms.split("|") if t.strip()]
        out[r.skill] = (0.0, "")
        for t in terms:
            pat = r"(?<!\w)" + re.escape(t) + r"(?!\w)"
            hit = next((s for s, l in zip(sents, low_sents) if re.search(pat, l)), None)
            if hit:
                out[r.skill] = (1.0, hit)
                break
    return out

def semantic_profile(text, tax, embedder, skill_emb, drop_lists=False):
    sents = split_sentences(text, drop_lists)
    if not sents:
        return {s: (0.0, "") for s in tax.skill}
    sims = skill_emb @ embedder.encode(sents).T      # (skills x sentences) cosine similarities
    best = sims.argmax(axis=1)
    return {skill: (float(sims[i, best[i]]), sents[best[i]]) for i, skill in enumerate(tax.skill)}

def hybrid_profile(text, tax, embedder, skill_emb):
    """Keyword hit (exact term in a real sentence) wins; otherwise fall back to the best semantic match.
    Skills-list lines are ignored by both."""
    kw = keyword_profile(text, tax, drop_lists=True)
    sem = semantic_profile(text, tax, embedder, skill_emb, drop_lists=True)
    return {sk: (kw[sk] if kw[sk][0] >= KEYWORD_HIT else sem[sk]) for sk in tax.skill}

MODES = ["keyword", "semantic", "semantic_filtered", "hybrid"]

def build_profile(text, tax, mode, embedder=None, skill_emb=None):
    if mode == "keyword":
        return keyword_profile(text, tax)
    if mode == "semantic":
        return semantic_profile(text, tax, embedder, skill_emb)
    if mode == "semantic_filtered":
        return semantic_profile(text, tax, embedder, skill_emb, drop_lists=True)
    if mode == "hybrid":
        return hybrid_profile(text, tax, embedder, skill_emb)
    raise ValueError(mode)


# ---------- job requirements ----------
def extract_requirements(jd_text, tax):
    """Detect taxonomy skills in the JD (keyword + synonyms). Text after a 'PREFERRED' heading => Preferred."""
    m = re.search(r"^\s*preferred.*$", jd_text, flags=re.I | re.M)
    essential_txt = jd_text[: m.start()] if m else jd_text
    preferred_txt = jd_text[m.end():] if m else ""
    # only look after the 'ESSENTIAL' heading if present, to ignore the intro paragraph
    e = re.search(r"^\s*essential.*$", essential_txt, flags=re.I | re.M)
    if e:
        essential_txt = essential_txt[e.end():]
    rows = []
    for label, chunk in (("Essential", essential_txt), ("Preferred", preferred_txt)):
        prof = keyword_profile(chunk, tax)
        for _, r in tax.iterrows():
            if prof[r.skill][0] >= KEYWORD_HIT and r.skill not in [x["skill"] for x in rows]:
                rows.append({"skill": r.skill, "category": r.category, "importance": label})
    return pd.DataFrame(rows, columns=["skill", "category", "importance"])


# ---------- scoring ----------
def score_candidate(profile, reqs, threshold, cat_weights, mode="semantic"):
    hit_at = KEYWORD_HIT if mode == "keyword" else threshold
    rows = []
    for _, r in reqs.iterrows():
        sc, ev = profile[r.skill]
        rows.append({"skill": r.skill, "category": r.category, "importance": r.importance,
                     "weight": IMPORTANCE_WEIGHT[r.importance], "similarity": sc,
                     "evidenced": sc >= hit_at, "evidence": ev if sc >= hit_at else ""})
    d = pd.DataFrame(rows)
    by_cat = {}
    for cat, g in d.groupby("category"):
        by_cat[cat] = float((g.weight * g.evidenced).sum() / g.weight.sum())
    wsum = sum(cat_weights[c] for c in by_cat)
    total = 100 * sum(cat_weights[c] * v for c, v in by_cat.items()) / wsum if wsum else 0.0
    return {"total": total, "by_cat": by_cat, "details": d, "mean_sim": float(d.similarity.mean())}

def rank_candidates(results, seed=0):
    """Sort by score; ties are broken by mean similarity, then by a seeded shuffle (never by candidate ID)."""
    ids = list(results)
    random.Random(seed).shuffle(ids)
    return sorted(ids, key=lambda c: (-results[c]["total"], -results[c]["mean_sim"]))


# ---------- gaps, transferable skills, interview questions ----------
def find_gaps(profile, details, transfer, threshold, mode="semantic"):
    hit_at = KEYWORD_HIT if mode == "keyword" else threshold
    gaps = []
    for _, r in details[~details.evidenced].iterrows():
        sources = []
        for _, t in transfer[transfer.to_skill == r.skill].iterrows():
            sc, ev = profile.get(t.from_skill, (0.0, ""))
            if sc >= hit_at:
                sources.append({"from": t.from_skill, "strength": t.strength, "evidence": ev})
        gaps.append({"skill": r.skill, "category": r.category, "importance": r.importance, "transfer": sources})
    return gaps

QUESTION_TEMPLATES = {
    "technical": "Walk us through a recent piece of work where you used {skill}. What was the problem, what did you do, and how did you check your result was correct?",
    "functional": "Tell us about a time you were responsible for {skill}. What decisions did you make, what trade-offs did you face, and what was the outcome?",
    "behavioural": "Describe a situation that tested your {skill}. What was at stake, what did you do, and what would you do differently?",
}
TRANSFER_TEMPLATE = "Your background shows {src}, which can transfer to {skill}. How would you apply it in this role, and what would you need to learn first?"
RUBRIC = {
    "technical": ["Accuracy of approach", "Tool/method choice justified", "Validation of results", "Depth beyond basics"],
    "functional": ["Problem understanding", "Decision framework", "Trade-off reasoning", "Measured outcome"],
    "behavioural": ["Clear situation and stakes", "Specific personal actions", "Reflection and learning", "Impact on others"],
}

def interview_questions(gaps):
    out = []
    for g in gaps:
        q = QUESTION_TEMPLATES[g["category"]].format(skill=g["skill"])
        if g["transfer"]:
            q = TRANSFER_TEMPLATE.format(src=g["transfer"][0]["from"], skill=g["skill"]) + " " + q
        reason = f"No sufficient evidence for {g['importance'].lower()} requirement '{g['skill']}'."
        out.append({"requirement": g["skill"], "traceable_to": reason, "question": q, "rubric": RUBRIC[g["category"]]})
    return out

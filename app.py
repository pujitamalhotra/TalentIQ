import pandas as pd
import streamlit as st
from modules import engine as E

st.set_page_config(page_title="TalentIQ", layout="wide")
st.title("TalentIQ")
st.caption("Evidence-based talent matching. Decision support only: scores show competency alignment, not probability of job success. "
           "Demo data is synthetic.")

tax = E.load_taxonomy()
transfer = E.load_transfer_map()

@st.cache_resource(show_spinner="Loading embedding model (first run downloads ~90MB)...")
def get_embedder():
    return E.Embedder()

@st.cache_resource
def get_skill_emb(_emb):
    return E.skill_embeddings(tax, _emb)

@st.cache_data(show_spinner=False)
def cached_profile(text, mode):
    emb = get_embedder() if mode != "keyword" else None
    se = get_skill_emb(emb) if mode != "keyword" else None
    return E.build_profile(text, tax, mode, emb, se)

# ---------- sidebar ----------
with st.sidebar:
    st.header("Settings")
    labels = {"Hybrid (v2, keyword + semantic)": "hybrid", "Semantic (v1)": "semantic", "Keyword baseline": "keyword"}
    mode = labels[st.radio("Matching method", list(labels))]
    thr = st.slider("Semantic similarity threshold", 0.20, 0.70, E.DEFAULT_THRESHOLD, 0.01,
                    disabled=(mode == "keyword"),
                    help="Calibrate with evaluation/evaluate.py. Similarity is not proficiency.")
    st.subheader("Category weights (illustrative)")
    w = {c: st.slider(c.capitalize(), 0.0, 1.0, v, 0.05) for c, v in E.DEFAULT_CAT_WEIGHTS.items()}
    st.divider()
    up = st.file_uploader("Upload resumes (.txt)", type="txt", accept_multiple_files=True)
    st.caption("No upload = 12 synthetic sample resumes. PDF/DOCX parsing is on the roadmap.")

resumes = {f.name.rsplit(".", 1)[0]: f.read().decode("utf-8", "ignore") for f in up} if up else E.load_sample_resumes()
jd_default = (E.DATA / "job_description.txt").read_text()

tab1, tab2, tab3 = st.tabs(["1. Job requirements", "2. Ranked candidates", "3. Interview guide"])

with tab1:
    jd = st.text_area("Job description", jd_default, height=260)
    st.markdown("**Extracted requirements** (edit importance, add or delete rows before matching)")
    reqs = st.data_editor(
        E.extract_requirements(jd, tax), num_rows="dynamic", use_container_width=True, key=f"reqs_{hash(jd)}",
        column_config={"skill": st.column_config.SelectboxColumn("skill", options=tax.skill.tolist(), required=True),
                       "category": st.column_config.SelectboxColumn("category", options=["technical", "functional", "behavioural"], required=True),
                       "importance": st.column_config.SelectboxColumn("importance", options=["Essential", "Preferred"], required=True)})
    reqs = reqs.dropna()
    reqs = reqs[reqs.skill.isin(tax.skill)]

if reqs.empty:
    st.warning("Add at least one requirement in tab 1.")
    st.stop()

results, profiles = {}, {}
for cid, text in resumes.items():
    profiles[cid] = cached_profile(text, mode)
    results[cid] = E.score_candidate(profiles[cid], reqs, thr, w, mode)
ranking = E.rank_candidates(results)

with tab2:
    table = pd.DataFrame([{"Rank": i + 1, "Candidate": c, "Score (/100)": round(results[c]["total"]),
                           "Requirements evidenced": f"{int(results[c]['details'].evidenced.sum())}/{len(reqs)}",
                           **{k.capitalize(): f"{v:.0%}" for k, v in results[c]["by_cat"].items()}}
                          for i, c in enumerate(ranking)])
    st.dataframe(table, hide_index=True, use_container_width=True)
    st.caption("Score = weighted competency alignment (S = Σ wᵢsᵢ). Essential requirements count double. Not a hiring decision.")
    for c in ranking:
        with st.expander(f"{c}  -  {results[c]['total']:.0f}/100"):
            d = results[c]["details"]
            st.markdown("**Evidence found**")
            for _, r in d[d.evidenced].iterrows():
                st.markdown(f"- **{r.skill}** ({r.importance}, sim {r.similarity:.2f}): _{r.evidence}_")
            gaps = E.find_gaps(profiles[c], d, transfer, thr, mode)
            st.markdown("**Gaps and transferable skills**")
            if not gaps:
                st.write("No gaps against the listed requirements.")
            for g in gaps:
                line = f"- **{g['skill']}** ({g['importance']}): no sufficient evidence."
                for t in g["transfer"]:
                    line += f" Transferable from **{t['from']}** ({t['strength']}): _{t['evidence']}_"
                st.markdown(line)
            with st.expander("Full resume text"):
                st.text(resumes[c])

with tab3:
    cand = st.selectbox("Candidate", ranking)
    d = results[cand]["details"]
    qs = E.interview_questions(E.find_gaps(profiles[cand], d, transfer, thr, mode))
    if not qs:
        st.write("No evidence gaps. Consider depth-probing questions on the strongest requirements.")
    for q in qs:
        st.markdown(f"**{q['requirement']}**  \n_Traceable to:_ {q['traceable_to']}  \n> {q['question']}")
        st.caption("Rubric: " + " | ".join(q["rubric"]))

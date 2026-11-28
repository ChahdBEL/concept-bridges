"""Concept Bridges - web app (Streamlit). Run: streamlit run app/app.py
The app applies precomputed association statistics (artifacts/) to NEW input. It never trains or mines."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st
from src import config as C
from src.app_logic import Engine, FAMILY_NAMES

st.set_page_config(page_title="Concept Bridges", page_icon="🌉", layout="wide")


@st.cache_resource(show_spinner="Loading the mined associations...")
def get_engine():
    return Engine()


E = get_engine()

EXAMPLES = {
    "Database course (English)": "This course introduces relational databases, SQL and transaction processing. Students design schemas with entity-relationship diagrams, study normalization and indexing, and discuss NoSQL stores and big data analytics.",
    "Module de réseaux (français, style ESI)": "Ce module présente les réseaux informatiques, le modèle OSI, le protocole TCP/IP, le routage et la sécurité des réseaux. Les étudiants étudient aussi la cryptographie et l'authentification.",
    "Graph algorithms course": "Graph theory fundamentals, shortest paths, minimum spanning trees, recursion and dynamic programming, with an analysis of algorithm complexity.",
    "Machine learning course": "An introduction to machine learning: regression, decision trees, neural networks and clustering, with probability, hypothesis testing and optimization.",
}

st.sidebar.title("🌉 Concept Bridges")
page = st.sidebar.radio("Go to", ["Home", "Analyze a course", "My modules (student view)", "Concept explorer", "Evidence & limits"])
st.sidebar.caption(f"{E.card['n_courses']:,} courses · {E.card['n_institutions']} universities · {E.card['n_concepts']} concepts")
st.sidebar.caption(C.ATTRIBUTION)


def show_df(df, **kw):
    """st.dataframe that works on old and new Streamlit versions."""
    try:
        st.dataframe(df, width="stretch", hide_index=True, **kw)
    except TypeError:
        st.dataframe(df, use_container_width=True, hide_index=True, **kw)


def show_plot(fig):
    try:
        st.plotly_chart(fig, width="stretch")
    except TypeError:
        st.plotly_chart(fig, use_container_width=True)


def show_chips(concepts):
    if not concepts:
        return
    st.markdown(" ".join(f"`{c}`" for c in concepts))


# ------------------------------------------------------------------ HOME
if page == "Home":
    st.title("🌉 Concept Bridges")
    st.subheader("Discover the links between modules that students forget")
    st.write(
        "Students learn graph theory, databases, data mining or distributed systems in separate modules and rarely see how "
        "their concepts connect. We mined **association rules and a concept graph** over thousands of real course descriptions "
        "from several universities. Give the app a new course description or the modules you study, and it shows the "
        "**hidden cross-module links**, the **bridge concepts** and a **learning path** - each with evidence."
    )
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Courses analysed", f"{E.card['n_courses']:,}")
    c2.metric("Universities", E.card["n_institutions"])
    c3.metric("Concepts", E.card["n_concepts"])
    c4.metric("Concept links", f"{E.card['n_pairs']:,}")
    st.markdown("""
**How it works**
1. Course descriptions are cleaned and converted to a set of concepts (a *transaction*).
2. Frequent itemsets and association rules (support, confidence, lift) find concepts that appear together across modules.
3. A concept graph (PMI weights) gives bridge concepts, link-prediction scores and learning paths.
4. Real prerequisite edges are used **only as a weak reference** to check the ranking - nothing is trained on them.

Use the menu on the left: **Analyze a course** (new description -> predicted links) or **My modules** (student view).
""")

# ------------------------------------------------------------------ ANALYZE
elif page == "Analyze a course":
    st.title("Analyze a new course description")
    st.caption("English or French. The app extracts the concepts, then applies the mined associations to predict "
               "concepts from OTHER modules that are usually linked to them.")
    ex = st.selectbox("Try an example or write your own", ["(my own text)"] + list(EXAMPLES))
    default = EXAMPLES.get(ex, "")
    text = st.text_area("Course description / module content", value=default, height=160, key=f"txt_{ex}")
    c1, c2, c3 = st.columns(3)
    top_n = c1.slider("How many suggestions", 5, 30, C.APP_TOP_N)
    min_count = c2.slider("Minimum number of courses showing the link", 3, 40, C.APP_MIN_COUNT,
                          help="Higher = fewer but better supported links")
    excl = c3.checkbox("Hide concepts from modules already in my text", value=True,
                       help="Show only NEW modules, not more of the same field")
    if st.button("Find the hidden links", type="primary") and text.strip():
        res = E.analyze_text(text)
        st.markdown("**Concepts found**")
        show_chips(res["known"])
        unknown = [c for c in res["concepts"] if c not in res["known"]]
        if unknown:
            st.caption("Recognised but too rare in the data to be used: " + ", ".join(unknown))
        if len(res["known"]) < 2:
            st.warning("Low evidence: fewer than 2 known concepts were found, so no reliable link can be proposed. "
                       "Add more technical content to the description.")
        else:
            sug = E.suggest(res["known"], top_n=top_n, min_count=min_count, exclude_present_families=excl)
            if sug.empty:
                st.warning("Low evidence: no cross-module link reaches the thresholds. Lower the minimum number of courses.")
            else:
                st.markdown("### Suggested cross-module links")
                show_df(sug.drop(columns=["best_pair"]))
                top = sug.iloc[0]
                a, b = top.best_pair.split(" + ")
                st.markdown(f"**Why is `{b}` linked to your course?** `{a}` and `{b}` appear together in "
                            f"**{top.courses_with_both} courses** (lift {top.lift}, confidence {top.confidence}); "
                            f"{top.prerequisite_edges} cross-subject prerequisite edges also link them.")
                with st.expander("Real courses where the two concepts meet (evidence)"):
                    show_df(E.evidence_courses(a, b))
                rl = E.rules_for(res["known"])
                if len(rl):
                    with st.expander("Association rules that apply to this description"):
                        show_df(rl[["antecedent", "consequent", "count", "confidence", "lift"]].round(2))
                st.markdown("**Concept map around your description**")
                show_plot(E.ego_figure(res["known"][0], n=10))

# ------------------------------------------------------------------ STUDENT
elif page == "My modules (student view)":
    st.title("My modules: what connects them?")
    st.caption("Pick the concepts you studied in different modules (example: graph theory, databases, data mining, distributed systems).")
    default = [c for c in ["graph theory", "databases", "data mining", "distributed systems"] if c in E.concepts]
    sel = st.multiselect("Concepts I studied", E.concepts, default=default)
    if len(sel) < 2:
        st.info("Choose at least two concepts.")
    else:
        st.markdown("### Direct links between your concepts")
        lk = E.links_between(sel)
        if len(lk):
            show_df(lk)
        else:
            st.info("No direct link reaches the thresholds - see the bridge concepts below.")
        st.markdown("### Bridge concepts you may have forgotten")
        st.caption("Concepts that connect SEVERAL of your concepts - the missing pieces between your modules.")
        cn = E.connectors(sel)
        if len(cn):
            show_df(cn)
        else:
            st.info("No concept connects two or more of yours.")
        st.markdown("### Learning path between two concepts")
        c1, c2 = st.columns(2)
        src = c1.selectbox("From", sel, index=0)
        dst = c2.selectbox("To", sel, index=min(1, len(sel) - 1))
        if src != dst:
            p, steps = E.path(src, dst)
            if p:
                st.success(" → ".join(p))
                show_df(steps)
                show_plot(E.ego_figure(src, highlight_path=p))
            else:
                st.warning("No path with enough evidence between these two concepts.")

# ------------------------------------------------------------------ EXPLORER
elif page == "Concept explorer":
    st.title("Concept explorer")
    c = st.selectbox("Concept", E.concepts, index=E.concepts.index("databases") if "databases" in E.concepts else 0)
    st.write(f"**Module family:** {E.fam_name(c)}")
    if c in E.metrics.index:
        m = E.metrics.loc[c]
        a, b, d = st.columns(3)
        a.metric("Bridge score", f"{m.bridge_score:.2f}")
        b.metric("Betweenness", f"{m.betweenness:.3f}")
        d.metric("Participation", f"{m.participation:.2f}")
    cross = st.checkbox("Only links to other module families", value=True)
    show_df(E.neighbours(c, cross_only=cross))
    show_plot(E.ego_figure(c, n=10))
    with st.expander("Example courses mentioning this concept"):
        ex = E.courses[E.courses.concept_set.map(lambda s: c in s)].drop_duplicates(["institution", "title"]).head(8)
        show_df(ex[["institution", "code", "title"]])

# ------------------------------------------------------------------ EVIDENCE
else:
    st.title("Evidence & limits")
    st.write("Everything shown in the app comes from the tables below (regenerated by `python scripts/run_pipeline.py`).")
    g = E.result_table("eval_global.csv")
    if g is not None:
        st.markdown("### Weak-supervision check: precision@k against cross-subject prerequisite edges")
        st.caption("`lift_over_random` = precision of the top-k links divided by the precision of random links from the same pool.")
        show_df(g[g.k.isin([20, 50])][["method", "k", "precision", "base_rate", "lift_over_random", "ci_low", "ci_high"]].round(3))
    l = E.result_table("eval_louo_summary.csv")
    if l is not None:
        st.markdown("### Leave-one-university-out (mined on the other universities)")
        show_df(l.round(2))
    for name, title in [("algo_comparison.csv", "Algorithms: Apriori vs FP-Growth vs H-Mine"),
                        ("ablations.csv", "Ablations"), ("temporal_stability.csv", "Temporal stability (UAEU early vs late editions)")]:
        t = E.result_table(name)
        if t is not None:
            st.markdown(f"### {title}")
            show_df(t.round(3))
    st.markdown("""
### Limits (please read)
- Course descriptions are short, so only concepts present in the curated dictionary are detected.
- A link means *"these concepts are taught together"*, not that one is a mathematical prerequisite of the other.
- Prerequisite edges are noisy and institution-specific; they are a weak reference, not ground truth.
- Coverage is uneven across universities; most are in the Arab Gulf region.
""")
    st.caption(C.ATTRIBUTION)

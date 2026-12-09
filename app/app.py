"""Concept Bridges - web app (Streamlit). Run: streamlit run app/app.py
The app applies precomputed association statistics (artifacts/) to NEW input. It never trains or mines."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st
from src import config as C, esi
from src.app_logic import Engine, FAMILY_NAMES
from src.relations import RelationExplainer

import base64
from PIL import Image

LOGO = Path(__file__).parent / "assets" / "logo.png"
LOGO_B64 = base64.b64encode(LOGO.read_bytes()).decode()
st.set_page_config(page_title="Concept Bridges | ESI-SBA", page_icon=Image.open(LOGO), layout="wide", initial_sidebar_state="collapsed")


@st.cache_resource(show_spinner="Loading the mined associations...")
def get_engine():
    return Engine()


E = get_engine()


@st.cache_resource(show_spinner=False)
def get_relations():
    return RelationExplainer(E)


R = get_relations()


@st.cache_data(show_spinner=False)
def get_catalogue():
    return esi.load_elearn()


EXAMPLES = {
    "Database course (English)": "This course introduces relational databases, SQL and transaction processing. Students design schemas with entity-relationship diagrams, study normalization and indexing, and discuss NoSQL stores and big data analytics.",
    "Module de réseaux (français)": "Ce module présente les réseaux informatiques, le modèle OSI, le protocole TCP/IP, le routage et la sécurité des réseaux. Les étudiants étudient aussi la cryptographie et l'authentification.",
    "Graph algorithms course": "Graph theory fundamentals, shortest paths, minimum spanning trees, recursion and dynamic programming, with an analysis of algorithm complexity.",
    "Machine learning course": "An introduction to machine learning: regression, decision trees, neural networks and clustering, with probability, hypothesis testing and optimization.",
}

PAGES = ["Home", "Analyze a course", "Explain a relation", "My modules (student view)", "Concept explorer", "Evidence & limits"]
st.session_state.setdefault("page", "Home")
st.markdown(f"<style>{(Path(__file__).parent / 'style.css').read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


def go(target):
    st.session_state["page"] = target


st.markdown(
    f"""<div class="cb-full cb-topbar"><div class="cb-inner">
    <div class="cb-brand"><div class="cb-logo"><img src="data:image/png;base64,{LOGO_B64}" alt="logo"></div><div><b>Concept Bridges</b><small>ESI-SBA · LEARNING PLATFORM</small></div></div>
    <div class="cb-stats">{E.card['n_courses']:,} courses · {E.card['n_institutions']} universities · {E.card['n_concepts']} concepts</div>
    </div></div>""", unsafe_allow_html=True)
with st.container(key="cb-nav"):
    st.radio("Navigation", PAGES, key="page", horizontal=True, label_visibility="collapsed")
page = st.session_state["page"]


def page_header(title):
    """Moodle-style breadcrumb + page title."""
    st.markdown(f'<div class="cb-pagehead"><div class="cb-crumb">Home / <b>{title}</b></div><h1>{title}</h1></div>',
                unsafe_allow_html=True)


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
    st.markdown(
        """<div class="cb-full cb-hero"><div class="cb-inner">
        <h1>Concept Bridges</h1>
        <p>Discover the links between modules that students forget. A pedagogical platform built on association rules and a concept graph
        mined from thousands of real course descriptions.</p></div></div>""", unsafe_allow_html=True)

    st.markdown('<div class="cb-section">Explore the platform</div>', unsafe_allow_html=True)
    cards = [
        ("🔍", "Analyze a course", "Paste a course description and get the hidden cross-module links, with evidence."),
        ("🔗", "Explain a relation", "Pick two modules and see what their relation is: foundation, implementation, application..."),
        ("🎓", "My modules (student view)", "Enter your year: your e-learn modules are selected for you. Direct links, bridge concepts, learning path."),
        ("🧭", "Concept explorer", "Browse any concept: its bridge score, its neighbours and example courses."),
    ]
    for col, (icon, name, text) in zip(st.columns(4), cards):
        with col.container(border=True):
            st.markdown(f'<span class="cb-cardmark"></span><div class="cb-icon">{icon}</div><div class="cb-card-title">{name}</div><div class="cb-card-text">{text}</div>',
                        unsafe_allow_html=True)
            st.button("Open", key=f"open_{name}", on_click=go, args=(name,), use_container_width=True)

    st.markdown('<div class="cb-section">The platform in numbers</div>', unsafe_allow_html=True)
    nums = [(f"{E.card['n_courses']:,}", "Courses analysed"), (E.card["n_institutions"], "Universities"),
            (E.card["n_concepts"], "Concepts"), (f"{E.card['n_pairs']:,}", "Concept links")]
    for col, (n, label) in zip(st.columns(4), nums):
        col.markdown(f'<div class="cb-counter"><div class="n">{n}</div><div class="l">{label}</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="cb-section">How it works</div>', unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown('<span class="cb-cardmark"></span>', unsafe_allow_html=True)
        st.markdown("""
1. Course descriptions are cleaned and converted to a set of concepts (a *transaction*).
2. Frequent itemsets and association rules (support, confidence, lift) find concepts that appear together across modules.
3. A concept graph (PMI weights) gives bridge concepts, link scores and learning paths.
4. Real prerequisite edges are used **only as a weak reference** to check the ranking - nothing is trained on them.
5. **Explain a relation** says **what** the relation between two modules is, through which topics they meet, and what the course data measure.
""")

    st.markdown('<div class="cb-section">Module families</div>', unsafe_allow_html=True)
    by_family = {}
    for c in E.concepts:
        by_family.setdefault(E.family.get(c, ""), []).append(c)
    for code, fname in FAMILY_NAMES.items():
        if code in by_family:
            with st.expander(f"{fname}  ·  {len(by_family[code])} concepts"):
                show_chips(sorted(by_family[code]))

# ------------------------------------------------------------------ ANALYZE
elif page == "Analyze a course":
    page_header("Analyze a new course description")
    st.caption("English or French. The app extracts the concepts, then applies the mined associations to suggest "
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
                with st.expander("What is the relation between these two concepts? (explanation)"):
                    st.markdown(R.to_markdown(R.concept_relation(a, b)))
                with st.expander("Real courses where the two concepts meet (evidence)"):
                    show_df(E.evidence_courses(a, b))
                rl = E.rules_for(res["known"])
                if len(rl):
                    with st.expander("Association rules that apply to this description"):
                        show_df(rl[["antecedent", "consequent", "count", "confidence", "lift"]].round(2))
                st.markdown("**Concept map around your description**")
                show_plot(E.ego_figure(res["known"][0], n=10))

# ------------------------------------------------------------------ EXPLAIN A RELATION
elif page == "Explain a relation":
    page_header("What is the relation between two modules?")
    st.caption("Not only *whether* two modules are linked but *what* the link is: who provides what to whom, where they meet, "
               "and what the course data measure. Write a module name or its content, in English or French.")
    docs = {"(my own modules)": ("Bases de données", "Théorie des graphes")}
    for e in R.entries:
        docs[e["id"]] = (e["a"][0], e["b"][0])
    ex = st.selectbox("Try a documented example or write your own", list(docs))
    ca, cb = st.columns(2)
    mod_a = ca.text_input("Module A (name or content)", value=docs[ex][0], key=f"rel_a_{ex}")
    mod_b = cb.text_input("Module B (name or content)", value=docs[ex][1], key=f"rel_b_{ex}")
    if st.button("Explain the relation", type="primary") and mod_a.strip() and mod_b.strip():
        rel = R.module_relation(mod_a, mod_b)
        st.markdown("**Concepts recognised:** A = " + (", ".join(f"`{c}`" for c in rel["concepts_a"]) or "none")
                    + " · B = " + (", ".join(f"`{c}`" for c in rel["concepts_b"]) or "none"))
        banner = {"expert+data": st.success, "expert-only": st.info}.get(rel["level"], st.warning)
        banner(f"**Evidence level: {rel['level']}.** {rel['level_text']}")
        st.markdown(R.to_markdown(rel))
        with st.expander("Measured evidence (tables)"):
            if rel["measured"]:
                m = pd.DataFrame(rel["measured"])[["a", "b", "count", "p_b_given_a", "p_a_given_b", "lift", "npmi", "shape", "strength", "prerequisite_edges"]]
                show_df(m)
            else:
                st.write("No pair of these modules co-occurs in at least 6 mined courses.")
            if rel["shared"]:
                st.markdown("**Shared topics (they link to both modules):**")
                show_df(pd.DataFrame(rel["shared"]))
            for c in rel["evidence"]:
                st.markdown(f"- **{c['institution']}** - {c['code']} - {c['title']}: *{c['excerpt'][:230]}...*")
    st.caption(f"{len(R.entries)} documented relations (expert notes in data/relation_knowledge.json) + measured links from "
               f"{E.card['n_courses']:,} courses. A relation with no expert note is explained from the data only.")

# ------------------------------------------------------------------ STUDENT
elif page == "My modules (student view)":
    page_header("My modules: what connects them?")
    CAT = get_catalogue()
    if CAT.empty:
        st.warning("The e-learn catalogue (data/esi/elearn_courses.csv) is missing: run `python scripts/build_elearn_courses.py`. "
                   "You can still pick concepts by hand below.")
        chosen_ids, extra_default = [], [c for c in ["graph theory", "databases", "data mining", "distributed systems"] if c in E.concepts]
    else:
        st.caption("Tell us your year: all the modules of that year are selected for you (from the ESI e-learn catalogue). "
                   "Untick the ones you did not follow, or add any other module.")
        c1, c2, c3 = st.columns([2, 1, 2])
        year = c1.selectbox("My year", esi.YEAR_ORDER, index=esi.YEAR_ORDER.index("3SC"), format_func=lambda y: esi.YEAR_LABELS[y])
        tracks = esi.tracks_of(CAT, year)
        track = c2.selectbox("My speciality", tracks, index=tracks.index("ISI") if "ISI" in tracks else 0) if tracks else None
        if not tracks:
            c2.selectbox("My speciality", ["(none in this year)"], disabled=True)
        earlier = c3.checkbox("Also count the modules of my previous years", value=False,
                              help="A 3rd-year student has also studied databases or algorithms in earlier years: tick this to include them.")
        defaults = esi.select_modules(CAT, year, track, earlier)
        label_of = dict(zip(CAT.course_id.astype(int), CAT.label))
        # the widget key changes with year / speciality, so the default (= all modules of that year) is re-applied each time
        chosen_ids = st.multiselect(f"My modules ({len(defaults)} selected by default)", list(label_of), default=defaults,
                                    format_func=lambda i: label_of[i], key=f"mods_{year}_{track}_{earlier}")
        extra_default = []
        mod_known, mod_unknown = esi.concepts_of_modules(CAT, chosen_ids, E)
        no_concept = CAT[CAT.course_id.isin(chosen_ids) & (CAT.concept_list.str.len() == 0)].module.tolist()
        with st.expander(f"Concepts taught in my modules ({len(mod_known)} usable)"):
            show_df(CAT[CAT.course_id.isin(chosen_ids)][["module", "year_code", "track", "semester", "concepts"]]
                    .rename(columns={"concepts": "concepts (curated)"}))
            if mod_unknown:
                st.caption("Too rare in the mined data to create a link: " + ", ".join(mod_unknown))
            if no_concept:
                st.caption("No technical concept (history, languages, ethics, project...): " + "; ".join(no_concept))
            st.caption("The concepts of each module are written by hand in `scripts/build_elearn_courses.py` from the title and the public "
                       "description on https://elearn.esi-sba.dz (the title alone is too short for the automatic extractor).")

    extra = st.multiselect("Other concepts I know (optional - not tied to a module)", [c for c in E.concepts],
                           default=extra_default, key="extra_concepts")
    base = esi.concepts_of_modules(CAT, chosen_ids, E)[0] if chosen_ids else []
    sel = list(dict.fromkeys(base + extra))
    if len(sel) < 2:
        st.info("Choose at least two concepts (or modules that teach some).")
    else:
        st.success(f"{len(chosen_ids)} modules · {len(sel)} concepts used for the analysis")
        if chosen_ids:
            st.markdown("### Links between your modules")
            st.caption("For each pair of modules: the strongest mined link between a concept of one and a concept of the other.")
            ml = esi.module_links(E, CAT, chosen_ids)
            if len(ml):
                show_df(ml)
            else:
                st.info("No pair of your modules is directly linked in the data - see the bridge concepts below.")
        st.markdown("### Direct links between your concepts")
        lk = E.links_between(sel)
        if len(lk):
            show_df(lk.head(30))
            if len(lk) > 30:
                st.caption(f"Top 30 of {len(lk)} links.")
        else:
            st.info("No direct link reaches the thresholds - see the bridge concepts below.")
        st.markdown("### Bridge concepts you may have forgotten")
        st.caption("Concepts that connect SEVERAL of your concepts - the missing pieces between your modules.")
        cn = E.connectors(sel)
        if len(cn):
            if chosen_ids:
                owner = {}
                for r in CAT[CAT.course_id.isin(chosen_ids)].itertuples():
                    for c in r.concept_list:
                        owner.setdefault(c, []).append(r.module)
                cn["from your modules"] = cn.connects.map(
                    lambda s: "; ".join(dict.fromkeys(m for c in s.split(", ") for m in owner.get(c, [])))[:160])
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
    page_header("Concept explorer")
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
    page_header("Evidence & limits")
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
- The data can say that two concepts are linked, never *why*. The explanation of a relation comes from written expert notes;
  the page always says whether you are reading measured data or an expert note. Pairs that are never mentioned
  together in a course description (for example graph theory and databases) have no measured link at all.
""")


# ------------------------------------------------------------------ FOOTER
st.markdown(
    f"""<div class="cb-full cb-footer"><div class="cb-inner">
    <div class="cb-fcols">
      <div><h4>About</h4><p>Concept Bridges - cross-module concept discovery</p><p>ESI Sidi Bel Abbès</p></div>
      <div><h4>Data</h4><p>{C.ATTRIBUTION}</p></div>
    </div>
    <div class="cb-copy">Powered by Streamlit</div></div></div>""", unsafe_allow_html=True)

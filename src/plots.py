"""Every figure of the report and slides (shared A/B/C; each function saves one PNG in figures/).
Style: one font, light grid, direct titles that state the finding."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
from sklearn.feature_extraction.text import CountVectorizer
from src import config as C

plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.alpha": .25, "font.size": 10, "axes.titlesize": 11,
                     "axes.titleweight": "bold"})
BLUE, RED, GREY, GREEN = "#1f6feb", "#d1495b", "#8a8f98", "#2a9d8f"


def _save(fig, name):
    C.FIG.mkdir(exist_ok=True)
    fig.tight_layout()
    fig.savefig(C.FIG / f"{name}.png")
    plt.close(fig)


def fig01_courses_per_institution(raw, clean):
    a = raw.institution.value_counts().rename("raw")
    b = clean.institution.value_counts().rename("after cleaning")
    d = pd.concat([a, b], axis=1).fillna(0).sort_values("raw")
    fig, ax = plt.subplots(figsize=(8, 4.5))
    y = np.arange(len(d))
    ax.barh(y + .2, d["raw"], .4, color=GREY, label="raw records (all editions)")
    ax.barh(y - .2, d["after cleaning"], .4, color=BLUE, label="unique courses with description")
    ax.set_yticks(y); ax.set_yticklabels([s[:38] for s in d.index]); ax.set_xlabel("courses")
    ax.set_title("Fig 1. Courses per university before and after filtering/deduplication"); ax.legend()
    _save(fig, "fig01_courses_per_institution")


def fig02_description_length(raw, clean):
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(raw.description.fillna("").str.split().str.len().clip(upper=250), bins=50, alpha=.6, color=GREY, label="before (raw)")
    ax.hist(clean.description.str.split().str.len(), bins=50, alpha=.6, color=BLUE, label="after (>=15 words, <=300)")
    ax.set_xlabel("words per description"); ax.set_ylabel("courses")
    ax.set_title("Fig 2. Description length: short texts limit how many concepts we can find"); ax.legend()
    _save(fig, "fig02_description_length")


def fig03_ngrams_before_after(all_df):
    """Left: sentences removed per boilerplate rule. Right: the bigrams that lose the most courses after cleaning."""
    raw_txt = (all_df.title + ". " + all_df.description).str.lower()
    cv = CountVectorizer(ngram_range=(2, 2), stop_words="english", min_df=15, token_pattern=r"[a-z][a-z\-]{2,}", binary=True)
    M_raw = cv.fit_transform(raw_txt)
    M_cl = cv.transform(all_df.text_clean.str.lower())
    drop = pd.Series(np.asarray(M_raw.sum(0)).ravel() - np.asarray(M_cl.sum(0)).ravel(), index=cv.get_feature_names_out())
    drop = drop[drop > 0].sort_values().tail(18)
    log = pd.read_csv(C.RES / "cleaning_log.csv").sort_values("n_removed")
    fig, axes = plt.subplots(1, 2, figsize=(12, 5))
    axes[0].barh(log.rule, log.n_removed, color=RED); axes[0].set_xlabel("sentences / tokens removed"); axes[0].set_title("What the cleaning removes")
    axes[1].barh(drop.index, drop.values, color=BLUE); axes[1].set_xlabel("courses that LOSE this bigram")
    axes[1].set_title("Bigrams most reduced by cleaning")
    fig.suptitle("Fig 3. Catalogue boilerplate (fees, standing, credit rules, course codes) is removed before concept extraction", fontweight="bold")
    _save(fig, "fig03_ngrams_before_after")


def fig04_concepts_per_course(all_df):
    fig, ax = plt.subplots(figsize=(7, 4))
    ax.hist(all_df.n_concepts.clip(upper=15), bins=np.arange(0, 16) - .5, color=BLUE)
    ax.axvline(C.MIN_CONCEPTS_PER_COURSE - .5, color=RED, ls="--", label=f"kept if >= {C.MIN_CONCEPTS_PER_COURSE} concepts")
    ax.set_xlabel("concepts found per course"); ax.set_ylabel("courses"); ax.legend()
    ax.set_title("Fig 4. Transaction size: most courses are outside CS/engineering or too short")
    _save(fig, "fig04_concepts_per_course")


def fig05_concept_frequency(X):
    s = X.sum().sort_values(ascending=False)
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    axes[0].barh(s.head(25).index[::-1], s.head(25).values[::-1], color=BLUE); axes[0].set_title("Top 25 concepts")
    axes[1].plot(np.arange(1, len(s) + 1), s.values, color=GREEN); axes[1].set_yscale("log")
    axes[1].set_xlabel("concept rank"); axes[1].set_ylabel("courses (log)"); axes[1].set_title("Long tail: why a minimum support is needed")
    fig.suptitle("Fig 5. Concept frequency after extraction", fontweight="bold")
    _save(fig, "fig05_concept_frequency")


def fig06_rules_scatter(rules):
    fig, ax = plt.subplots(figsize=(7, 5))
    sc = ax.scatter(rules.support, rules.confidence, c=np.log2(rules.lift), cmap="viridis", s=18 + 4 * rules["count"], alpha=.75)
    plt.colorbar(sc, label="log2(lift)"); ax.set_xlabel("support"); ax.set_ylabel("confidence")
    ax.set_title("Fig 6. Cross-module association rules: support vs confidence (colour = lift)")
    _save(fig, "fig06_rules_scatter")


def fig07_algorithm_runtime(cmp_):
    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    for a, g in cmp_.groupby("algorithm"):
        axes[0].plot(g.min_support, g.runtime_seconds, marker="o", label=a)
    axes[0].set_xlabel("min_support"); axes[0].set_ylabel("runtime (s, median of 3)"); axes[0].legend(); axes[0].set_title("Runtime")
    g = cmp_[cmp_.algorithm == "fpgrowth"]
    axes[1].bar(g.min_support.astype(str), g.n_itemsets, color=BLUE); axes[1].set_xlabel("min_support"); axes[1].set_ylabel("frequent itemsets")
    axes[1].set_title("Itemsets (identical for the 3 algorithms)")
    fig.suptitle("Fig 7. Apriori vs FP-Growth vs H-Mine", fontweight="bold")
    _save(fig, "fig07_algorithm_runtime")


def fig08_precision_at_k(res):
    fig, ax = plt.subplots(figsize=(8, 5.6))
    names = {"s_count": "raw co-occurrence", "s_lift": "lift", "s_npmi": "NPMI", "s_conf": "confidence",
             "s_lift_x_logcount": "lift x log(count)", "s_adamic_adar": "Adamic-Adar (graph)",
             "s_fusion": "fusion (npmi+AA+lift)", "s_aa_count": "Adamic-Adar + count (FINAL)"}
    for m, g in res.groupby("method"):
        g = g.sort_values("k")
        ax.plot(g.k, g.lift_over_random, marker="o", lw=3 if m == "s_aa_count" else 1.2,
                color=RED if m == "s_aa_count" else None, label=names.get(m, m))
    ax.axhline(1, color="k", ls=":"); ax.set_xlabel("k (top-k ranked concept pairs)"); ax.set_ylabel("precision@k / random precision")
    ax.set_title("Fig 8. Agreement with real prerequisite edges, relative to random (1 = chance)")
    ax.legend(fontsize=8, ncol=2, loc="upper center", bbox_to_anchor=(.5, -.18))
    _save(fig, "fig08_precision_at_k")


def fig09_louo(louo):
    d = louo[louo.k == 50].pivot(index="held_out", columns="method", values="lift_over_random")
    cols = [c for c in ["s_count", "s_npmi", "s_adamic_adar", "s_aa_count"] if c in d]
    d = d[cols]
    fig, ax = plt.subplots(figsize=(9, 4.8))
    d.plot.bar(ax=ax, width=.8)
    ax.axhline(1, color="k", ls=":"); ax.set_ylabel("precision@50 / random"); ax.set_xlabel("")
    ax.set_xticklabels([s.get_text()[:22] for s in ax.get_xticklabels()], rotation=30, ha="right")
    ax.set_title("Fig 9. Leave-one-university-out: mined on the others, checked on the held-out university")
    _save(fig, "fig09_louo")


def fig10_concept_graph(G, metrics):
    # keep the strongest links only, so the picture stays readable
    H0 = nx.Graph([(u, v, d) for u, v, d in G.edges(data=True) if d["weight"] >= 0.25 and d["count"] >= 10])
    for n in H0:
        H0.nodes[n]["family"] = G.nodes[n]["family"]
    H = H0.subgraph(max(nx.connected_components(H0), key=len))
    pos = nx.kamada_kawai_layout(H, weight="dist") if False else nx.spring_layout(H, seed=C.SEED, weight="weight", k=1.1, iterations=200)
    fam = sorted({H.nodes[n]["family"] for n in H})
    cmap = {f: plt.cm.tab20(i % 20) for i, f in enumerate(fam)}
    m = metrics.set_index("concept")
    fig, ax = plt.subplots(figsize=(12, 8.5))
    nx.draw_networkx_edges(H, pos, alpha=.35, width=[1 + 5 * H[u][v]["weight"] for u, v in H.edges], edge_color="#555", ax=ax)
    nx.draw_networkx_nodes(H, pos, node_color=[cmap[H.nodes[n]["family"]] for n in H],
                           node_size=[80 + 6000 * m.pagerank.get(n, 0) for n in H], edgecolors="white", linewidths=1, ax=ax)
    top = set(m.sort_values("bridge_score", ascending=False).head(12).index)
    for n, (x, y) in pos.items():
        bold = n in top
        ax.text(x, y + .035, n, fontsize=8.5 if bold else 7, fontweight="bold" if bold else "normal", ha="center",
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="none", alpha=.75))
    handles = [plt.Line2D([], [], marker="o", ls="", color=cmap[f], label=f) for f in fam]
    ax.legend(handles=handles, fontsize=7, ncol=2, loc="lower left", title="module family")
    ax.axis("off"); ax.set_title("Fig 10. Strongest concept links (size = PageRank, bold = top bridge concepts)")
    _save(fig, "fig10_concept_graph")


def fig11_temporal(tpairs):
    fig, ax = plt.subplots(figsize=(5.5, 5))
    ax.scatter(tpairs.npmi_early, tpairs.npmi_late, color=BLUE, alpha=.7)
    lim = [tpairs[["npmi_early", "npmi_late"]].min().min() - .05, tpairs[["npmi_early", "npmi_late"]].max().max() + .05]
    ax.plot(lim, lim, "k:"); ax.set_xlabel("NPMI, early editions"); ax.set_ylabel("NPMI, late editions")
    ax.set_title("Fig 11. Link strength is stable over time (UAEU panel)")
    _save(fig, "fig11_temporal_stability")


def fig12_ablation(abl):
    d = abl[abl.method.isin(["s_count", "s_npmi", "s_aa_count"])].pivot(index="setting", columns="method", values="precision")
    fig, ax = plt.subplots(figsize=(9, 4.2))
    d.plot.barh(ax=ax); ax.set_xlabel("precision@50 against prerequisite edges"); ax.set_ylabel("")
    ax.set_title("Fig 12. Ablations (pools differ between settings: compare with care)")
    _save(fig, "fig12_ablation")


def make_all(out):
    P, S = out["P"], out["S"]
    fig01_courses_per_institution(P["courses_raw"], P["df"])
    fig02_description_length(P["courses_raw"], P["df"])
    fig03_ngrams_before_after(P["all"])
    fig04_concepts_per_course(P["all"])
    fig05_concept_frequency(P["X"])
    fig06_rules_scatter(out["rules"])
    fig07_algorithm_runtime(out["cmp"])
    fig08_precision_at_k(out["res"])
    fig09_louo(out["louo"])
    fig10_concept_graph(S["G"], out["cm"])
    tp = C.RES / "temporal_pairs.csv"
    if tp.exists():
        fig11_temporal(pd.read_csv(tp))
    fig12_ablation(out["abl"])

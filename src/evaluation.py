"""Weak-supervision evaluation (B owns this file).
IDEA: the dataset contains real prerequisite edges (course P is required before course C). We NEVER train on them.
We only ask: do the concept pairs that our unsupervised methods rank highest also appear unusually often on
CROSS-SUBJECT prerequisite edges (concept a in P, concept b in C, or the reverse)? That is a ranking check of mined
associations against an external, noisy reference. It is not a classifier."""
import numpy as np
import pandas as pd
import scipy.sparse as sp
from src import config as C


def eval_courses(all_courses: pd.DataFrame, concepts):
    """Courses used ONLY to read concepts at the two ends of a prerequisite edge: every course with >=1 kept concept.
    (Courses with a single concept never enter the mining step, so there is no leakage.)"""
    keep = set(concepts)
    d = all_courses.copy()
    d["concepts"] = d.concepts.map(lambda l: [c for c in l if c in keep])
    return d[d.concepts.str.len() >= 1]


def edge_concept_matrices(kept: pd.DataFrame, edges: pd.DataFrame, concepts, exclude_inst=None, only_inst=None):
    """Sparse matrices Xp, Xc (n_edges x n_concepts): concepts of the prerequisite course / of the target course.
    `kept` = output of eval_courses(). Only cross-subject edges (different `subject` prefix)."""
    col = {c: i for i, c in enumerate(concepts)}
    info = kept.set_index("course_id")[["subject", "concepts", "institution"]]
    e = edges[edges.src_id.isin(info.index) & edges.tgt_id.isin(info.index)].copy()
    if exclude_inst:
        e = e[~e.institution.isin(exclude_inst)]
    if only_inst:
        e = e[e.institution.isin(only_inst)]
    e = e[info.loc[e.src_id, "subject"].values != info.loc[e.tgt_id, "subject"].values]
    rows_p, cols_p, rows_c, cols_c = [], [], [], []
    for k, (s, t) in enumerate(zip(e.src_id, e.tgt_id)):
        for c in info.at[s, "concepts"]:
            if c in col: rows_p.append(k); cols_p.append(col[c])
        for c in info.at[t, "concepts"]:
            if c in col: rows_c.append(k); cols_c.append(col[c])
    shape = (len(e), len(concepts))
    Xp = sp.csr_matrix((np.ones(len(rows_p)), (rows_p, cols_p)), shape=shape)
    Xc = sp.csr_matrix((np.ones(len(rows_c)), (rows_c, cols_c)), shape=shape)
    Xp.data[:] = 1; Xc.data[:] = 1
    return Xp, Xc, e


def prereq_pair_labels(Xp, Xc, concepts, min_pre=C.EVAL_MIN_PRE_COUNT, min_lift=C.EVAL_MIN_EDGE_LIFT):
    """For every unordered concept pair: n_pre = number of cross-subject prerequisite edges linking the two concepts,
    edge_lift = n_pre / expected under independence (frequency adjusted). label = n_pre>=min_pre and edge_lift>=min_lift."""
    E = Xp.shape[0]
    M = (Xp.T @ Xc).toarray()
    npre = M + M.T
    fp, fc = np.asarray(Xp.sum(0)).ravel(), np.asarray(Xc.sum(0)).ravel()
    expected = (np.outer(fp, fc) + np.outer(fc, fp)) / max(E, 1)
    iu, ju = np.triu_indices(len(concepts), k=1)
    d = pd.DataFrame({"a": np.array(concepts)[iu], "b": np.array(concepts)[ju], "n_pre": npre[iu, ju],
                      "expected": expected[iu, ju]})
    d["edge_lift"] = np.where(d.expected > 0, d.n_pre / d.expected.replace(0, np.nan), 0.0)
    d["label"] = (d.n_pre >= min_pre) & (d.edge_lift >= min_lift)
    return d, E


def score_methods(pairs: pd.DataFrame, G=None):
    """Adds one score column per method. All are UNSUPERVISED functions of the course-concept matrix."""
    from src.graph import adamic_adar_scores
    p = pairs.copy()
    p["s_count"] = p["count"].astype(float)                       # baseline: raw co-occurrence
    p["s_lift"] = p["lift"]
    p["s_npmi"] = p["npmi"]
    p["s_conf"] = np.maximum(p.conf_a_to_b, p.conf_b_to_a)
    p["s_lift_x_logcount"] = p["lift"] * np.log1p(p["count"])      # lift shrunk towards frequent pairs
    if G is not None:
        p["s_adamic_adar"] = adamic_adar_scores(G, p)
        r = lambda s: s.rank(pct=True)
        p["s_fusion"] = (r(p.npmi) + r(p.s_adamic_adar) + r(p.s_lift_x_logcount)) / 3
        p["s_aa_count"] = (r(p.s_adamic_adar) + r(p["count"])) / 2     # graph proximity + frequency
        mx = np.maximum(p.count_a, p.count_b)
        p["s_aa_count_spec"] = (r(p.s_adamic_adar) + r(p["count"]) + (1 - r(mx))) / 3   # + penalty for very common concepts
    return p


def precision_at_k(pool: pd.DataFrame, score_col, ks=C.KS, label_col="label", freq_col="count", n_bins=10):
    """Rows: k. Also returns the pool base rate (= expected precision of a random ranking) and a
    FREQUENCY-MATCHED base rate: for each pair in the top k, the share of positives among pool pairs in the
    same co-occurrence-count bin (deciles). lift_over_matched answers "is this just frequency?"."""
    base = pool[label_col].mean()
    if freq_col in pool.columns and len(pool) >= n_bins:
        b = pd.qcut(pool[freq_col].rank(method="first"), q=n_bins, labels=False, duplicates="drop")
        bin_rate = pool.groupby(b)[label_col].mean()
        pool = pool.assign(_bin_rate=b.map(bin_rate))
    else:
        pool = pool.assign(_bin_rate=base)
    ranked = pool.sort_values(score_col, ascending=False, kind="mergesort")
    out = []
    for k in ks:
        top = ranked.head(k)
        matched = top["_bin_rate"].mean()
        out.append(dict(method=score_col, k=k, precision=top[label_col].mean(), base_rate=base,
                        lift_over_random=(top[label_col].mean() / base) if base > 0 else np.nan,
                        matched_base_rate=matched,
                        lift_over_matched=(top[label_col].mean() / matched) if matched > 0 else np.nan,
                        n_positive_in_pool=int(pool[label_col].sum())))
    return out


def bootstrap_ci(pool, score_col, k, n=C.BOOTSTRAP_N, seed=C.SEED, label_col="label"):
    rng = np.random.default_rng(seed)
    top = pool.sort_values(score_col, ascending=False, kind="mergesort").head(k)[label_col].to_numpy()
    if len(top) == 0:
        return (np.nan, np.nan)
    b = [top[rng.integers(0, len(top), len(top))].mean() for _ in range(n)]
    return float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5))


def evaluate(pairs_scored: pd.DataFrame, labels: pd.DataFrame, ks=C.KS, only_cross=True, methods=None, ci=True):
    """Merge scores with prerequisite labels. Pool = cross-family pairs with enough co-occurrence AND
    both concepts present on at least one evaluation edge (otherwise a pair could never be positive)."""
    m = pairs_scored.merge(labels, on=["a", "b"], how="inner")
    if only_cross:
        m = m[m.cross]
    m = m[m.expected > 0]
    methods = methods or [c for c in m.columns if c.startswith("s_")]
    rows = []
    for s in methods:
        for r in precision_at_k(m, s, ks):
            if ci:
                lo, hi = bootstrap_ci(m, s, r["k"])
                r["ci_low"], r["ci_high"] = lo, hi
            rows.append(r)
    rnd = np.random.default_rng(C.SEED)
    return pd.DataFrame(rows), m


def leave_one_university_out(kept, X, edges, family, ks=(20, 50), min_pre=C.LOUO_MIN_PRE_COUNT, ev_courses=None):
    """Mine pair statistics on all OTHER universities, take labels from the held-out university only."""
    from src.mining import pair_table
    rows = []
    inst_counts = kept.institution.value_counts()
    for inst in sorted(set(kept.institution) - set(C.PARTIAL_PREREQ_INSTITUTIONS)):
        train_idx = kept.index[kept.institution != inst]
        Xtr = X.loc[train_idx]
        Xtr = Xtr.loc[:, Xtr.sum() >= 3]
        pairs = pair_table(Xtr, family, min_count=C.MIN_PAIR_COUNT)
        concepts = list(X.columns)
        Xp, Xc, e = edge_concept_matrices(ev_courses if ev_courses is not None else kept, edges, concepts, only_inst=[inst])
        if len(e) < C.LOUO_MIN_EDGES:
            continue
        lab, E = prereq_pair_labels(Xp, Xc, concepts, min_pre=min_pre)
        from src.graph import build_graph
        sc = score_methods(pairs, build_graph(pairs, family))
        res, pool = evaluate(sc, lab, ks=list(ks), ci=False)
        res["held_out"] = inst
        res["n_edges"] = E
        res["pool_size"] = len(pool)
        rows.append(res)
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def temporal_stability(courses_raw, extractor, prepare_fn, build_fn, onehot_fn, pair_fn,
                       institution=C.PANEL_INSTITUTION, split=C.EARLY_EDITIONS_END, min_count=3, top_k=30):
    """Compare pair statistics between an early and a late window of one institution's edition panel.
    Applies the dataset's disclosure_cohort filter (selective-disclosure confound)."""
    df = courses_raw[(courses_raw.institution == institution) & (courses_raw.disclosure_cohort.fillna("") == "")].copy()
    out = {}
    for name, sub in (("early", df[df.edition <= split]), ("late", df[df.edition > split])):
        d, _ = prepare_fn(sub.assign(institution=institution))
        d_all, _ = build_fn(d, extractor)
        Xw, kw = onehot_fn(d_all, min_count=3)
        out[name] = (pair_fn(Xw, extractor.family, min_count=min_count), len(Xw))
    e, l = out["early"][0], out["late"][0]
    m = e.merge(l, on=["a", "b"], suffixes=("_early", "_late"))
    from scipy.stats import spearmanr
    rho = spearmanr(m.npmi_early, m.npmi_late).statistic if len(m) > 3 else np.nan
    top_e = set(map(tuple, e[e.cross].sort_values("npmi", ascending=False).head(top_k)[["a", "b"]].to_numpy()))
    top_l = set(map(tuple, l[l.cross].sort_values("npmi", ascending=False).head(top_k)[["a", "b"]].to_numpy()))
    jac = len(top_e & top_l) / max(len(top_e | top_l), 1)
    summary = dict(institution=institution, n_early=out["early"][1], n_late=out["late"][1], pairs_in_both=len(m),
                   spearman_npmi=rho, topk_jaccard=jac, k=top_k)
    return summary, m

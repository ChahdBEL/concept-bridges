"""End-to-end pipeline (run: python scripts/run_pipeline.py). Notebooks import the same functions, step by step.
Every number in the report must come from here (results/*.csv)."""
import json
import shutil
import numpy as np
import pandas as pd
from src import config as C
from src import data_loading as dl, transactions as tr, mining as mn, graph as gr, evaluation as ev
from src.concepts import ConceptExtractor

BEST_METHOD = "s_aa_count"   # decided by the predeclared criteria in docs/DECISIONS.md (#12); the pipeline re-checks it


def prepare(dedup=True, boilerplate=True, representation="dictionary", courses=None, edges_raw=None):
    if courses is None:
        courses, edges_raw = dl.load_raw()
    if dedup:
        df, audit = dl.prepare_courses(courses)
    else:                                    # ablation: keep every edition of every course
        df, audit = _prepare_no_dedup(courses)
    ce = ConceptExtractor()
    all_, log = tr.build_transactions(df, ce, boilerplate_removal=boilerplate)
    if representation == "dictionary":
        X, kept = tr.onehot(all_)
        family = ce.family
    else:
        X, kept = tr.tfidf_transactions(all_)
        all_ = kept                            # prerequisite-edge evaluation must read the SAME representation
        family = {c: c for c in X.columns}     # unknown families: every pair counts as cross-module
    edges = dl.attach_prereq_edges(df, edges_raw)
    return dict(df=df, audit=audit, ce=ce, all=all_, log=log, X=X, kept=kept, family=family, edges=edges,
                courses_raw=courses, edges_raw=edges_raw)


def _prepare_no_dedup(courses):
    df = courses[~courses.institution.isin(C.EXCLUDE_INSTITUTIONS)].copy()
    df["description"] = df.description.fillna("").astype(str)
    df = df[df.description.str.split().str.len() >= C.MIN_DESC_WORDS].copy()
    df["description"] = df.description.str.split().str[:C.MAX_DESC_WORDS].str.join(" ")
    df["title"] = df.title.fillna("").astype(str)
    df["subject"] = df.subject.fillna("").astype(str)
    df = df.sort_values(["institution", "edition"]).reset_index(drop=True)
    df["course_id"] = df.index
    return df, {"final_courses": len(df), "final_institutions": df.institution.nunique()}


def score_and_label(P):
    """Pair table, graph, prerequisite labels and scored pairs for one prepared dataset."""
    X, kept, family = P["X"], P["kept"], P["family"]
    pairs = mn.pair_table(X, family)
    G = gr.build_graph(pairs, family)
    concepts = list(X.columns)
    evc = ev.eval_courses(P["all"], concepts)
    Xp, Xc, e = ev.edge_concept_matrices(evc, P["edges"], concepts, exclude_inst=C.PARTIAL_PREREQ_INSTITUTIONS)
    labels, n_edges = ev.prereq_pair_labels(Xp, Xc, concepts)
    scored = ev.score_methods(pairs, G)
    return dict(pairs=pairs, G=G, evc=evc, labels=labels, n_edges=len(e), scored=scored, concepts=concepts)


def ablation_table(courses, edges_raw):
    rows = []
    for name, kw in [("dictionary + boilerplate removal + dedup (FINAL)", {}),
                     ("no boilerplate removal", dict(boilerplate=False)),
                     ("no deduplication (all editions)", dict(dedup=False)),
                     ("TF-IDF keyphrases instead of dictionary", dict(representation="tfidf"))]:
        P = prepare(courses=courses, edges_raw=edges_raw, **kw)
        S = score_and_label(P)
        res, pool = ev.evaluate(S["scored"], S["labels"], ks=[50], ci=False,
                                only_cross=(kw.get("representation") != "tfidf"))
        for r in res.itertuples():
            rows.append(dict(setting=name, method=r.method, k=r.k, precision=r.precision, base_rate=r.base_rate,
                             lift_over_random=r.lift_over_random, n_courses=len(P["kept"]),
                             n_concepts=P["X"].shape[1], n_pairs=len(S["pairs"]), pool_size=len(pool)))
    return pd.DataFrame(rows)


def label_sensitivity(P, S, pre_grid=(2, 3, 5), lift_grid=(1.2, 1.5, 2.0), k=50):
    """Does the conclusion depend on how 'prerequisite-linked' is defined? Re-evaluate for a grid of label thresholds."""
    concepts = S["concepts"]
    Xp, Xc, e = ev.edge_concept_matrices(S["evc"], P["edges"], concepts, exclude_inst=C.PARTIAL_PREREQ_INSTITUTIONS)
    rows = []
    for mp in pre_grid:
        for ml in lift_grid:
            lab, _ = ev.prereq_pair_labels(Xp, Xc, concepts, min_pre=mp, min_lift=ml)
            res, pool = ev.evaluate(S["scored"], lab, ks=[k], ci=False)
            for r in res.itertuples():
                rows.append(dict(min_pre=mp, min_edge_lift=ml, method=r.method, k=k, precision=r.precision,
                                 base_rate=r.base_rate, lift_over_random=r.lift_over_random, pool_size=len(pool),
                                 n_positive=int(pool.label.sum())))
    return pd.DataFrame(rows)


def run_all(verbose=True):
    log = print if verbose else (lambda *a, **k: None)
    C.ART.mkdir(exist_ok=True); C.RES.mkdir(exist_ok=True)
    courses, edges_raw = dl.load_raw()
    P = prepare(courses=courses, edges_raw=edges_raw)
    ce, X, kept, family = P["ce"], P["X"], P["kept"], P["family"]
    log("courses kept:", X.shape)
    pd.DataFrame(list(P["audit"].items()), columns=["step", "value"]).to_csv(C.RES / "audit.csv", index=False)
    pd.DataFrame(list(dict(P["log"]).items()), columns=["rule", "n_removed"]).to_csv(C.RES / "cleaning_log.csv", index=False)

    # --- mining (3 algorithms x supports) ---
    cmp_ = mn.compare_algorithms(X)
    cmp_.to_csv(C.RES / "algo_comparison.csv", index=False)
    fi, _ = mn.mine_itemsets(X, "fpgrowth")
    rules = mn.make_rules(fi, len(X), family)
    rules.to_csv(C.RES / "rules_cross_module.csv", index=False)
    # same itemsets whatever the algorithm (sanity check)
    ref = {frozenset(s) for s in fi.itemsets}
    same = all({frozenset(s) for s in mn.mine_itemsets(X, a)[0].itemsets} == ref for a in mn.AVAILABLE_ALGORITHMS)
    log("algorithms agree:", same)

    # --- scoring + weak-supervision evaluation ---
    S = score_and_label(P)
    res, pool = ev.evaluate(S["scored"], S["labels"])
    res.to_csv(C.RES / "eval_global.csv", index=False)
    louo = ev.leave_one_university_out(kept, X, P["edges"], family, ev_courses=S["evc"])
    louo.to_csv(C.RES / "eval_louo.csv", index=False)
    summ = (louo.groupby(["method", "k"]).agg(mean_lift=("lift_over_random", "mean"),
            min_lift=("lift_over_random", "min"), mean_lift_matched=("lift_over_matched", "mean"),
            min_lift_matched=("lift_over_matched", "min"), n_universities=("held_out", "nunique")).reset_index())
    summ.to_csv(C.RES / "eval_louo_summary.csv", index=False)
    best = (summ[summ.k == 50].sort_values(["mean_lift", "min_lift"], ascending=False).iloc[0].method)
    log("best by LOUO (k=50):", best)

    label_sensitivity(P, S).to_csv(C.RES / "eval_sensitivity.csv", index=False)

    # --- graph / bridge concepts ---
    cm = gr.concept_metrics(S["G"])
    cm.to_csv(C.RES / "concept_metrics.csv", index=False)

    # --- temporal stability (UAEU edition panel) ---
    try:
        tsum, tpairs = ev.temporal_stability(courses, ce, dl.prepare_courses, tr.build_transactions,
                                              lambda d, **kw: tr.onehot(d, **kw), mn.pair_table)
        pd.DataFrame([tsum]).to_csv(C.RES / "temporal_stability.csv", index=False)
        tpairs.to_csv(C.RES / "temporal_pairs.csv", index=False)
        log("temporal:", tsum)
    except Exception as ex:   # keep the pipeline alive; the report states if this part is missing
        log("temporal stability skipped:", ex)

    # --- ablations (boilerplate / dedup / dictionary vs TF-IDF) ---
    abl = ablation_table(courses, edges_raw)
    abl.to_csv(C.RES / "ablations.csv", index=False)

    # --- artifacts for the app ---
    sc = S["scored"].merge(S["labels"][["a", "b", "n_pre", "edge_lift"]], on=["a", "b"], how="left")
    sc["link_score"] = sc[BEST_METHOD] if BEST_METHOD in sc else sc["s_count"]
    sc.sort_values("link_score", ascending=False).to_csv(C.ART / "pairs.csv", index=False)
    rules.to_csv(C.ART / "rules.csv", index=False)
    cm.to_csv(C.ART / "concept_metrics.csv", index=False)
    shutil.copy(C.DICT_PATH, C.ART / "concept_dictionary.csv")
    slim = kept[["course_id", "institution", "code", "title", "subject", "edition"]].copy()
    slim["concepts"] = kept.concepts.map("|".join)
    slim["snippet"] = kept.description.str.slice(0, 320)
    slim.to_csv(C.ART / "courses_slim.csv.gz", index=False)
    card = dict(audit=P["audit"], n_courses=int(len(X)), n_concepts=int(X.shape[1]),
                n_institutions=int(kept.institution.nunique()), n_pairs=int(len(sc)), n_rules=int(len(rules)),
                best_method_by_louo=str(best), method_used_in_app=BEST_METHOD,
                prereq_edges_used=int(S["n_edges"]), config={k: getattr(C, k) for k in dir(C)
                if k.isupper() and isinstance(getattr(C, k), (int, float, str, list))})
    (C.ART / "model_card.json").write_text(json.dumps(card, indent=2, default=str))
    log("done. artifacts in", C.ART)
    return dict(P=P, S=S, rules=rules, res=res, louo=louo, cmp=cmp_, cm=cm, abl=abl)

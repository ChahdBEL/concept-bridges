"""Run: python -m pytest -q   (no raw data needed: uses small synthetic data and the committed artifacts)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import pytest
from src import config as C
from src.cleaning import clean_description
from src.concepts import ConceptExtractor, norm
from src import mining as mn, evaluation as ev, graph as gr


@pytest.fixture(scope="module")
def ce():
    return ConceptExtractor()


def test_dictionary_has_no_duplicate_terms_and_known_families(ce):
    assert len(ce.family) >= 150
    assert all(f for f in ce.family.values())


def test_norm_protects_cpp_and_strips_accents():
    assert "cplusplus" in norm("C++ et théorie")
    assert norm("Systèmes d'exploitation") == "systemes d exploitation"


def test_extraction_english_and_french(ce):
    en = ce.extract("Graph theory, relational databases and SQL with the Java programming language.")
    assert {"graph theory", "sql", "java"} <= set(en)
    fr = ce.extract("Les bases de données et la théorie des graphes, systèmes distribués.")
    assert {"databases", "graph theory", "distributed systems"} <= set(fr)


def test_extraction_ignores_unrelated_text(ce):
    assert ce.extract("We study cooking and painting in a friendly atmosphere.") == []


def test_cleaning_removes_boilerplate_but_keeps_content():
    t = "Introduces relational databases. Prerequisite: CMPS 200. Tech fee applies. Students cannot receive credit for both."
    out = clean_description(t)
    assert "relational databases" in out and "Prerequisite" not in out and "fee" not in out and "CMPS" not in out


def _toy_matrix():
    rng = np.random.default_rng(0)
    n = 400
    a = rng.random(n) < .30
    b = a & (rng.random(n) < .8) | (~a & (rng.random(n) < .05))     # strongly associated with a
    c = rng.random(n) < .30                                          # independent
    return pd.DataFrame({"a": a, "b": b, "c": c})


def test_pair_table_metrics_are_consistent():
    X = _toy_matrix()
    fam = {"a": "F1", "b": "F2", "c": "F3"}
    p = mn.pair_table(X, fam, min_count=1).set_index(["a", "b"])
    r = p.loc[("a", "b")]
    n = len(X)
    assert r["count"] == int((X.a & X.b).sum())
    assert r["lift"] == pytest.approx(((X.a & X.b).mean()) / (X.a.mean() * X.b.mean()), rel=1e-4)
    assert -1 <= r["npmi"] <= 1
    assert r["lift"] > 1.5 and p.loc[("a", "c")]["lift"] < 1.5          # real association vs independent


def test_algorithms_find_identical_itemsets():
    X = _toy_matrix()
    ref = None
    for a in mn.AVAILABLE_ALGORITHMS:
        fi, _ = mn.mine_itemsets(X, a, 0.05, 3)
        s = {frozenset(x) for x in fi.itemsets}
        ref = ref or s
        assert s == ref


def test_cross_module_rules_only_cross_families():
    X = _toy_matrix()
    fam = {"a": "F1", "b": "F2", "c": "F1"}
    fi, _ = mn.mine_itemsets(X, "fpgrowth", 0.05, 3)
    r = mn.make_rules(fi, len(X), fam, min_conf=0.1, min_lift=1.0)
    for ante, cons in zip(r.antecedent, r.consequent):
        assert {fam[x] for x in ante.split(" + ")}.isdisjoint({fam[x] for x in cons.split(" + ")})


def test_precision_at_k_and_random_base_rate():
    pool = pd.DataFrame({"s": [.9, .8, .7, .1, .05, .0], "label": [True, True, False, False, False, True]})
    r = pd.DataFrame(ev.precision_at_k(pool, "s", ks=[2]))
    assert r.precision.iloc[0] == 1.0 and r.base_rate.iloc[0] == pytest.approx(0.5)
    assert r.lift_over_random.iloc[0] == pytest.approx(2.0)


def test_graph_path_and_participation():
    pairs = pd.DataFrame({"a": ["x", "y"], "b": ["y", "z"], "count": [20, 20], "lift": [3, 3], "npmi": [.5, .5]})
    G = gr.build_graph(pairs, {"x": "A", "y": "B", "z": "C"}, min_npmi=.1, min_count=5)
    assert gr.learning_path(G, "x", "z") == ["x", "y", "z"]
    assert gr.participation(G, "y") == pytest.approx(0.5)


def test_app_engine_on_committed_artifacts():
    from src.app_logic import Engine
    E = Engine()
    res = E.analyze_text("This course covers relational databases, SQL, normalization and transaction processing.")
    assert len(res["known"]) >= 3
    sug = E.suggest(res["known"])
    assert len(sug) > 0 and sug.score.between(0, 1).all()
    assert E.analyze_text("cooking class")["known"] == []
    assert (E.path("graph theory", "data mining")[0])[0] == "graph theory"


def test_esi_module_roundtrip(tmp_path, ce):
    from src import esi
    from src.app_logic import Engine
    csv = tmp_path / "m.csv"
    pd.DataFrame({"programme": ["3I-SI"] * 3, "module": ["Algorithmique", "Bases de données", "Fouille de données"],
                  "prerequis": ["", "Algorithmique", "Bases de données, Algorithmique"],
                  "objectifs": ["Structures de données et algorithmes", "Modèle relationnel et SQL", "Règles d'association et classification"],
                  "contenu": ["tri, arbres, graphes", "normalisation, transactions, SQL", "apriori, clustering, regression"]}).to_csv(csv, index=False)
    m = esi.add_concepts(esi.load_modules(csv), ce)
    assert m.n_concepts.min() >= 2
    assert len(esi.prereq_edges(m)) == 3
    assert len(esi.case_study(Engine(), m)) == 3

"""Tests of the relation explainer. Run: python -m pytest -q   (no raw data and no internet needed)."""
import json
import sys
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import pytest
from src import config as C
from src.app_logic import Engine
from src.relations import KNOWLEDGE_PATH, RelationExplainer


@pytest.fixture(scope="module")
def R():
    return RelationExplainer(Engine())


def test_knowledge_file_is_complete_and_uses_known_concepts():
    k = json.loads(KNOWLEDGE_PATH.read_text(encoding="utf-8"))
    dico = set(pd.read_csv(C.DICT_PATH).concept)
    ids = [e["id"] for e in k["entries"]]
    assert len(ids) == len(set(ids)) and len(ids) >= 15
    for e in k["entries"]:
        assert e["relation"] in k["relation_types"], e["id"]
        for c in e["a"] + e["b"] + (e["provider"] or []):
            assert c in dico, f"{e['id']}: unknown concept {c}"
        assert set(e["provider"] or []) <= set(e["a"]) | set(e["b"]), e["id"]
        assert e["headline"] and e["summary"] and e["in_practice"] and e["study_tip"]
        assert len(e["connections"]) >= 3, e["id"]
        for c in e["connections"]:
            assert c["title"] and c["title_fr"] and len(c["text"]) > 40 and c["terms"], (e["id"], c["title"])
        assert "http" not in json.dumps(e), "no invented URLs in expert notes"


def test_database_and_graph_theory_is_explained_even_without_measured_link(R):
    rel = R.module_relation("Bases de données", "Théorie des graphes")
    assert rel["level"] == "expert-only" and rel["measured"] == []
    e = rel["notes"][0]["entry"]
    assert e["id"] == "databases-graph-theory"
    titles = " ".join(c["title"] for c in e["connections"]).lower()
    assert "graph databases" in titles and "indexes" in titles and "transactions" in titles
    md = R.to_markdown(rel)
    assert "Neo4j" in md and "domain knowledge" in md


def test_direction_does_not_depend_on_the_order_of_the_modules(R):
    r1 = R.module_relation("Bases de données", "Théorie des graphes")
    r2 = R.module_relation("Théorie des graphes", "Bases de données")
    assert r1["notes"][0]["relation_sentence"].startswith("Théorie des graphes provides")
    assert r2["notes"][0]["relation_sentence"].startswith("Théorie des graphes provides")
    r3 = R.module_relation("Fouille de données", "Bases de données")
    assert r3["notes"][0]["relation_sentence"].startswith("Bases de données comes first")


def test_measured_and_expert_agree_for_data_mining_and_databases(R):
    rel = R.module_relation("data mining", "databases")
    assert rel["level"] == "expert+data"
    m = rel["measured"][0]
    assert m["count"] == 13 and m["lift"] > 6 and 0 <= m["p_b_given_a"] <= 1
    assert "13 courses" in m["sentence"]
    assert rel["shared"], "shared neighbours explain through which topics they connect"
    assert rel["evidence"], "real example courses are returned"


def test_unrelated_and_unknown_modules_are_not_invented(R):
    assert R.module_relation("blabla xyz", "databases")["level"] == "unrecognised"
    rel = R.module_relation(["thermodynamics"], ["databases"])
    assert rel["level"] in ("none", "indirect") and rel["notes"] == []
    assert "NOT an explanation" in rel["level_text"] or "No evidence" in rel["level_text"]


def _fake_pair(a, b, ab, ba, count=30, lift=3.0):
    return SimpleNamespace(a=a, b=b, conf_a_to_b=ab, conf_b_to_a=ba, count=count, count_a=100, count_b=100, lift=lift,
                           npmi=.3, link_score=.9, n_pre=0, cross=True)


@pytest.mark.parametrize("ab,ba,shape,inner", [(0.7, 0.2, "nested", "x"), (0.2, 0.7, "nested", "y"),
                                                (0.4, 0.35, "twins", None), (0.1, 0.12, "occasional", None)])
def test_shape_of_the_measured_relation(ab, ba, shape, inner):
    class Stub:
        def pair(self, a, b): return _fake_pair("x", "y", ab, ba)
        def fam_name(self, c): return "F"
    R = RelationExplainer.__new__(RelationExplainer)
    R.E = Stub()
    d = R.measured_pair("x", "y")
    assert d["shape"] == shape and (inner is None or d["inner"] == inner)
    d2 = R.measured_pair("y", "x")                         # reversed order must give the same shape and the same inner concept
    assert d2["shape"] == shape and (inner is None or d2["inner"] == inner)

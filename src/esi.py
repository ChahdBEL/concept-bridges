"""OPTIONAL local case study on ESI module sheets (data/esi/modules.csv, produced by scripts/esi_scraper.ipynb).
Columns needed: programme, module, prerequis, objectifs, contenu. French text works because the dictionary has French synonyms."""
import re
import numpy as np
import pandas as pd
import scipy.sparse as sp
from pathlib import Path
from src import config as C
from src import evaluation as ev
from src.concepts import norm

ESI_PATH = C.ROOT / "data" / "esi" / "modules.csv"


def load_modules(path=ESI_PATH):
    m = pd.read_csv(path).fillna("")
    for c in ("module", "prerequis", "objectifs", "contenu", "programme"):
        if c not in m:
            m[c] = ""
    m = m[m.module.str.len() > 2].drop_duplicates(["programme", "module"]).reset_index(drop=True)
    m["module_id"] = m.index
    return m


def add_concepts(m: pd.DataFrame, extractor):
    m = m.copy()
    m["concepts"] = (m.module + ". " + m.objectifs + ". " + m.contenu).map(extractor.extract)
    m["n_concepts"] = m.concepts.str.len()
    return m


def _compact(s):
    return re.sub(r"[^a-z0-9]", "", norm(s))


def prereq_edges(m: pd.DataFrame):
    """A module is a prerequisite of another when its title (spaces/accents ignored) or its code appears in the other's `prerequis` text."""
    titles = {r.module_id: _compact(r.module) for r in m.itertuples() if len(_compact(r.module)) >= 6}
    codes = {r.module_id: _compact(getattr(r, "code_ue", "")) for r in m.itertuples()}
    rows = []
    for r in m.itertuples():
        pre_raw = norm(r.prerequis)
        if not pre_raw:
            continue
        pre_c, toks = _compact(r.prerequis), set(pre_raw.split())
        for mid, t in titles.items():
            if mid != r.module_id and (t in pre_c or (len(codes[mid]) >= 3 and codes[mid] in toks)):
                rows.append((mid, r.module_id))
    return pd.DataFrame(rows, columns=["src_id", "tgt_id"]).drop_duplicates()


def case_study(engine, m: pd.DataFrame, top_n=5):
    """For each ESI module: concepts found + the strongest cross-module suggestions from the mined Gulf-university statistics."""
    rows = []
    for r in m.itertuples():
        known = [c for c in r.concepts if c in engine.concepts]
        sug = engine.suggest(known, top_n=top_n) if len(known) >= 2 else pd.DataFrame()
        rows.append(dict(programme=r.programme, module=r.module, concepts=", ".join(known),
                         suggestions=", ".join(sug.concept) if len(sug) else "(low evidence)"))
    return pd.DataFrame(rows)


def validate(engine, m: pd.DataFrame, ks=(10, 20, 50)):
    """External check on ESI: do the pairs ranked highest by the model (mined on OTHER universities) also appear on ESI prerequisite edges?"""
    e = prereq_edges(m)
    concepts = sorted(set(engine.concepts))
    col = {c: i for i, c in enumerate(concepts)}
    cs = m.set_index("module_id").concepts
    rp, cp, rc, cc = [], [], [], []
    for k, (s, t) in enumerate(zip(e.src_id, e.tgt_id)):
        for c in cs[s]:
            if c in col: rp.append(k); cp.append(col[c])
        for c in cs[t]:
            if c in col: rc.append(k); cc.append(col[c])
    shape = (len(e), len(concepts))
    Xp = sp.csr_matrix((np.ones(len(rp)), (rp, cp)), shape=shape)
    Xc = sp.csr_matrix((np.ones(len(rc)), (rc, cc)), shape=shape)
    Xp.data[:] = 1; Xc.data[:] = 1
    lab, n_edges = ev.prereq_pair_labels(Xp, Xc, concepts, min_pre=1, min_lift=1.0)
    pairs = engine.pairs.copy()
    pairs["s_link"] = pairs.link_score
    pairs["s_count"] = pairs["count"].astype(float)
    res, pool = ev.evaluate(pairs, lab, ks=list(ks), methods=["s_link", "s_count"], ci=False)
    return res, pool, len(e)

"""Optional local case study on ESI module sheets (data/esi/modules.csv, produced by scripts/esi_scraper.ipynb).
Columns needed: programme, module, prerequis, objectifs, contenu. French text works because the dictionary has French synonyms."""
import numpy as np
import pandas as pd
import scipy.sparse as sp
from pathlib import Path
from src import config as C
from src import evaluation as ev
from src.concepts import norm

ESI_PATH = C.ROOT / "data" / "esi" / "modules.csv"
ELEARN_PATH = C.ROOT / "data" / "esi" / "elearn_courses.csv"   # built by scripts/build_elearn_courses.py

YEAR_ORDER = ["1CP", "2CP", "1SC", "2SC", "3SC"]
YEAR_LABELS = {
    "1CP": "1st year - classe préparatoire (1CP)", "2CP": "2nd year - classe préparatoire (2CP)",
    "1SC": "1st year - second cycle (1SC)", "2SC": "2nd year - second cycle (2SC)",
    "3SC": "3rd year - second cycle (3SC)",
}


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


def prereq_edges(m: pd.DataFrame):
    """A module is a prerequisite of another when its (normalised) title appears in the other's `prerequis` text."""
    titles = {r.module_id: norm(r.module) for r in m.itertuples() if len(norm(r.module)) >= 6}
    rows = []
    for r in m.itertuples():
        pre = norm(r.prerequis)
        if not pre:
            continue
        for mid, t in titles.items():
            if mid != r.module_id and t in pre:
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


# ---------------------------------------------------------------- e-learn catalogue (student view)
def load_elearn(path=ELEARN_PATH) -> pd.DataFrame:
    """The e-learn course catalogue with the curated concepts. Returns an empty frame if the file is missing."""
    cols = ["year_code", "track", "semester", "module", "course_id", "concepts"]
    if not Path(path).exists():
        return pd.DataFrame(columns=cols + ["concept_list", "label"])
    d = pd.read_csv(path).fillna("")
    d["concept_list"] = d.concepts.map(lambda s: [c for c in str(s).split("|") if c])
    d["year_rank"] = d.year_code.map({y: i for i, y in enumerate(YEAR_ORDER)})
    d = d.sort_values(["year_rank", "track", "semester", "module"], kind="stable").reset_index(drop=True)
    d["label"] = [f"{r.module}  ·  {r.year_code}" + (f" {r.track}" if r.track and r.track != "common" else "")
                  + (f" {r.semester}" if r.semester != "S1" else "") for r in d.itertuples()]
    return d.drop(columns="year_rank")


def tracks_of(cat: pd.DataFrame, year: str):
    """Specialities offered in a year ('common' modules are shared by all of them and are not a choice)."""
    return sorted(t for t in cat[cat.year_code == year].track.unique() if t and t != "common")


def select_modules(cat: pd.DataFrame, year: str, track=None, earlier=False):
    """course_id of every module a student of `year` (+ `track`) follows. With earlier=True the previous years are added
    too (whole-year modules, plus the same track when a previous year had that track)."""
    if cat.empty:
        return []
    last = YEAR_ORDER.index(year)
    keep = []
    for r in cat.itertuples():
        i = YEAR_ORDER.index(r.year_code)
        if i > last or (i < last and not earlier):
            continue
        if r.track in ("", "common") or r.track == track:
            keep.append(int(r.course_id))
    return keep


def concepts_of_modules(cat: pd.DataFrame, course_ids, engine=None):
    """(known, unknown): concepts of the chosen modules in first-seen order. `unknown` = in the dictionary but absent
    from the mined graph (too rare to produce any link)."""
    seen, known, unknown = set(), [], []
    for r in cat[cat.course_id.isin(list(course_ids))].itertuples():
        for c in r.concept_list:
            if c in seen:
                continue
            seen.add(c)
            (known if engine is None or c in engine.concepts else unknown).append(c)
    return known, unknown


def module_links(engine, cat: pd.DataFrame, course_ids, min_count=C.APP_MIN_COUNT, top_n=25):
    """Links BETWEEN the student's modules: for each pair of modules, the strongest mined concept link between a concept
    of one and a concept of the other (concepts they share are reported separately: that is repetition, not a bridge)."""
    sel = cat[cat.course_id.isin(list(course_ids)) & (cat.concept_list.str.len() > 0)]
    # identical titles/concepts taught in several tracks (e.g. Robotique) are one module for the student
    sel = sel.drop_duplicates(["module", "concepts"])
    rows = []
    recs = [(r.label, [c for c in r.concept_list if c in engine.concepts]) for r in sel.itertuples()]
    for i in range(len(recs)):
        for j in range(i + 1, len(recs)):
            (la, ca), (lb, cb) = recs[i], recs[j]
            shared = sorted(set(ca) & set(cb))
            best = None
            for a in set(ca) - set(cb):
                for b in set(cb) - set(ca):
                    r = engine.pair(a, b)
                    if r is None or r.count < min_count or r.lift < engine.min_lift:
                        continue
                    if best is None or r.link_score > best[0]:
                        best = (r.link_score, a, b, int(r.count), r.lift)
            if best or shared:
                rows.append(dict(module_a=la, module_b=lb,
                                 strongest_link=f"{best[1]} + {best[2]}" if best else "",
                                 courses_with_both=best[3] if best else 0,
                                 lift=round(best[4], 1) if best else None,
                                 link_score=round(best[0], 3) if best else 0.0,
                                 shared_concepts=", ".join(shared)))
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    return df.sort_values(["link_score", "shared_concepts"], ascending=False).head(top_n).reset_index(drop=True)

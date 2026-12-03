"""Member A. Dictionary round tools (run from the project root, raw data in data/raw/).

  python scripts/a_dictionary_round.py coverage
      How many courses have 0, 1, 2+ concepts, and which frequent phrases are missing in courses that have exactly ONE concept
      (they are one concept away from being usable). Writes results/a_near_usable_terms.csv.

  python scripts/a_dictionary_round.py gain data/dictionary_proposals_round1.csv
      For every proposed term: in how many courses it matches, how many of those are NEW for its concept, how many courses
      would become usable (1 -> 2 concepts). Then the overall before/after (courses kept, concepts kept). Writes results/a_round_gain.csv.
      Nothing is changed.

  python scripts/a_dictionary_round.py apply data/dictionary_proposals_round1.csv [--min-new 3]
      Writes the accepted proposals into data/concept_dictionary.csv and appends one line per change to docs/dictionary_changelog.md.
      A proposal is accepted when it matches >= --min-new courses that did not already have the concept (default 3).
      Afterwards run: python scripts/run_pipeline.py
"""
import sys, re, argparse, tempfile, datetime as dt
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config as C, pipeline as pl, transactions as tr
from src.concepts import ConceptExtractor, norm, suggest_new_terms

CHANGELOG = C.ROOT / "docs" / "dictionary_changelog.md"


def load_proposals(path):
    p = pd.read_csv(path).fillna("")
    p["nterm"] = p.term.map(norm)
    return p


def term_rx(term):
    return re.compile(r"(?<![a-z0-9])" + re.escape(norm(term)) + r"(?:s|es)?(?![a-z0-9])")


def term_gain(all_, proposals):
    """Per-term numbers on the course table `all_` (columns text_clean, concepts, n_concepts)."""
    texts = all_.text_clean.map(norm)
    rows = []
    for r in proposals.itertuples():
        rx = term_rx(r.term)
        hit = texts.map(lambda t: bool(rx.search(t)))
        new = hit & all_.concepts.map(lambda cs: r.concept not in cs)
        rows.append(dict(term=r.term, concept=r.concept, courses_matching=int(hit.sum()),
                         new_for_concept=int(new.sum()), newly_usable=int((new & (all_.n_concepts == 1)).sum())))
    return pd.DataFrame(rows)


def build_dictionary(base: pd.DataFrame, proposals: pd.DataFrame):
    """Apply proposals to a dictionary table (concept, family, synonyms). New concept = concept not yet in the table."""
    d = base.fillna("").copy()
    for r in proposals.itertuples():
        if r.concept in set(d.concept):
            i = d.index[d.concept == r.concept][0]
            syn = [s for s in str(d.at[i, "synonyms"]).split(";") if s.strip()]
            if norm(r.term) != norm(r.concept) and r.term not in syn:
                syn.append(r.term)
            d.at[i, "synonyms"] = ";".join(syn)
        else:
            if not r.family:
                raise ValueError(f"new concept '{r.concept}' needs a family")
            d.loc[len(d)] = [r.concept, r.family, ""]
            if norm(r.term) != norm(r.concept):
                d.at[len(d) - 1, "synonyms"] = r.term
    return d


def reextract(all_, dictionary_df):
    with tempfile.TemporaryDirectory() as tmp:
        f = Path(tmp) / "dict.csv"
        dictionary_df.to_csv(f, index=False)
        ce = ConceptExtractor(f)          # raises ValueError when a term belongs to two concepts
    out = all_.copy()
    out["concepts"] = out.text_clean.map(ce.extract)
    out["n_concepts"] = out.concepts.str.len()
    return out


def summary(all_):
    X, kept = tr.onehot(all_)
    return dict(courses_kept=len(kept), concepts_kept=X.shape[1],
                courses_with_0=int((all_.n_concepts == 0).sum()), courses_with_1=int((all_.n_concepts == 1).sum()),
                courses_with_2plus=int((all_.n_concepts >= 2).sum()))


def cmd_coverage(P):
    a = P["all"]
    s = summary(a)
    print(f"deduplicated courses: {len(a)}")
    print(f"  with 0 concepts: {s['courses_with_0']} | exactly 1: {s['courses_with_1']} | 2 or more: {s['courses_with_2plus']}")
    print(f"  usable after concept filters (courses kept, concepts kept): {s['courses_kept']}, {s['concepts_kept']}")
    ce = P["ce"]
    near = suggest_new_terms(a[a.n_concepts == 1], ce, top_n=150, min_df=6)
    near.to_csv(C.RES / "a_near_usable_terms.csv", index=False)
    print("\nTop missing phrases in courses that have exactly ONE concept (one concept from usable):")
    print(near.head(40).to_string(index=False))
    print("\nwritten", C.RES / "a_near_usable_terms.csv")


def cmd_gain(P, proposals_path):
    prop = load_proposals(proposals_path)
    a = P["all"]
    g = term_gain(a, prop)
    g.to_csv(C.RES / "a_round_gain.csv", index=False)
    pd.set_option("display.width", 200)
    print(g.sort_values("new_for_concept", ascending=False).to_string(index=False))
    before = summary(a)
    after = summary(reextract(a, build_dictionary(P["ce"].dictionary, prop)))
    print("\nOVERALL (all proposals together)   before -> after")
    for k in before:
        print(f"  {k:18s} {before[k]:6d} -> {after[k]:6d}")
    print("\nterms matching no course as NEW (candidates to drop):",
          ", ".join(g[g.new_for_concept == 0].term) or "none")


def cmd_apply(P, proposals_path, min_new):
    prop = load_proposals(proposals_path)
    g = term_gain(P["all"], prop)
    ok = prop[(g.new_for_concept >= min_new).values]
    rej = prop[(g.new_for_concept < min_new).values]
    new_dict = build_dictionary(P["ce"].dictionary, ok)
    reextract(P["all"].head(5), new_dict)   # fails loudly when a term is used by two concepts
    new_dict.to_csv(C.DICT_PATH, index=False)
    today = dt.date.today().strftime("%d %b")
    lines = [f"{today} | A | add '{r.term}' -> {r.concept}" + (f" (new concept, family {r.family})" if r.family else " (synonym)")
             + f" | matches {int(g.loc[i, 'new_for_concept'])} courses new for the concept"
             for i, r in zip(ok.index, ok.itertuples())]
    with open(CHANGELOG, "a", encoding="utf-8") as f:
        f.write("\n" + "\n".join(lines) + "\n")
    print(f"accepted {len(ok)} proposals, rejected {len(rej)} (fewer than {min_new} new courses): {', '.join(rej.term)}")
    print("dictionary written:", C.DICT_PATH, "| changelog appended:", CHANGELOG)
    print("NEXT: python scripts/run_pipeline.py")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["coverage", "gain", "apply"])
    ap.add_argument("proposals", nargs="?")
    ap.add_argument("--min-new", type=int, default=3)
    a = ap.parse_args()
    P = pl.prepare()
    if a.mode == "coverage":
        cmd_coverage(P)
    elif a.mode == "gain":
        cmd_gain(P, a.proposals)
    else:
        cmd_apply(P, a.proposals, a.min_new)

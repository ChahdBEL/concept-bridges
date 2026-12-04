"""Member A. Audit the dictionary: which terms are risky (ambiguous) and how much they matter.
Usage: python scripts/a_term_audit.py
Writes results/a_term_audit.csv and prints the terms to check by hand.

For every term: courses it matches, courses where it is the ONLY evidence for its concept (sole),
and 3 short contexts. Single-word terms with many sole courses are the ones to read first.
Nothing is changed. Decide by reading contexts, then edit data/concept_dictionary.csv and log it.
"""
import re
import sys
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config as C, pipeline as pl
from src.concepts import norm


def rx(term):
    return re.compile(r"(?<![a-z0-9])" + re.escape(norm(term)) + r"(?:s|es)?(?![a-z0-9])")


def main():
    P = pl.prepare()
    a = P["all"]
    texts = a.text_clean.map(norm).tolist()
    d = P["ce"].dictionary.fillna("")
    rows, per_concept = [], {}
    for r in d.itertuples():
        terms = {norm(r.concept)} | {norm(t) for t in str(r.synonyms).split(";") if t.strip()}
        hits = {t: [bool(rx(t).search(x)) for x in texts] for t in terms}
        n_hit = [sum(h[i] for h in hits.values()) for i in range(len(texts))]
        for t, h in hits.items():
            idx = [i for i, v in enumerate(h) if v]
            sole = sum(1 for i in idx if n_hit[i] == 1)
            ctx = []
            for i in idx[:3]:
                m = rx(t).search(texts[i])
                ctx.append(texts[i][max(0, m.start() - 40): m.end() + 40])
            rows.append(dict(term=t, concept=r.concept, words=len(t.split()), courses=len(idx), sole=sole,
                             contexts=" || ".join(ctx)))
    out = pd.DataFrame(rows).sort_values(["words", "sole"], ascending=[True, False])
    C.RES.mkdir(exist_ok=True)
    out.to_csv(C.RES / "a_term_audit.csv", index=False)
    risky = out[(out.words == 1) & (out.sole >= 10)]
    pd.set_option("display.width", 250, "display.max_colwidth", 120)
    print(f"terms: {len(out)} | single-word terms with >= 10 sole courses: {len(risky)}")
    print(risky[["term", "concept", "courses", "sole"]].head(40).to_string(index=False))
    print("\nRead the contexts of these in results/a_term_audit.csv before the freeze.")


if __name__ == "__main__":
    main()

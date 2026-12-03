"""Member A: list French phrases in ESI modules that no concept covers.
Usage: python scripts/a_esi_coverage.py
Reads data/esi/modules.csv (not committed), writes results/a_esi_uncovered_phrases.csv.
"""
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from src.concepts import ConceptExtractor, norm


STOP = set("""de du des la le les l d un une et en au aux a pour par sur dans avec ou
sous ce cette ces se sa son ses que qui est sont etre notions introduction cours
chapitre partie type types generalites principes etude utilisation""".split())

def main():
    df = pd.read_csv("data/esi/modules.csv").fillna("")
    ce = ConceptExtractor()
    rx = [(c, re.compile(r"\b" + re.escape(t) + r"(s|es)?\b")) for t, c in ce.term2concept.items()]
    covered_modules = 0
    cnt, ex = Counter(), {}
    for _, r in df.iterrows():
        text = norm(" ".join(str(r.get(k, "")) for k in ("module", "objectifs", "contenu")))
        if any(p.search(text) for _, p in rx):
            covered_modules += 1
        masked = text
        for _, p in rx:
            masked = p.sub(" ", masked)
        words = masked.split()
        seen = set()
        for n in (2, 3):
            for i in range(len(words) - n + 1):
                g = words[i:i + n]
                if g[0] in STOP or g[-1] in STOP or any(len(w) < 3 for w in (g[0], g[-1])):
                    continue
                s = " ".join(g)
                if s not in seen:
                    seen.add(s); cnt[s] += 1; ex.setdefault(s, r.get("module", ""))
    out = pd.DataFrame([(s, c, ex[s]) for s, c in cnt.items() if c >= 2],
                       columns=["phrase", "n_modules", "example_module"]).sort_values("n_modules", ascending=False)
    Path("results").mkdir(exist_ok=True)
    out.to_csv("results/a_esi_uncovered_phrases.csv", index=False)
    print(f"modules: {len(df)}  with >=1 concept: {covered_modules}")
    print(out.head(40).to_string(index=False))

if __name__ == "__main__":
    main()

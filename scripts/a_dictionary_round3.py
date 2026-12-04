"""Member A. Apply a cleanup file (actions remove / add / rename) to data/concept_dictionary.csv.
Usage: python scripts/a_dictionary_round3.py data/dictionary_round3_cleanup.csv
Columns: action (remove|add|rename), term, concept, new_concept, note.
 remove: delete a synonym from a concept. add: add a synonym. rename: change a concept name.
Writes the dictionary, appends one line per change to docs/dictionary_changelog.md, then run:
python scripts/run_pipeline.py
"""
import sys
import datetime as dt
import tempfile
from pathlib import Path
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config as C
from src.concepts import ConceptExtractor, norm

CHANGELOG = C.ROOT / "docs" / "dictionary_changelog.md"


def main(path):
    d = pd.read_csv(C.DICT_PATH).fillna("")
    acts = pd.read_csv(path).fillna("")
    today = dt.date.today().strftime("%d %b")
    log, problems = [], []
    for r in acts.itertuples():
        if r.action == "rename":
            if r.concept not in set(d.concept):
                problems.append(f"rename: concept '{r.concept}' not found"); continue
            d.loc[d.concept == r.concept, "concept"] = r.new_concept
            log.append(f"{today} | A | rename concept '{r.concept}' -> '{r.new_concept}' | {r.note}")
            continue
        if r.concept not in set(d.concept):
            problems.append(f"{r.action} '{r.term}': concept '{r.concept}' not found"); continue
        i = d.index[d.concept == r.concept][0]
        syn = [s for s in str(d.at[i, "synonyms"]).split(";") if s.strip()]
        if r.action == "remove":
            keep = [s for s in syn if norm(s) != norm(r.term)]
            if len(keep) == len(syn):
                problems.append(f"remove '{r.term}': not a synonym of '{r.concept}'"); continue
            d.at[i, "synonyms"] = ";".join(keep)
            log.append(f"{today} | A | remove '{r.term}' from {r.concept} | {r.note}")
        elif r.action == "add":
            if any(norm(s) == norm(r.term) for s in syn):
                problems.append(f"add '{r.term}': already present"); continue
            d.at[i, "synonyms"] = ";".join(syn + [r.term])
            log.append(f"{today} | A | add '{r.term}' -> {r.concept} (synonym) | {r.note}")
    with tempfile.TemporaryDirectory() as tmp:        # raises ValueError if a term now belongs to two concepts
        f = Path(tmp) / "dict.csv"
        d.to_csv(f, index=False)
        ConceptExtractor(f)
    d.to_csv(C.DICT_PATH, index=False)
    with open(CHANGELOG, "a", encoding="utf-8") as f:
        f.write("\n" + "\n".join(log) + "\n")
    print(f"applied {len(log)} changes; problems: {len(problems)}")
    for p in problems:
        print("  PROBLEM:", p)
    print("NEXT: python scripts/run_pipeline.py")


if __name__ == "__main__":
    main(sys.argv[1])

"""Creates results/human_rating_template.csv: 60 top cross-module links in RANDOM order, scores hidden.
Each member rates every row in their own column: 2 = meaningful and useful for a student, 1 = true but obvious/trivial,
0 = wrong or meaningless. Rate ALONE, do not compare before finishing. Then run scripts/summarize_ratings.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np, pandas as pd
from src import config as C
from src.app_logic import Engine

E = Engine()
top = E.pairs[(E.pairs.cross) & (E.pairs["count"] >= 10)].sort_values("link_score", ascending=False).head(60)
rows = []
for r in top.itertuples():
    ev = E.evidence_courses(r.a, r.b, n=2)
    ex = [f"{x.institution[:25]}: {x.title[:60]}" for x in ev.itertuples()] + ["", ""]
    rows.append(dict(concept_a=r.a, concept_b=r.b, example_course_1=ex[0], example_course_2=ex[1],
                     rater_A="", rater_B="", rater_C=""))
sheet = pd.DataFrame(rows).sample(frac=1, random_state=C.SEED).reset_index(drop=True)
sheet.to_csv(C.RES / "human_rating_template.csv", index=False)
print("written", C.RES / "human_rating_template.csv", len(sheet), "rows")

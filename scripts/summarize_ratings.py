"""python scripts/summarize_ratings.py results/human_rating_filled.csv  -> precision of the final top-60 and agreement between raters."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import itertools, pandas as pd
from src import config as C

path = Path(sys.argv[1]) if len(sys.argv) > 1 else C.RES / "human_rating_filled.csv"
d = pd.read_csv(path)
cols = [c for c in ("rater_A", "rater_B", "rater_C") if d[c].notna().all()]
R = d[cols].astype(int)
d["mean_rating"] = R.mean(axis=1)
print(f"raters: {cols} | links rated: {len(d)}")
for c in cols:
    print(c, "share meaningful (2):", round((R[c] == 2).mean(), 2), "| useful or obvious (>=1):", round((R[c] >= 1).mean(), 2), "| wrong (0):", round((R[c] == 0).mean(), 2))
print("share of links with mean rating >= 1.5:", round((d.mean_rating >= 1.5).mean(), 2))
print("share of links judged wrong by the majority:", round(((R == 0).sum(axis=1) >= 2).mean(), 2))
for a, b in itertools.combinations(cols, 2):
    print(f"exact agreement {a}-{b}:", round((R[a] == R[b]).mean(), 2))
out = C.RES / "human_rating_summary.csv"
pd.DataFrame({"rater": cols, "share_meaningful": [(R[c] == 2).mean() for c in cols],
              "share_wrong": [(R[c] == 0).mean() for c in cols]}).to_csv(out, index=False)
print("saved", out)

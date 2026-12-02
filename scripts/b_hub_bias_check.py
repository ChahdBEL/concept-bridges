"""Member B. Measures HUB BIAS of the suggestions: do popular concepts (machine learning, neural networks...) get suggested
for every input? Uses only the committed artifacts/, no raw data needed.
Run:  python scripts/b_hub_bias_check.py                       (current settings)
      python scripts/b_hub_bias_check.py --min-lift 3 --min-count 15   (candidate fix; compare the two outputs)
Save both outputs in docs/B_hub_bias_before_after.md."""
import sys, argparse, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.app_logic import Engine
from src import config as C

ap = argparse.ArgumentParser()
ap.add_argument("--min-lift", type=float, default=C.MIN_LIFT)
ap.add_argument("--min-count", type=int, default=C.APP_MIN_COUNT)
ap.add_argument("--top", type=int, default=5)
a = ap.parse_args()

E = Engine()
# one concept per module family, plus the two cases from the review (algorithms, distributed systems)
inputs = {"algorithms": ["algorithms"], "distributed systems": ["distributed systems"],
          "databases": ["databases"], "operating systems": ["operating systems"],
          "computer networks": ["computer networks"], "graph theory": ["graph theory"],
          "cryptography": ["cryptography"], "probability": ["probability"]}
inputs = {k: [c for c in v if c in E.concepts] for k, v in inputs.items()}
inputs = {k: v for k, v in inputs.items() if v}
print(f"settings: min_lift={a.min_lift}, min_count={a.min_count}, inputs tested={len(inputs)}\n")
seen, empty = collections.Counter(), 0
for name, cs in inputs.items():
    s = E.suggest(cs, top_n=a.top, min_count=a.min_count, min_lift=a.min_lift)
    if s.empty:
        empty += 1; print(f"{name:22s} -> (low evidence)"); continue
    seen.update(s.concept)
    print(f"{name:22s} -> " + ", ".join(s.concept))
print("\nconcepts suggested most often across inputs (hub = appears for many inputs):")
for c, n in seen.most_common(6):
    print(f"  {c:28s} {n}/{len(inputs)} inputs")
print(f"inputs with no suggestion: {empty}/{len(inputs)}")

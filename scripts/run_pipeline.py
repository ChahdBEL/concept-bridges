"""python scripts/run_pipeline.py  -> regenerates results/, artifacts/ and (with --figures) figures/."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.pipeline import run_all

if __name__ == "__main__":
    out = run_all()
    if "--figures" in sys.argv:
        from src import plots
        plots.make_all(out)

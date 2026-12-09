"""python scripts/esi_case_study.py   (needs data/esi/modules.csv from scripts/esi_scraper.ipynb)
Writes results/esi_module_links.csv and results/esi_validation.csv."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src import config as C, esi
from src.app_logic import Engine
from src.concepts import ConceptExtractor

if not esi.ESI_PATH.exists():
    sys.exit("data/esi/modules.csv not found. Run scripts/esi_scraper.ipynb first (see the ESI case study section of README.md).")
E = Engine()
m = esi.add_concepts(esi.load_modules(), ConceptExtractor())
print(len(m), "ESI modules;", int((m.n_concepts >= 2).sum()), "with >= 2 concepts")
esi.case_study(E, m[m.n_concepts >= 2]).to_csv(C.RES / "esi_module_links.csv", index=False)
res, pool, n_edges = esi.validate(E, m)
res.to_csv(C.RES / "esi_validation.csv", index=False)
print("ESI prerequisite edges found by title matching:", n_edges, "| pool:", len(pool))
print(res.round(3).to_string())

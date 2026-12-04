"""Export 20 random ESI title-matched prerequisite edges for a manual spot-check (seed 42).
Output (local only, quotes ESI text, do not commit): results/esi_edge_check.csv"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import pandas as pd
from src import esi

m = esi.load_modules()
e = esi.prereq_edges(m)
print("edges:", len(e))

by_id = m.set_index("module_id")
s = e.sample(n=min(20, len(e)), random_state=42).reset_index(drop=True)
out = pd.DataFrame({
    "required_module": [by_id.module[i] for i in s.src_id],
    "module_that_requires_it": [by_id.module[i] for i in s.tgt_id],
    "prerequis_text": [by_id.prerequis[i][:300] for i in s.tgt_id],
    "ok": "",
})
out.to_csv(ROOT / "results" / "esi_edge_check.csv", index=False, encoding="utf-8-sig")
print(out[["required_module", "module_that_requires_it"]].to_string())

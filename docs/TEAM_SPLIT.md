# Team split (3 members, nobody waits for anybody)

| | **A = Data & concepts** | **B = Mining & evaluation** | **C = App, deployment & report** |
|---|---|---|---|
| Owns files | `src/data_loading.py`, `src/cleaning.py`, `src/concepts.py`, `src/transactions.py`, `data/concept_dictionary.csv`, `docs/dictionary_changelog.md`, notebooks 01, 02 | `src/mining.py`, `src/graph.py`, `src/evaluation.py`, `src/pipeline.py`, `src/config.py` (with the group), notebooks 03, 04, 05 | `app/app.py`, `src/app_logic.py`, `src/esi.py`, `scripts/esi_*`, `report/`, `slides/`, notebook 06 (with all) |
| Core deliverables | Verified data audit; dictionary v2 (coverage up, no ambiguous words); cleaning before/after; Fig 1-5 | Sensitivity of thresholds; final model selection; Fig 6-9, 11, 12; human rating analysis; ablations | Live deployed app; ESI case study; report; PPTX; demo script; backups |
| Optional (only if ahead) | French dictionary completion; extra families | Rule stability across all editions; bootstrap CI on top rules | Interactive graph page; EN/FR UI |
| Presents (oral) | Data, cleaning, concept extraction | Mining, evaluation, results | Problem, app demo, limits, conclusion |

## How nobody waits
- Day 1: everybody already has a working repo (`make run`, `make test`, `make app`). A grows the dictionary, B studies and tests the evaluation, C deploys the app and writes the report skeleton.
- File contracts (docs/FILE_CONTRACTS.md) say what each file contains, so C can build against `artifacts/` while A/B improve it.
- Blocked more than 30 minutes? Post the exact error in the group chat and move to the next task of your list.

## Everybody does
- Daily 10-minute sync (message or call): "done / doing / blocked" in docs/DAILY_LOG.md.
- Cross-review after Checkpoints 1, 2 and 3: each member explains their part to the other two in 10 minutes. Everybody reads the full report once and can answer every question in docs/EXAMINER_QA.md.
- Dictionary rating sessions (Mon 30 Nov and Tue 1 Dec): all three rate the same links alone (docs/DICTIONARY_GUIDE.md).

## Backup owners (if someone is sick)
A -> B, B -> C, C -> A. The backup reads the owner's member file and can run the owner's notebook.

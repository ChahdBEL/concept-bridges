# START HERE (15 minutes, each member, Saturday 28 November)

1. Install Python 3.11 or 3.12, then in the project folder: `pip install -r requirements.txt`
2. Member A downloads the dataset (scripts/00_download_instructions.md) and shares the two CSV files with B and C. Put them in `data/raw/`.
3. `make test` (12 tests must pass, no data needed) and `make app` (the app already works on the committed results).
4. `make run` (about 90 seconds) regenerates everything. It must end with "done".
5. Open your member file: `members/A_data_concepts.md`, `members/B_mining_eval.md` or `members/C_app_report.md`, and do Day 1.
6. C creates the Claude Project (members/_HOW_TO_START_YOUR_CHAT.md) and the GitHub repo (docs/GITHUB_WORKFLOW.md).
7. Everybody reads `claude_project/PROJECT_CONTEXT.md` and `docs/DECISIONS.md` (15 minutes). Then the first 10-minute sync: who has what, any blockers.

The project already runs end to end. Your job is to understand it, make the concepts better, validate it, deploy it, and tell its story well. Nobody should present a part they cannot explain.

**Windows without `make`:** run the commands written in the `Makefile` yourself (`python scripts/run_pipeline.py`, `python -m pytest -q`, `streamlit run app/app.py`).

# Deployment (C owns; test on Day 1, redeploy after every merged change)

## Streamlit Community Cloud (free)
1. Push the repository to GitHub (public, or private with Streamlit access).
2. Go to https://share.streamlit.io -> "Create app" -> pick the repo, branch `main`, main file `app/app.py`.
3. Python 3.11 or 3.12 in Advanced settings. `requirements.txt` is read automatically from the repo root.
4. The app reads only `artifacts/` and `results/`, which are committed, so no raw data is needed online.
5. After each merged pull request the app redeploys; open the URL in a PRIVATE window and test: Analyze a course (English example, French example, your own text), My modules, Concept explorer, Evidence & limits.

## Local fallback (must work without internet)
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/app.py
```
Prepare on Mon 7 Dec: a 2-3 minute screen recording of the demo + screenshots of each page (folder `slides/backup/`), and test the local run on the laptop that will be used for the oral.

## Troubleshooting
- "ModuleNotFoundError: src": run from the repository root; the app adds the root to `sys.path`.
- Old results online: you changed `artifacts/` but did not commit it.
- Slow first load: normal (the engine is cached after the first request).
- If the free tier is down on the day: use the local fallback; say so calmly, the code is the same.

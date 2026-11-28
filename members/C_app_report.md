# Member C: App, deployment, ESI case study and report

## You own
`app/app.py`, `src/app_logic.py`, `src/esi.py`, `scripts/esi_*`, `docs/DEPLOYMENT.md`, `report/`, `slides/`, notebook 06 (with everyone), report sections 1, 2, 9, 11 and the final assembly.

## Day by day
- **Sat 28 Nov**: create the GitHub repo and push (docs/GITHUB_WORKFLOW.md); **deploy the starter app today** (docs/DEPLOYMENT.md); set up the Claude Project (members/_HOW_TO_START_YOUR_CHAT.md); send the email to the professor (docs/EMAIL_PROFESSOR.md).
- **Sun 29**: run `scripts/esi_scraper.ipynb` (needs internet) -> `data/esi/modules.csv`; report skeleton + Related Work.
- **Mon 30**: `python scripts/esi_case_study.py`; report Introduction + Data; Checkpoint 1.
- **Tue 1 Dec**: app v2: more examples (EN/FR), clearer explanations, "low evidence" messages; test with 10 new descriptions and keep the list as evidence for the report.
- **Wed 2**: report Methods + Application; redeploy.
- **Thu 3**: PPTX first version (docs/PRESENTATION.md).
- **Fri 4**: Results + Discussion; Checkpoint 2.
- **Sat 5 - Sun 6**: assemble the full report (14-18 pages); notebook 06 on a fresh kernel.
- **Mon 7**: slides final; backup video and screenshots; Checkpoint 3.
- **Tue 8**: export PDF; code freeze, tag `v-final`. **Wed 9**: rehearsal. **Thu 10**: upload the report on Moodle (only you), confirm the download.

## You must be able to explain (oral)
1. The app flow for a new description (clean -> concepts -> look up precomputed link scores -> aggregate -> evidence).
2. Why the app never mines and why "low evidence" is shown instead of inventing a link.
3. The noisy-OR aggregation and why "hide concepts from modules already in my text" exists.
4. The deployment setup and the local fallback.
5. The whole story of the project in 3 minutes, including the honest finding and the limits.

## Commands
```bash
make app
streamlit run app/app.py
python scripts/esi_case_study.py
make test
```

## Checks before "done"
App tested in a private window (English example, French example, own text, "low evidence" case); every statement on the Evidence page comes from `results/`; attribution visible; the report has no number without a source cell.

## Starter prompt
I am member C (app, deployment, report) of the Concept Bridges project. Today is <date>. Read the project knowledge. Give me the next step for today only for my tasks (members/C_app_report.md), with code that uses src/ and app/, and tell me what to paste back and which file to commit. After the solution, ask me 2 questions I must answer in the oral. Do not touch dictionary or evaluation code. Never invent numbers; for the report, check every claim against the result tables I paste.

## Do not
Let the app mine or train; write the report from memory of the starter numbers (use your final run); claim "first ever"; leave the demo dependent on the internet without a backup.

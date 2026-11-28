# Day-by-day plan (Sat 28 Nov -> Thu 10 Dec 2026), 13 days, 3 members

The repository already runs end to end. So the plan is NOT "build from zero": it is **understand -> improve quality -> validate -> deploy -> write -> rehearse**. Quality is decided by the dictionary (A), the evaluation (B) and the story told in report and demo (C).
Rule: if a checkpoint is late by half a day, cut in this order: (1) ESI case study, (2) temporal stability, (3) interactive graph page. Never cut: dictionary quality, evaluation, deployed app, report.

| Day | Date | A (data & concepts) | B (mining & evaluation) | C (app, deployment, report) | Checkpoint |
|---|---|---|---|---|---|
| 1 | Sat 28 Nov | Download the 2 CSV (scripts/00_download_instructions.md), `make run`, `make test`. Read notebooks 01-02. Fill "Verified facts" in DECISIONS.md | `make run`, run notebooks 03 and 05. Write 10 lines in your own words: support, confidence, lift, NPMI, precision@k, base rate | Create the GitHub repo, push, branches (docs/GITHUB_WORKFLOW.md). **Deploy the starter app on Streamlit Cloud today** (docs/DEPLOYMENT.md). Send the email to the prof (docs/EMAIL_PROFESSOR.md) | Everyone ran `make run` and `make test`. App URL exists |
| 2 | Sun 29 Nov | Dictionary round 1: from `results/suggested_terms.csv` add >= 40 real concepts/synonyms (docs/DICTIONARY_GUIDE.md), changelog, `make run` | Sensitivity analysis of the evaluation labels (EVAL_MIN_PRE_COUNT 2/3/5 x EVAL_MIN_EDGE_LIFT 1.2/1.5/2) -> `results/eval_sensitivity.csv` (ask Claude for the loop, 20 lines) | Run `scripts/esi_scraper.ipynb` on a laptop with internet -> `data/esi/modules.csv` (or save the PDFs by hand). Report skeleton + Related Work | ESI data exists or fallback decided |
| 3 | Mon 30 Nov | Dictionary round 2 (everyone sends A 10 candidates). Re-run; compare number of transactions before/after | Review changes in results; run `scripts/make_rating_sheet.py`; **all three rate the 60 links alone** (0/1/2) | ESI case study (`scripts/esi_case_study.py`); report: Introduction + Data | **CHECKPOINT 1 (evening, 30 min together)**: read the top 30 rules aloud, look at the rating summary. Decide: dictionary v2 frozen? config frozen? If many links are nonsense -> use docs/RESCUE_LADDER.md (fix inside this project) |
| 4 | Tue 1 Dec | Final before/after figures (Fig 1-5); cleaning log; write 1 page "Preprocessing" | `scripts/summarize_ratings.py` -> `human_rating_summary.csv`; freeze thresholds; final run of notebooks 03-05 | App v2: examples (EN + FR), explanations text, "low evidence" messages; test with 10 new descriptions (list the results) | Config frozen, results regenerated |
| 5 | Wed 2 Dec | Support B: ablation interpretation (boilerplate, dedup, dictionary vs TF-IDF) | Write Methods + Theory (formulas with one worked example each) | Report: Methods (pipeline figure) + App section; deploy v2 | |
| 6 | Thu 3 Dec | Write "Concept extraction" section with 10 examples of good and bad extractions (honest) | Comparative study section: algorithms table, thresholds, methods table, model selection criteria | PPTX first version (docs/PRESENTATION.md); app text polish | |
| 7 | Fri 4 Dec | Notebooks 01-02 clean run; README check | Notebooks 03-05 clean run; limits section | Report Results + Discussion + Limits | **CHECKPOINT 2 (evening): results frozen**, tag `v1-core` |
| 8 | Sat 5 Dec | Proof-read data parts; check every number against results/ | Proof-read mining parts; check every number | Full report draft assembled (14-18 pages) | Draft complete |
| 9 | Sun 6 Dec | Cross-review: A explains to B and C (10 min each), reads full report | Same | Notebook 06 (final run) on a fresh kernel; fix | Everyone read the whole report |
| 10 | Mon 7 Dec | Q&A drills (docs/EXAMINER_QA.md) | Q&A drills | Slides final; backup video + screenshots; test the live URL in a private window | **CHECKPOINT 3 (evening)**: report + slides + app final draft |
| 11 | Tue 8 Dec | Fixes only | Fixes only | Export PDF, upload package prepared | **CODE FREEZE end of day**, tag `v-final` |
| 12 | Wed 9 Dec | BUFFER + full rehearsal with timer | BUFFER + rehearsal | BUFFER + rehearsal; local fallback tested | |
| 13 | Thu 10 Dec | Check upload | Check upload | **Upload the report on Moodle (one member)**, confirm download | **DEADLINE** |

## Each day, 10 minutes
Sync in the group chat or on a call: done / doing / blocked (write it in `docs/DAILY_LOG.md`). Push before you sleep.

## Definition of done (for any task)
The code runs from a fresh kernel; the output file is in the agreed folder; the number is in `results/`; you can explain it without looking; another member reviewed it.

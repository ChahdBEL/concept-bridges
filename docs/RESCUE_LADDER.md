# Rescue ladder: every problem has a fix INSIDE this project (we do not change the topic)

| # | Symptom | First fix | If it persists |
|---|---|---|---|
| 1 | Top rules look like nonsense (ratings: many 0) | Remove ambiguous words (DICTIONARY_GUIDE rule 1); check `results/cleaning_log.csv`; raise `MIN_CONCEPT_COUNT` | Lower `MAX_CONCEPT_FRACTION` (drop generic concepts); raise `APP_MIN_COUNT`; report the human rating honestly |
| 2 | Too few transactions or too few pairs | Add synonyms from `suggested_terms.csv`, add French terms, add missing concepts | Add the ESI modules as extra transactions (they have longer text) |
| 3 | After your dictionary changes the evaluation is no better than random | Run `label_sensitivity` (notebook 05) to see if it depends on the label definition; inspect which pairs rank first | Report it truthfully; lean on human rating + stability + the app; adjust the claims ("indicative"), never the data |
| 4 | Pool of evaluated pairs too small | Lower `MIN_PAIR_COUNT` (config) and re-run | Evaluate at k = 10 and 20 only, and say so |
| 5 | Streamlit Cloud deploy fails | Read the log; usually a missing package in `requirements.txt` or Python version | Deploy with Python 3.11; use the local fallback + backup video |
| 6 | ESI site blocks the scraper | Save the PDF/HTML by hand into `data/manual/` and run the notebook from the parsing cell | Skip ESI quantitative validation; show the case study on 3-5 modules typed by hand |
| 7 | The professor says the prerequisite check looks like classification | Explain: ranking of unsupervised scores against an external reference, no model fitted (DECISIONS #13, EXAMINER_QA #3) | Present human rating + temporal stability + leave-one-university-out as the validation instead; the evaluation code stays as supporting evidence |
| 8 | A teammate is unavailable | Backup owner takes the files (TEAM_SPLIT) | Cut list: ESI, temporal, interactive graph |
| 9 | Behind schedule at a checkpoint | Cut in this order: ESI case study, temporal stability, interactive graph page | Never cut: dictionary quality, evaluation, deployed app, report |
| 10 | `MemoryError` or kill during `make run` | Close other programs; keep `max_terms=300` in the TF-IDF ablation | Run on one laptop with 8 GB, or skip the ablation table (documented) |
| 11 | Merge conflict | Stop, screenshot to the group, the file owner resolves | Re-clone and re-apply your changes |
| 12 | Internet down on the oral day | Local run | Backup video + screenshots |

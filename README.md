# Concept Bridges
**Cross-module concept discovery for interdisciplinary learning paths** (association rules + concept graph).
Machine Learning mini project, ESI Sidi Bel Abbes (Dr N. Dif). Team of 3. Deadline 10 December 2026.

Students learn concepts module by module and forget how they connect. We mine which concepts are taught together across thousands of real course descriptions (11 universities), validate the ranking against real prerequisite relations (as a weak reference, never as training labels), and deploy a web app that applies the mined associations to a **new course description** (English or French) or to the modules a student has studied: hidden cross-module links, bridge concepts, a learning path, with evidence.

## What is inside
```
START_HERE.md          15-minute start for each member
claude_project/        instructions + context to upload in the shared Claude Project
docs/                  DECISIONS (frozen), TEAM_SPLIT, PLAN, GITHUB_WORKFLOW, DEPLOYMENT, CHECKLIST, FILE_CONTRACTS,
                       DICTIONARY_GUIDE, RESCUE_LADDER, EXAMINER_QA, REPORT_OUTLINE, PRESENTATION, ESI_CASE_STUDY, EMAIL
members/               one brief per member (A data & concepts, B mining & evaluation, C app & report)
data/concept_dictionary.csv   curated glossary: 185 concepts, 20 module families, English + French
src/                   config, data_loading, cleaning, concepts, transactions, mining, graph, evaluation, pipeline, plots, app_logic, esi
app/app.py             Streamlit web app
notebooks/             01 data audit, 02 preprocessing and concepts, 03 mining, 04 graph, 05 evaluation, 06 final run
scripts/               run_pipeline, rating sheet tools, ESI scraper notebook and case study, data download instructions
artifacts/ results/ figures/   generated outputs (committed: the deployed app reads them)
tests/                 12 unit tests
```

## Quick start
```bash
pip install -r requirements.txt
make test                 # no raw data needed
make app                  # works immediately on the committed artifacts
# with the two CSV files in data/raw/ (see scripts/00_download_instructions.md):
make run                  # regenerates results/ and artifacts/   (about 90 s)
make figures              # same + all figures
```

## Method in six lines
1. Clean catalogue boilerplate; one course = one transaction of dictionary concepts (EN/FR).
2. Frequent itemsets and association rules (Apriori, FP-Growth, H-Mine), cross-module only.
3. Pair statistics (count, confidence, lift, PMI, NPMI) and a concept graph (Adamic-Adar, PageRank, betweenness, participation).
4. Weak-supervision check: precision@k against cross-subject prerequisite-linked concept pairs, relative to random; leave-one-university-out; ablations; temporal stability.
5. Final link score = Adamic-Adar + count (best mean and best worst-case across held-out universities).
6. App: new description -> concepts -> precomputed associations -> suggestions with evidence; says "low evidence" when it cannot know.

## Constraints of the course
Association/weakly supervised only; no clustering, no classification. See docs/DECISIONS.md #18 for the wording we use.

## Licence and data
Code: MIT (add your names). Data: Turaev, John, Aldabet, Awad, Zaki, Shuaib (2026), Mendeley Data, CC BY 4.0, https://data.mendeley.com/datasets/fs2hvkps7z . Course descriptions belong to the source universities. Raw data is not committed.

# Member B: Mining, graph and evaluation

## You own
`src/mining.py`, `src/graph.py`, `src/evaluation.py`, `src/pipeline.py`, `src/config.py` (changes with the group), notebooks 03, 04, 05, figures 6-9, 11, 12, report sections 3, 6, 7, 8 (Theory, Method, Setup, Results).

## Day by day
- **Sat 28 Nov**: `make run`, `make test`; run notebooks 03 and 05; write in your own words (10 lines): support, confidence, lift, NPMI, precision@k, base rate, why a random baseline of the same pool.
- **Sun 29**: sensitivity analysis is already in the pipeline (`results/eval_sensitivity.csv`): read it, explain it (does the conclusion depend on the label definition?). Check effects of A's dictionary round 1 on rules and metrics.
- **Mon 30**: run `python scripts/make_rating_sheet.py`; all three rate the 60 links alone; Checkpoint 1.
- **Tue 1 Dec**: `python scripts/summarize_ratings.py results/human_rating_filled.csv`; freeze thresholds with the group; final run of notebooks 03-05.
- **Wed 2**: write Theory (formulas + one worked example each) and Methods.
- **Thu 3**: comparative study section: algorithms (runtime and itemsets), scoring methods, ablations, model selection by the predeclared criteria (DECISIONS #12).
- **Fri 4**: limits; clean run of notebooks 03-05; Checkpoint 2 and tag `v1-core`.
- **Sat 5 - Wed 9**: proof-read every number against results/, cross-review, Q&A drills.

## You must be able to explain (oral)
1. The formulas of support, confidence, lift, conviction, PMI, NPMI with a numeric example.
2. How Apriori and FP-Growth differ; why H-Mine; why results are identical but runtimes differ.
3. How `pair_table` is computed (matrix product) and why min_count exists.
4. How a concept pair becomes "prerequisite-linked" (`prereq_pair_labels`) and why cross-subject edges only.
5. precision@k, base rate, lift over random, bootstrap CI; why leave-one-university-out has no leakage.
6. Why lift and NPMI are not better than random here (rare pairs) and why Adamic-Adar + count is selected.
7. Betweenness, PageRank, participation coefficient, bridge score; shortest path cost = 1 - NPMI.

## Commands
```bash
make run
jupyter notebook notebooks/05_evaluation.ipynb
python scripts/make_rating_sheet.py
python scripts/summarize_ratings.py results/human_rating_filled.csv
```

## Checks before "done"
support, confidence in [0,1]; NPMI in [-1,1]; every precision is reported with its base rate; Apriori, FP-Growth and H-Mine give identical itemsets (a test checks it); no prerequisite information enters transactions; weak methods are reported honestly.

## Starter prompt
I am member B (mining and evaluation) of the Concept Bridges project. Today is <date>. Read the project knowledge. Give me the next step for today only for my tasks (members/B_mining_eval.md), with code that uses src/, and tell me what to paste back and which file to commit. After the solution, ask me 2 questions I must answer in the oral. Do not touch dictionary or app tasks. Never invent numbers; ask me to paste outputs.

## Do not
Change a threshold to improve a metric; call the evaluation "classification" or say we "train" on prerequisites; use clustering or community detection; hide a method that is not better than random.

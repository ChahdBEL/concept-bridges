# Frozen decisions
Change a row ONLY if A, B and C agree. Then update this file AND `src/config.py` together, re-run `make run`, and tell the group chat.

| # | Decision | Value |
|---|----------|-------|
| 1 | Data | Mendeley "Confound-Annotated Multi-Institution Curriculum" (CC BY 4.0). Files: courses.csv, prereq_edges.csv |
| 2 | Excluded universities | Bahrain and Caltech (no descriptions). King Saud and Kuwait are used for mining but NOT for prerequisite evaluation (partial prerequisite graphs) |
| 3 | One row per course | Latest edition per `canonical_code`, then drop same-university twins (same first 200 characters of the description). Never match on `code` across editions |
| 4 | Text | Title + description, 15 to 300 words, boilerplate sentences removed (`src/cleaning.py`), course codes removed |
| 5 | Concept extraction | Curated dictionary `data/concept_dictionary.csv` (English + French synonyms, accents ignored). NO trained model, NO LLM. Each concept belongs to ONE module family |
| 6 | Transactions | A course is kept if it has >= 2 concepts. Concepts kept if present in >= 8 courses and <= 25% of courses |
| 7 | Cross-module | A rule or pair is cross-module if the module families of the consequent are disjoint from those of the antecedent (single pair: two different families) |
| 8 | Mining | Apriori, FP-Growth, H-Mine (mlxtend has NO Eclat), min_support grid 0.001/0.002/0.004/0.008, final 0.004, min_confidence 0.15, min_lift 1.5, max itemset length 3 |
| 9 | Pair statistics | For every pair with >= 6 common courses: count, confidence both ways, lift, PMI, NPMI. Reported rule/pair needs >= 10 courses in the app |
| 10 | Graph | Edges: NPMI >= 0.10 and count >= 8. Cost of an edge = 1 - NPMI. Bridge score = mean percentile of betweenness and participation coefficient (degree >= 3). **No community detection, no clustering of any kind** |
| 11 | Why not rank by lift | On rare pairs lift explodes (a pair seen 6 times can have lift 80). Our own evaluation shows lift and NPMI alone are NOT better than random against prerequisite edges. We still report them (honest finding) |
| 12 | Final link score and model selection | Score = mean percentile of (Adamic-Adar on the NPMI graph) and (co-occurrence count). Chosen by predeclared criteria: (1) highest mean lift-over-random at k=50 across held-out universities, (2) the worst held-out university must stay > 1.2, (3) interpretable, (4) fast enough for the app. The pipeline re-checks this each run |
| 13 | Weak-supervision reference | A concept pair is "prerequisite-linked" if it appears on >= 3 cross-subject prerequisite edges (concept a in the prerequisite course, b in the course that requires it, or reverse) and >= 1.5x more often than chance. Prerequisites are NEVER used to build transactions or to train anything |
| 14 | Metrics | precision@k for k = 10, 20, 50, 100; base rate = precision of a random pair of the same pool; lift_over_random = precision / base rate; bootstrap 95% CI (500 resamples); leave-one-university-out with labels from the held-out university only (>= 2 edges per pair) |
| 15 | Temporal | UAEU 11-edition panel, early (<= 2019-2020) vs late; filter `disclosure_cohort` (selective-disclosure confound, dataset README) |
| 16 | Seed | 42 |
| 17 | App | Reads `artifacts/` and `results/` only; never mines. Same cleaning + extraction as training for any new text. Says "low evidence" instead of inventing a link |
| 18 | Wording | We say "weak reference", "ranking check", "applies the mined associations to a new description". We never say "classifier", "trained on prerequisites", "clustering", "community detection" |
| 19 | Licence | CC BY attribution in app sidebar, README, report. Course descriptions belong to the universities |
| 20 | Dictionary governance | Any dictionary change: A edits, B reviews, line added to `docs/dictionary_changelog.md`, then `make run`. Ambiguous bare words are forbidden (see docs/DICTIONARY_GUIDE.md) |

## Verified facts (from the run of 3 Dec 2026)
- Raw rows / universities: 51,858 / 13
- After excluding universities without descriptions: 48,579; after the minimum-words filter: 46,634
- After dedup on canonical code: 15,977; after dedup on same description: 15,038 courses, 11 universities
- Courses kept as transactions (>= 2 concepts): 3,757   Concepts kept: 176
- Pairs: 947; rules: 114
- Prerequisite edges used: 2,055 (as reported in model_card.json)
- Best method by leave-one-university-out: s_aa_count (k=50)
- Positive pairs / pool size: 240 / about 582 (pool derived from the base rate 0.4124; confirm)
- ESI check: 94 edges found by title matching; pool 201; 85 positives; s_link p@10 = 0.80 (lift 1.89, matched 1.16)

## Why some choices (read before the oral)
- **Why deduplicate**: UAEU has 11 editions (58% of the rows). Without it, repeated courses inflate every count and the evaluation.
- **Why a dictionary and not TF-IDF keyphrases**: the dictionary gives interpretable concepts, a clean module family (needed for "cross-module") and French support. The TF-IDF variant is kept as an ablation (docs/EXAMINER_QA.md #14).
- **Why cross-subject prerequisite edges only**: inside one subject (Calculus I -> II) concepts overlap trivially and would make any method look good.
- **Why two baselines that are hard to beat**: raw co-occurrence count is strong because frequent concepts appear on many prerequisite edges. We report it honestly.

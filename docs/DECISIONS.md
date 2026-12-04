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
| 11 | Why not rank by lift | On rare pairs lift explodes (in our data a pair seen in 7 or fewer courses reaches lift about 121). Our own evaluation shows lift and NPMI alone are NOT better than random against prerequisite edges. We still report them (honest finding) |
| 12 | Final link score and model selection | Score = mean percentile of (Adamic-Adar on the NPMI graph) and (co-occurrence count). Chosen by predeclared criteria: (1) highest mean lift-over-random at k=50 across held-out universities, (2) the worst held-out university must stay > 1.2, (3) interpretable, (4) fast enough for the app. The pipeline re-checks this each run |
| 13 | Weak-supervision reference | A concept pair is "prerequisite-linked" if it appears on >= 3 cross-subject prerequisite edges (concept a in the prerequisite course, b in the course that requires it, or reverse) and >= 1.5x more often than chance. Prerequisites are NEVER used to build transactions or to train anything |
| 14 | Metrics | precision@k for k = 10, 20, 50, 100; base rate = precision of a random pair of the same pool; lift_over_random = precision / base rate; bootstrap 95% CI (500 resamples); leave-one-university-out with labels from the held-out university only (>= 2 edges per pair) |
| 15 | Temporal | UAEU 11-edition panel, early (<= 2019-2020) vs late; filter `disclosure_cohort` (selective-disclosure confound, dataset README) |
| 16 | Seed | 42 |
| 17 | App | Reads `artifacts/` and `results/` only; never mines. Same cleaning + extraction as training for any new text. Says "low evidence" instead of inventing a link |
| 18 | Wording | We say "weak reference", "ranking check", "applies the mined associations to a new description". We never say "classifier", "trained on prerequisites", "clustering", "community detection" |
| 19 | Licence | CC BY attribution in app sidebar, README, report. Course descriptions belong to the universities |
| 20 | Dictionary governance | Any dictionary change: A edits, B reviews, line added to `docs/dictionary_changelog.md`, then `make run`. Ambiguous bare words are forbidden (see docs/DICTIONARY_GUIDE.md) |

## Verified facts (from the final run of 4 Dec 2026; every number comes from artifacts/model_card.json or results/*.csv)
- Raw rows / universities: 51,858 / 13
- After excluding universities without descriptions: 48,579; after the minimum-words filter: 46,634
- After dedup on canonical code: 15,977; after dedup on same description: 15,038 courses, 11 universities
- Courses kept as transactions (>= 2 concepts): 3,452 (23% of 15,038)   Concepts kept: 175
- Gate set on 28 Nov (300 concepts, 5,000 usable courses): NOT MET. We report the real numbers and do not add generic words to reach it
- Dictionary changes: round 1 (54 terms), round 2 (22 ESI French terms), round 3 and 3b (45 changes: ambiguous bare words removed, concept "classification" renamed "supervised classification"); see docs/dictionary_changelog.md
- Pairs: 862; rules: 136
- Prerequisite edges used: 1,963
- Positive pairs / pool size (global check): 220 / 507
- Best method by leave-one-university-out (k=50, 7 universities): s_aa_count, mean lift 1.96, worst university 1.64, frequency-matched lift 1.22 (raw count: 1.78, 1.52, 1.00)
- Human rating of the top 60 cross-module links, one rater, scores hidden: 53% meaningful, 42% true but obvious, 5% wrong; example courses were weak evidence in 12 of 60 links. One rater, so no agreement can be measured
- ESI check (indicative only): 94 edges found by title matching; pool 166; 67 positives; s_link precision@10 = 0.80 (lift 1.98, matched 1.15), precision@50 = 0.62 (lift 1.54, matched 1.16)
- ESI edge spot-check: 19 of 20 sampled title-matched edges judged correct by one rater; indicative only
- Raw files in data/raw (saved on this machine 30 Nov 2026): courses.csv 32.6 MB, prereq_edges.csv 3.11 MB; original publication date of the dataset: NOT VERIFIED

## Why some choices (read before the presentation)
- **Why deduplicate**: UAEU has 11 editions (58% of the rows). Without it, repeated courses inflate every count and the evaluation.
- **Why a dictionary and not TF-IDF keyphrases**: the dictionary gives interpretable concepts, a clean module family (needed for "cross-module") and French support. The TF-IDF variant is kept as an ablation (report/B_comparative_study.md, section 4.6).
- **Why cross-subject prerequisite edges only**: inside one subject (Calculus I -> II) concepts overlap trivially and would make any method look good.
- **Why two baselines that are hard to beat**: raw co-occurrence count is strong because frequent concepts appear on many prerequisite edges. We report it honestly.

# Methods and Comparative study (Member B). Skeleton: fill every [bracket] from report/B_tables.md and your run.
(Run: python scripts/run_pipeline.py ; python scripts/b_make_tables.py)

## 1. Methods
1.1 Data and transactions. [N] courses from [11] universities after deduplication; [n] courses keep >= 2 concepts; [m] concepts (dictionary, DECISIONS #5-6).
1.2 Mining. Apriori, FP-Growth and H-Mine (mlxtend has no Eclat). Grid min_support {0.001, 0.002, 0.004, 0.008}; final 0.004 ([14] courses);
    min_confidence 0.15; min_lift 1.5; max itemset length 3. Cross-module rule: antecedent and consequent families disjoint (#7).
1.3 Pair statistics and graph. For every pair with >= 6 common courses: count, confidence both ways, lift, PMI, NPMI. Graph edges: NPMI >= 0.10 and count >= 8;
    centrality (betweenness, participation coefficient) for bridge concepts; Adamic-Adar for link prediction; shortest path with edge cost 1 - NPMI. No community detection or clustering.
1.4 Weak reference and evaluation protocol. Pair is "prerequisite-linked" if it appears on >= 3 cross-subject prerequisite edges and >= 1.5x more than chance (#13).
    Prerequisites never feed transactions. Pool = cross-family pairs. Metrics: precision@k (k = 10, 20, 50, 100), base rate, lift over random,
    frequency-matched lift, bootstrap 95% CI (500 resamples). Leave-one-university-out: mine on other universities, labels from the held-out one only.
1.5 Model selection (predeclared, #12): (1) highest mean lift at k = 50 over held-out universities; (2) worst university > 1.2; (3) interpretable; (4) fast enough for the app.

## 2. Comparative study
2.1 Algorithms (Table B1). The three algorithms return identical itemsets ([n_itemsets] at 0.004). Runtime: [fastest] fastest; differences are [small] at this data size, so we choose by memory/clarity, not speed.
2.2 Thresholds. Lower min_support gives more itemsets ([2,622] at 0.001 vs [205] at 0.008) but rarer, noisier patterns; 0.004 keeps patterns seen in >= [14] courses.
2.3 Scoring methods (Table B2). Raw count is the hardest baseline ([mean] / worst [min]). Lift and NPMI alone are [not better than random] (mean [1.10], [1.27]).
    The final score [s_aa_count] reaches mean [x] and worst [y] over [7] universities; lift over the frequency-matched baseline is [z] (Table B2, matched columns).
2.4 Global check (Table B3) with bootstrap intervals: [k=50 precision, CI]. Intervals at k = 10 and 20 are wide; we report k = 50 as the main number.
2.5 Ablations (Table B4): [boilerplate removal changes almost nothing because dictionary extraction already ignores boilerplate]; [without deduplication the base rate and counts are inflated by repeated editions];
    [TF-IDF keyphrases vs dictionary: n_concepts, n_courses, lift].
2.6 Sensitivity (Table B5): does the conclusion depend on the label definition? [yes/no, which settings change the ranking].
2.7 Hub check: [scripts/b_hub_bias_check.py results; re-ranking with s_aa_count_spec kept / rejected because ...].
2.8 Model selection result: [method] satisfies criteria 1-4 (mean [..], worst [..] > 1.2).

## 3. Limits (state plainly)
- Lift and NPMI rankings are not better than random against the weak reference; raw count is a strong baseline; the final advantage is moderate.
- Evidence comes from [7] held-out universities; two universities have partial prerequisite graphs and are excluded from evaluation.
- Dictionary coverage: [x]% of courses have >= 2 concepts.
- Prerequisite labels are noisy and cover [1,984] edges; ESI prerequisites are free text, so ESI is a case study ([n] edges).
- Single-concept suggestions can favour widely taught concepts (for example algorithms -> machine learning) because the association is real in the data.

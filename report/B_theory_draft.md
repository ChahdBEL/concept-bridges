# Theory and Methods (Member B draft). Replace every [bracket] with a number from YOUR run.

## 1. Transactions and itemsets
Each course is a transaction: the set of dictionary concepts found in its cleaned description.
A rule A -> B reads "courses that teach A often also teach B". Nothing is trained and nothing is grouped.

## 2. Association measures (worked example)
Take N = 1,000 courses: graph theory (GT) in 100, databases (DB) in 20, both in 10.

| Measure | Formula | Example |
|---|---|---|
| support(X) | count(X) / N | supp(GT) = 0.10, supp(DB) = 0.02, supp(GT, DB) = 0.01 |
| confidence(A -> B) | supp(A, B) / supp(A) | conf(GT -> DB) = 0.01 / 0.10 = 0.10 ; conf(DB -> GT) = 0.50 |
| lift(A, B) | supp(A, B) / (supp(A) supp(B)) | 0.01 / (0.10 x 0.02) = 5 (5x more than chance) |
| conviction(A -> B) | (1 - supp(B)) / (1 - conf(A -> B)) | 0.98 / 0.90 = 1.09 |
| PMI(A, B) | log2( p(A, B) / (p(A) p(B)) ) | log2(5) = 2.32 |
| NPMI(A, B) | PMI / ( -log2 p(A, B) ) | 2.32 / 6.64 = 0.35 (always in [-1, 1]) |

Reading: lift 1 = independent, > 1 = taught together more than chance. Lift is unstable for rare pairs:
a pair seen in 6 courses can have lift 80 (DECISIONS #11), so we never rank by lift alone.

## 3. Mining algorithms
Apriori: level-wise candidate generation, many passes over the data.
FP-Growth: builds a compact prefix tree (FP-tree) and mines it without candidate generation, usually fastest.
H-Mine: hyper-structure mining of the projected databases, good on sparse data.
All three return the same frequent itemsets (we check the counts: [n_itemsets] at min_support [0.004]); only runtime differs
([table from results/algo_comparison.csv]). mlxtend has no Eclat, so we compare these three.
Thresholds: min_support 0.004 = about [14] of [3,492] courses; min_confidence 0.15; min_lift 1.5; max itemset length 3 (DECISIONS #8).

## 4. Concept graph and link scores (no clustering)
Graph: nodes = concepts; edge if NPMI >= 0.10 and count >= 8; edge cost = 1 - NPMI. Shortest path = suggested learning path.
Centrality: betweenness (share of shortest paths through a node) and participation coefficient give the bridge score.
Link prediction, Adamic-Adar: AA(a, b) = sum over common neighbours z of 1 / log(degree(z)).
Example: a and b share two neighbours with degrees 3 and 5: 1/ln 3 + 1/ln 5 = 0.91 + 0.62 = 1.53.
A shared rare neighbour counts more than a shared hub.
Final score = mean percentile of (Adamic-Adar) and (co-occurrence count) (DECISIONS #12).

## 5. Weak supervision and metrics
Weak reference (DECISIONS #13): a concept pair is "prerequisite-linked" if it appears on >= 3 cross-subject prerequisite edges
and >= 1.5x more often than chance. Prerequisites never build transactions and train nothing: it is a ranking check, not classification.
precision@k = share of the k top-ranked pairs that are prerequisite-linked.
base rate = precision of a random pair from the same pool. lift_over_random = precision@k / base rate.
Example: top 10 pairs, 6 linked -> precision 0.60; pool base rate 0.30 -> lift 2.0.
Frequency-matched base rate: same idea, but each top pair is compared with pool pairs of similar co-occurrence count.
Example: matched base rate 0.50 -> lift over matched = 0.60 / 0.50 = 1.2. This answers "is it just frequency?".
Leave-one-university-out: statistics are mined on the other universities; labels come only from the held-out one.
Bootstrap 95% CI: resample the top-k [500] times, take the 2.5th and 97.5th percentiles.

## 6. Model selection (predeclared, DECISIONS #12)
(1) highest mean lift_over_random at k = 50 across held-out universities, (2) worst held-out university > 1.2,
(3) interpretable, (4) fast enough for the app. Result: [s_aa_count; mean [..], worst [..], [7] universities].

## 7. Limits to state plainly
- Lift and NPMI alone are not better than random against the reference; raw count is a strong baseline.
- The advantage of the final score is moderate; evidence comes from [7] held-out universities.
- Dictionary coverage: only [21%] of courses have >= 2 concepts (update after A's rounds).
- Prerequisite labels are noisy and cover [1,984] edges.

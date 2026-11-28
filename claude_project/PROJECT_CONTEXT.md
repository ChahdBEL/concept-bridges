# Project context (source of truth, upload to the Claude Project knowledge)

## One-sentence pitch
Concept Bridges mines which concepts of different university modules are taught together (frequent itemsets, association rules, a concept graph) and applies those associations to a NEW course description or to the modules a student has studied, to reveal hidden cross-module links, bridge concepts and a learning path, with evidence.

## The problem (in the words of the team)
Students learn concepts independently in each module and forget the connections between topics of different modules (for example: graph theory, databases, data mining, distributed systems).

## Course rules (ML mini project, ESI-SBA, Dr N. Dif, group of 3 confirmed)
- Allowed: unsupervised (association), semi-supervised, weakly supervised, self-supervised.
- Forbidden by the professor: clustering and classification; the work must be new compared to courses/TD/TP.
- Required: dataset(s); preprocessing adapted to the domain; several training runs (algorithms or hyperparameters); a deployed app that makes predictions on NEW user input; a report (theory, data before/after preprocessing, comparative study, best model and the criteria); Jupyter code; PPTX; Moodle upload by one member.
- Deadline: 10 December 2026. Start: 28 November.

## Data
- Mendeley Data, Turaev et al. 2026: 51,858 course records, 39,709 prerequisite edges, 13 universities, 32 catalog editions, UAEU 11-edition panel. CC BY 4.0.
- Optional local test: ESI module sheets (French) scraped with `scripts/esi_scraper.ipynb`.

## Pipeline (see src/)
clean text -> dictionary concepts (English + French) -> one transaction per course -> Apriori / FP-Growth / H-Mine -> cross-module rules + pair statistics (count, confidence, lift, PMI, NPMI) -> concept graph (Adamic-Adar, PageRank, betweenness, participation, shortest path) -> evaluation against prerequisite edges (weak reference) -> artifacts -> Streamlit app.

## Starter results (generated on 28 Nov with dictionary v1; they WILL change when the dictionary grows, re-run and use YOUR numbers)
| Item | Value |
|---|---|
| Raw rows -> unique courses with description | 51,858 -> 15,038 (11 universities) |
| Courses with >= 2 concepts (transactions) | 3,492; 173 concepts; 877 concept pairs; 138 cross-module rules |
| Algorithms | Apriori, FP-Growth, H-Mine return identical itemsets (487 at support 0.004); FP-Growth and H-Mine are faster |
| Cross-subject prerequisite edges used | 1,984 (9 universities) |
| Global check, precision@50 vs random (base rate 0.43) | Adamic-Adar 0.90 (2.1x), Adamic-Adar + count 0.84 (1.9x), raw count 0.76 (1.8x), NPMI 0.44 (1.0x), lift 0.36 (0.8x) |
| Leave-one-university-out (7 universities), mean lift at k=50 | Adamic-Adar + count 1.99 (worst 1.61), raw count 1.81, Adamic-Adar 1.76, NPMI 1.27, lift 1.10 |
| Robustness of the conclusion | Under all 9 label definitions (min prerequisite edges 2/3/5 x min edge lift 1.2/1.5/2) Adamic-Adar + count (1.65-2.68x) > raw count (1.58-2.26x) > NPMI (0.84-1.35x) (`results/eval_sensitivity.csv`) |
| Temporal (UAEU early vs late) | 85 pairs in both windows, Spearman of NPMI 0.87, top-30 overlap (Jaccard) 0.25 |
| Top bridge concepts | programming languages, algorithms, web development, data science, business intelligence, internet of things, REST API, cryptography, robotics, operating systems |
| Example strong cross-module pairs | graph theory-trees (32 courses, lift 25), OOP-UML (16, lift 20), concurrency-client/server, computer vision-image processing, propositional logic-digital logic |

**Honest main finding:** lift and NPMI alone (which favour rare, very specific pairs) are NOT better than random against prerequisite edges; frequency and graph proximity (shared neighbours) are. This is a result, not a failure: we report it and explain it (rare pairs are noisy; second-order proximity captures the curriculum structure).

## What the app does
1. **Analyze a course**: paste a description (English or French) -> concepts found -> suggested concepts from OTHER modules, with courses-with-both, lift, confidence, prerequisite evidence, real example courses, applicable rules, mini concept map.
2. **My modules**: pick the concepts studied -> direct links, bridge concepts that connect several of them, learning path with evidence.
3. **Concept explorer** and **Evidence & limits** pages.

## Known limits (state them in the report)
Descriptions are short (median about 58 words); most courses are outside CS/engineering so only about 3.5k of 15k courses become transactions; the dictionary decides what can be seen; prerequisite edges are noisy and institution-specific; most universities are in the Gulf region; a link means "taught together", not "logical prerequisite".

## Related work (one sentence for the report)
Concept graphs and prerequisite relations have been learned from course descriptions (Yang et al., WSDM 2015) and curriculum knowledge graphs have been built from textbooks and with LLMs; we complement them with interpretable association rules over a multi-institution corpus, a bridge-concept analysis, and prerequisite edges used only as a weak reference. See docs/RELATED_WORK_AND_LICENSE_TEXT.md. Never claim "first".

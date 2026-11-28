# Examiner Q&A (everybody learns ALL answers; numbers below are starter numbers: replace with yours from results/)

**1. What problem do you solve?**
Students study modules separately and forget how concepts of different modules connect (graph theory, databases, data mining, distributed systems). We mine which concepts are taught together across thousands of real courses and show hidden links, bridge concepts and a path, with evidence.

**2. Why is this not clustering?**
We never group courses or concepts into unlabeled groups. We count co-occurrence (itemsets, rules, PMI) and analyse a graph with centrality and shortest paths. The module families come from a curated glossary (a lookup table, not learned). We deliberately did not use community detection.

**3. Why is this not classification?**
No model predicts a class and nothing is trained on labels. The prerequisite edges are used only as an external, noisy reference to check the RANKING produced by unsupervised scores (precision@k against a random baseline of the same pool). This is weak-supervision-style validation of an association method.

**4. What is new?**
Concept graphs and prerequisites from course text exist (Yang et al. 2015, curriculum knowledge graphs). We complement them: interpretable association rules, cross-module focus, a multi-institution corpus with confound-aware preprocessing, bridge concepts, validation by prerequisites without training on them, and a deployed tool that works on a new description in English or French. We do not claim to be first.

**5. How do you validate without labels?**
Three ways: (a) weak reference: prerequisite-linked concept pairs (cross-subject only); (b) leave-one-university-out: mine on the other universities, check on the held-out one; (c) human rating of 60 links by the three of us (share meaningful, agreement). Plus temporal stability on the UAEU panel.

**6. Why these thresholds?**
min_support 0.004 means about 14 of 3,492 courses (a pattern seen in at least 14 courses); min_lift 1.5 and confidence 0.15 keep real associations; thresholds were examined in a sensitivity table (notebook 03) and the label definition in `eval_sensitivity.csv`; the conclusion does not depend on them.

**7. Your own results show lift and NPMI are not better than random. Why?**
They reward rare, very specific pairs; a pair seen 6 times can have lift 80 and is mostly noise. Frequency and shared neighbours (Adamic-Adar) capture the curriculum structure. We report it as a finding and our final score combines graph proximity and count. (Starter: precision@50 lift over random: lift 0.83, NPMI 1.01, raw count 1.75, Adamic-Adar 2.08, final 1.94.)

**8. Raw count is almost as good. Is your method pointless?**
In the global check Adamic-Adar alone is better; in leave-one-university-out the final score has the best mean (1.99 vs 1.81) and the best worst case (1.61 vs 1.42). The advantage is moderate and we say so. The value of the project is also the explanation layer: evidence, bridge concepts and paths.

**9. What is Adamic-Adar and why does it help?**
For two concepts it sums 1/log(degree) over their common neighbours in the concept graph: sharing a rare neighbour counts more than sharing a hub. It finds pairs that live in the same neighbourhood of the curriculum even when they rarely co-occur in the same course (second-order proximity).

**10. Define support, confidence, lift, PMI.**
support(A) = share of courses containing A; confidence(A->B) = support(A and B)/support(A); lift = confidence/support(B) (>1 means more often together than chance); PMI = log(p(a,b)/(p(a)p(b))), NPMI divides by -log p(a,b) to lie in [-1,1].

**11. Why deduplicate?**
UAEU has 11 editions = 58% of rows. Repeated courses would inflate support and the evaluation. We keep the latest edition per canonical_code and remove same-university twins.

**12. Why a dictionary instead of automatic keyphrases?**
Interpretability, a clean module family (needed for cross-module), French support, and control of ambiguity. The TF-IDF keyphrase variant is an ablation. Limit: the dictionary decides what can be seen; we extended it with a tool that lists frequent unknown phrases.

**13. What did the ablations show?**
Removing boilerplate barely changes dictionary-based concepts (the dictionary ignores it) but is essential for n-gram methods (Fig 3). Without deduplication the pool is dominated by UAEU repeats. The TF-IDF variant also beats random but its pool differs, so the comparison is indicative; its pairs are less interpretable.

**14. Why only about 3.5k of 15k courses?**
Most courses are business, humanities or sciences outside our dictionary, and descriptions are short (median 58 words). A transaction needs at least 2 concepts to carry an association.

**15. What is a bridge concept?**
A concept whose neighbours are spread over many module families (participation coefficient) and which lies on many shortest paths (betweenness). Examples: algorithms, programming languages, operating systems, data science. They are the "missing pieces" between modules.

**16. How does the app predict on a NEW description?**
Same cleaning and dictionary extraction as training; then for each concept of the text we look up the precomputed link scores to concepts of OTHER module families and aggregate them (noisy-OR); we show evidence: courses with both, lift, confidence, prerequisite edges, real example courses. If fewer than 2 concepts are found we say "low evidence".

**17. How do you avoid leakage?**
Prerequisites never build transactions; leave-one-university-out removes the held-out university from mining; deduplication before any split; single-concept courses are used only to read concepts at prerequisite endpoints, never for mining.

**18. What are the limits of prerequisite edges?**
Incomplete, institution-specific, sometimes administrative. Two of the 11 universities have partial prerequisite graphs and are excluded from evaluation. So we call it a weak reference.

**19. Why Apriori, FP-Growth and H-Mine? mlxtend has no Eclat.**
To check that findings do not depend on the algorithm: they return identical itemsets (a unit test checks it); only runtime differs, and FP-Growth and H-Mine are faster. Our data is small, so all are fast; the comparison matters for scalability.

**20. What does a link mean?**
"These concepts are taught together in many courses and are neighbours in the curriculum graph." It is not a proof of logical dependency, and a path is a plausible study sequence, not the only one.

**21. What does temporal stability show?**
On UAEU early vs late editions 85 pairs appear in both windows with Spearman 0.87 of NPMI: link strength is stable. Top-30 overlap is lower (Jaccard 0.25) because rare pairs fluctuate; we say so. We filtered `disclosure_cohort` as the dataset authors require.

**22. What did the human rating show?** (fill in from your results/human_rating_summary.csv)
Share meaningful, share wrong, agreement between us three, and what we changed in the dictionary after the first round.

**23. French and the ESI case study?**
The dictionary has French synonyms; we scraped the public ESI programme sheets (objectives, content, prerequisites) and applied the tool to our own modules. Validation there is small; we say it is anecdotal if fewer than 20 prerequisite edges were found.

**24. Ethics and licence?**
Public catalogue data, CC BY 4.0 dataset with attribution; descriptions belong to the universities; no personal data; ESI pages are public and scraped politely (delay, robots.txt checked).

**25. What would you do with more time?**
Bigger multilingual dictionary or a validated concept inventory, longer descriptions (syllabi), a user study with students, learning-path validation by instructors.

**26. Show me a line of code and explain it.** Prepare: each member picks 3 functions from their files (`prepare_courses`, `ConceptExtractor.matches`, `pair_table`, `prereq_pair_labels`, `leave_one_university_out`, `Engine.suggest`) and explains inputs, outputs and why.
